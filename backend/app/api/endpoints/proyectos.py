"""
Endpoints de Proyectos
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.api.deps import check_project_access, is_monitor
from app.core.security import get_current_active_user, get_current_monitor
from app.db.session import get_db
from app.models.compra import SolicitudCompra, EstadoSolicitud
from app.models.gasto import Gasto, ProgramacionFinanciera
from app.models.hito import Hito
from app.models.proyecto import Proyecto, EquipoProyecto, RolEquipo, EstadoProyecto
from app.models.user import User
from app.schemas.proyecto import (
    ProyectoCreate,
    ProyectoUpdate,
    Proyecto as ProyectoSchema,
    ProyectoList,
    EquipoProyectoCreate,
    EquipoProyecto as EquipoSchema,
)

router = APIRouter()


def _visible_query(db: Session, user: User):
    query = db.query(Proyecto)
    if not is_monitor(user):
        query = query.join(EquipoProyecto).filter(EquipoProyecto.usuario_id == user.id)
    return query


def _resumen(proyecto: Proyecto, db: Session) -> dict:
    programado = db.query(func.coalesce(func.sum(ProgramacionFinanciera.monto_programado), 0.0)).filter(
        ProgramacionFinanciera.proyecto_id == proyecto.id).scalar()
    ejecutado = db.query(func.coalesce(func.sum(Gasto.importe_total), 0.0)).filter(
        Gasto.proyecto_id == proyecto.id).scalar()
    avance_fisico = db.query(func.avg(Hito.porcentaje_avance_fisico)).filter(
        Hito.proyecto_id == proyecto.id).scalar()

    compras_por_estado = dict(
        db.query(SolicitudCompra.estado, func.count(SolicitudCompra.id))
        .filter(SolicitudCompra.proyecto_id == proyecto.id)
        .group_by(SolicitudCompra.estado)
        .all()
    )

    return {
        "proyecto_id": proyecto.id,
        "codigo": proyecto.codigo,
        "titulo": proyecto.titulo,
        "estado": proyecto.estado,
        "total_hitos": len(proyecto.hitos),
        "total_actividades": len(proyecto.actividades),
        "total_gastos": len(proyecto.gastos),
        "total_documentos": len(proyecto.documentos),
        "total_compras": sum(compras_por_estado.values()),
        "compras_en_tramite": compras_por_estado.get(EstadoSolicitud.EN_TRAMITE, 0),
        "compras_completadas": compras_por_estado.get(EstadoSolicitud.COMPLETADA, 0),
        "compras_rechazadas": compras_por_estado.get(EstadoSolicitud.RECHAZADA, 0),
        "presupuesto_programado": round(programado, 2),
        "monto_ejecutado": round(ejecutado, 2),
        "porcentaje_ejecucion": round(ejecutado / programado * 100, 1) if programado else 0.0,
        "avance_fisico": round(avance_fisico, 1) if avance_fisico is not None else 0.0,
    }


@router.get("/", response_model=List[ProyectoList])
def list_proyectos(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Listar proyectos (Monitor ve todos, Usuario solo los suyos)"""
    return _visible_query(db, current_user).order_by(Proyecto.id.desc()).offset(skip).limit(limit).all()


