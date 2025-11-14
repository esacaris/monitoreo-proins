"""
Endpoints de Proyectos
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.security import get_current_active_user, get_current_monitor
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import Proyecto, EquipoProyecto
from app.schemas.proyecto import (
    ProyectoCreate,
    ProyectoUpdate,
    Proyecto as ProyectoSchema,
    ProyectoList
)

router = APIRouter()


@router.get("/", response_model=List[ProyectoList])
def list_proyectos(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Listar proyectos (Monitor ve todos, Usuario solo los suyos)"""
    if current_user.role == "monitor":
        proyectos = db.query(Proyecto).offset(skip).limit(limit).all()
    else:
        # Obtener proyectos donde el usuario es miembro del equipo
        proyectos = (
            db.query(Proyecto)
            .join(EquipoProyecto)
            .filter(EquipoProyecto.usuario_id == current_user.id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    return proyectos


@router.get("/{proyecto_id}", response_model=ProyectoSchema)
def get_proyecto(
    proyecto_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Obtener un proyecto por ID"""
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proyecto no encontrado"
        )

    # Verificar permisos (Monitor ve todos, Usuario solo si es miembro del equipo)
    if current_user.role != "monitor":
        es_miembro = (
            db.query(EquipoProyecto)
            .filter(
                EquipoProyecto.proyecto_id == proyecto_id,
                EquipoProyecto.usuario_id == current_user.id
            )
            .first()
        )
        if not es_miembro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permiso para ver este proyecto"
            )

    return proyecto


@router.post("/", response_model=ProyectoSchema, status_code=status.HTTP_201_CREATED)
def create_proyecto(
    proyecto_in: ProyectoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Crear nuevo proyecto"""
    # Verificar que no exista un proyecto con el mismo código
    existing = db.query(Proyecto).filter(Proyecto.codigo == proyecto_in.codigo).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un proyecto con este código"
        )

    # Crear proyecto
    proyecto = Proyecto(
        codigo=proyecto_in.codigo,
        titulo=proyecto_in.titulo,
        linea_investigacion=proyecto_in.linea_investigacion,
        facultad=proyecto_in.facultad,
        laboratorio=proyecto_in.laboratorio,
        objetivo_general=proyecto_in.objetivo_general,
        justificacion=proyecto_in.justificacion,
        fecha_inicio=proyecto_in.fecha_inicio,
        fecha_fin=proyecto_in.fecha_fin,
        estado=proyecto_in.estado
    )
    db.add(proyecto)
    db.flush()  # Para obtener el ID del proyecto

    # Agregar equipo
    for miembro_data in proyecto_in.equipo:
        miembro = EquipoProyecto(
            proyecto_id=proyecto.id,
            usuario_id=miembro_data.usuario_id,
            nombre=miembro_data.nombre,
            rol=miembro_data.rol,
            dedicacion_horas=miembro_data.dedicacion_horas,
            dedicacion_porcentaje=miembro_data.dedicacion_porcentaje
        )
        db.add(miembro)

    db.commit()
    db.refresh(proyecto)

    return proyecto


@router.put("/{proyecto_id}", response_model=ProyectoSchema)
def update_proyecto(
    proyecto_id: int,
    proyecto_in: ProyectoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Actualizar proyecto"""
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proyecto no encontrado"
        )

    # Verificar permisos
    if current_user.role != "monitor":
        es_miembro = (
            db.query(EquipoProyecto)
            .filter(
                EquipoProyecto.proyecto_id == proyecto_id,
                EquipoProyecto.usuario_id == current_user.id
            )
            .first()
        )
        if not es_miembro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permiso para editar este proyecto"
            )

    # Actualizar campos
    update_data = proyecto_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(proyecto, field, value)

    db.commit()
    db.refresh(proyecto)

    return proyecto


@router.delete("/{proyecto_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_proyecto(
    proyecto_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_monitor)  # Solo monitores pueden eliminar
):
    """Eliminar proyecto (solo Monitor)"""
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proyecto no encontrado"
        )

    db.delete(proyecto)
    db.commit()

    return None


@router.get("/{proyecto_id}/resumen")
def get_proyecto_resumen(
    proyecto_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Obtener resumen completo del proyecto (dashboard)"""
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proyecto no encontrado"
        )

    # Verificar permisos
    if current_user.role != "monitor":
        es_miembro = (
            db.query(EquipoProyecto)
            .filter(
                EquipoProyecto.proyecto_id == proyecto_id,
                EquipoProyecto.usuario_id == current_user.id
            )
            .first()
        )
        if not es_miembro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permiso para ver este proyecto"
            )

    # Calcular resumen
    # TODO: Agregar cálculos de avance, presupuesto, etc.
    resumen = {
        "proyecto": proyecto,
        "total_hitos": len(proyecto.hitos),
        "total_actividades": len(proyecto.actividades),
        "total_gastos": len(proyecto.gastos),
        "total_compras": len(proyecto.solicitudes_compra),
        "total_documentos": len(proyecto.documentos),
    }

    return resumen


@router.get("/search/")
def search_proyectos(
    q: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Buscar proyectos por código o título"""
    query = db.query(Proyecto).filter(
        or_(
            Proyecto.codigo.ilike(f"%{q}%"),
            Proyecto.titulo.ilike(f"%{q}%")
        )
    )

    # Filtrar por permisos
    if current_user.role != "monitor":
        query = query.join(EquipoProyecto).filter(
            EquipoProyecto.usuario_id == current_user.id
        )

    proyectos = query.limit(10).all()
    return proyectos