@router.get("/estadisticas")
def estadisticas(db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """Totales de los proyectos visibles para el usuario (dashboard)"""
    resumenes = [_resumen(p, db) for p in _visible_query(db, current_user).order_by(Proyecto.id.desc()).all()]
    programado = sum(r["presupuesto_programado"] for r in resumenes)
    ejecutado = sum(r["monto_ejecutado"] for r in resumenes)
    return {
        "total_proyectos": len(resumenes),
        "proyectos_en_ejecucion": sum(1 for r in resumenes if r["estado"] == EstadoProyecto.EN_EJECUCION),
        "compras_en_tramite": sum(r["compras_en_tramite"] for r in resumenes),
        "presupuesto_programado": round(programado, 2),
        "monto_ejecutado": round(ejecutado, 2),
        "porcentaje_ejecucion": round(ejecutado / programado * 100, 1) if programado else 0.0,
        "proyectos": resumenes,
    }


@router.get("/search/", response_model=List[ProyectoList])
def search_proyectos(q: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """Buscar proyectos por código o título"""
    return (
        _visible_query(db, current_user)
        .filter(or_(Proyecto.codigo.ilike(f"%{q}%"), Proyecto.titulo.ilike(f"%{q}%")))
        .limit(10)
        .all()
    )


@router.get("/{proyecto_id}", response_model=ProyectoSchema)
def get_proyecto(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    return check_project_access(proyecto_id, current_user, db)


@router.post("/", response_model=ProyectoSchema, status_code=status.HTTP_201_CREATED)
def create_proyecto(
    proyecto_in: ProyectoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Crear proyecto. Si lo crea un investigador, queda como investigador principal."""
    if db.query(Proyecto).filter(Proyecto.codigo == proyecto_in.codigo).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ya existe un proyecto con este código")
    if proyecto_in.fecha_fin < proyecto_in.fecha_inicio:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La fecha de fin es anterior a la de inicio")

    equipo = list(proyecto_in.equipo or [])
    if not is_monitor(current_user) and not any(m.usuario_id == current_user.id for m in equipo):
        equipo.insert(0, EquipoProyectoCreate(
            usuario_id=current_user.id,
            nombre=current_user.full_name or current_user.username,
            rol=RolEquipo.INVESTIGADOR_PRINCIPAL,
        ))
    _validar_usuarios(db, [m.usuario_id for m in equipo])

    proyecto = Proyecto(**proyecto_in.model_dump(exclude={"equipo"}))
    db.add(proyecto)
    db.flush()
    for miembro in equipo:
        db.add(EquipoProyecto(proyecto_id=proyecto.id, **miembro.model_dump()))
    db.commit()
    db.refresh(proyecto)
    return proyecto


@router.put("/{proyecto_id}", response_model=ProyectoSchema)
def update_proyecto(
    proyecto_id: int,
    proyecto_in: ProyectoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    proyecto = check_project_access(proyecto_id, current_user, db)
    for field, value in proyecto_in.model_dump(exclude_unset=True).items():
        setattr(proyecto, field, value)
    if proyecto.fecha_fin < proyecto.fecha_inicio:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La fecha de fin es anterior a la de inicio")
    db.commit()
    db.refresh(proyecto)
    return proyecto


@router.delete("/{proyecto_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_proyecto(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_monitor)):
    """Eliminar proyecto (solo Monitor)"""
    proyecto = check_project_access(proyecto_id, current_user, db)
    db.delete(proyecto)
    db.commit()


@router.get("/{proyecto_id}/resumen")
def get_proyecto_resumen(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """Indicadores del proyecto: avance físico, ejecución presupuestal, compras"""
    return _resumen(check_project_access(proyecto_id, current_user, db), db)


@router.post("/{proyecto_id}/equipo", response_model=EquipoSchema, status_code=status.HTTP_201_CREATED)
def add_miembro(
    proyecto_id: int,
    miembro_in: EquipoProyectoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    check_project_access(proyecto_id, current_user, db)
    _validar_usuarios(db, [miembro_in.usuario_id])
    if db.query(EquipoProyecto).filter(
        EquipoProyecto.proyecto_id == proyecto_id, EquipoProyecto.usuario_id == miembro_in.usuario_id
    ).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario ya es miembro del equipo")
    miembro = EquipoProyecto(proyecto_id=proyecto_id, **miembro_in.model_dump())
    db.add(miembro)
    db.commit()
    db.refresh(miembro)
    return miembro


@router.delete("/{proyecto_id}/equipo/{miembro_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_miembro(
    proyecto_id: int,
    miembro_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    check_project_access(proyecto_id, current_user, db)
    miembro = db.query(EquipoProyecto).filter(
        EquipoProyecto.id == miembro_id, EquipoProyecto.proyecto_id == proyecto_id
    ).first()
    if not miembro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Miembro no encontrado")
    db.delete(miembro)
    db.commit()


def _validar_usuarios(db: Session, usuario_ids: List[int]) -> None:
    if not usuario_ids:
        return
    existentes = {u for (u,) in db.query(User.id).filter(User.id.in_(usuario_ids)).all()}
    faltantes = set(usuario_ids) - existentes
    if faltantes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Usuarios inexistentes: {', '.join(map(str, sorted(faltantes)))}",
        )
