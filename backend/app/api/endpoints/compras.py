"""Endpoints de Compras y Servicios (seguimiento por oficinas)"""
from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import check_project_access
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.compra import (
    SolicitudCompra,
    SeguimientoCompra,
    EstadoCompra,
    OficinaFlujo,
    EstadoEtapa,
    EstadoSolicitud,
    TipoSolicitud,
)
from app.models.user import User
from app.schemas.compra import SolicitudCompraCreate, SolicitudCompra as SolCompraSchema, ActualizarEtapa

router = APIRouter()

_FLUJO_COMUN = [
    OficinaFlujo.EMISION_OFICIO, OficinaFlujo.IGI, OficinaFlujo.VICERRECTORADO, OficinaFlujo.DGA,
    OficinaFlujo.ABASTECIMIENTO, OficinaFlujo.PRESUPUESTO, OficinaFlujo.PLANIFICACION,
    OficinaFlujo.ESTUDIO_MERCADO, OficinaFlujo.EMISION_ORDEN,
]
FLUJO_BIENES = _FLUJO_COMUN + [OficinaFlujo.RECEPCION_ALMACEN, OficinaFlujo.CONFORMIDAD]
FLUJO_SERVICIOS = _FLUJO_COMUN + [OficinaFlujo.INFORME_CULMINACION, OficinaFlujo.CONFORMIDAD]


def _get_solicitud(solicitud_id: int, user: User, db: Session) -> SolicitudCompra:
    sol = db.query(SolicitudCompra).filter(SolicitudCompra.id == solicitud_id).first()
    if not sol:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Solicitud no encontrada")
    check_project_access(sol.proyecto_id, user, db)
    return sol


@router.get("/proyecto/{proyecto_id}", response_model=List[SolCompraSchema])
def list_compras(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_project_access(proyecto_id, current_user, db)
    return (
        db.query(SolicitudCompra)
        .filter(SolicitudCompra.proyecto_id == proyecto_id)
        .order_by(SolicitudCompra.id.desc())
        .all()
    )


@router.get("/{solicitud_id}", response_model=SolCompraSchema)
def get_compra(solicitud_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    return _get_solicitud(solicitud_id, current_user, db)


@router.post("/", response_model=SolCompraSchema, status_code=status.HTTP_201_CREATED)
def create_solicitud(
    sol_in: SolicitudCompraCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    check_project_access(sol_in.proyecto_id, current_user, db)

    flujo = FLUJO_BIENES if sol_in.tipo == TipoSolicitud.BIEN else FLUJO_SERVICIOS
    sol = SolicitudCompra(**sol_in.model_dump(), estado=EstadoSolicitud.EN_TRAMITE, etapa_actual=flujo[0].value)
    db.add(sol)
    db.flush()

    for orden, oficina in enumerate(flujo, 1):
        primera = orden == 1
        db.add(SeguimientoCompra(
            solicitud_id=sol.id,
            oficina=oficina,
            orden=orden,
            estado=EstadoEtapa.EN_REVISION if primera else EstadoEtapa.PENDIENTE,
            fecha_ingreso=sol_in.fecha_solicitud if primera else None,
        ))
    db.add(EstadoCompra(solicitud_id=sol.id, estado_nuevo=EstadoSolicitud.EN_TRAMITE.value,
                        oficina=flujo[0].value, usuario_id=current_user.id, comentario="Solicitud creada"))
    db.commit()
    db.refresh(sol)
    return sol


@router.put("/{solicitud_id}/etapa/{oficina}", response_model=SolCompraSchema)
def actualizar_etapa(
    solicitud_id: int,
    oficina: OficinaFlujo,
    etapa_data: ActualizarEtapa,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Registrar el resultado de la etapa en curso. Las etapas se recorren en orden."""
    sol = _get_solicitud(solicitud_id, current_user, db)
    if sol.estado in (EstadoSolicitud.COMPLETADA, EstadoSolicitud.CANCELADA):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"La solicitud está {sol.estado.value}")

    seg = next((s for s in sol.seguimientos if s.oficina == oficina), None)
    if not seg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="La etapa no pertenece al flujo de esta solicitud")

    nuevo = EstadoEtapa(etapa_data.estado)
    permitido = (
        (seg.estado == EstadoEtapa.EN_REVISION and nuevo in (EstadoEtapa.APROBADO, EstadoEtapa.RECHAZADO))
        or (seg.estado == EstadoEtapa.RECHAZADO and nuevo == EstadoEtapa.EN_REVISION)
    )
    if not permitido:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Solo se puede actualizar la etapa en curso ({sol.etapa_actual}); "
                   f"la etapa '{oficina.value}' está '{seg.estado.value}'",
        )

    fecha = etapa_data.fecha or date.today()
    anterior = seg.estado
    seg.estado = nuevo
    if etapa_data.responsable is not None:
        seg.responsable = etapa_data.responsable
    if etapa_data.observaciones is not None:
        seg.observaciones = etapa_data.observaciones
    if etapa_data.documentos_generados is not None:
        seg.documentos_generados = etapa_data.documentos_generados

    if nuevo == EstadoEtapa.APROBADO:
        if seg.fecha_ingreso and fecha < seg.fecha_ingreso:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La fecha de salida es anterior a la de ingreso")
        seg.fecha_salida = fecha
        seg.dias_transcurridos = (fecha - seg.fecha_ingreso).days if seg.fecha_ingreso else None
        if oficina == OficinaFlujo.RECEPCION_ALMACEN:
            sol.fecha_recepcion_almacen = fecha
        elif oficina == OficinaFlujo.INFORME_CULMINACION:
            sol.fecha_informe_culminacion = fecha

        siguiente = next((s for s in sol.seguimientos if s.orden == seg.orden + 1), None)
        if siguiente:
            siguiente.estado = EstadoEtapa.EN_REVISION
            siguiente.fecha_ingreso = fecha
            sol.etapa_actual = siguiente.oficina.value
        else:
            sol.estado = EstadoSolicitud.COMPLETADA
            sol.fecha_conformidad = fecha
            sol.etapa_actual = None
    elif nuevo == EstadoEtapa.RECHAZADO:
        sol.estado = EstadoSolicitud.RECHAZADA
    else:
        sol.estado = EstadoSolicitud.EN_TRAMITE

    db.add(EstadoCompra(
        solicitud_id=sol.id, estado_anterior=anterior.value, estado_nuevo=nuevo.value,
        oficina=oficina.value, usuario_id=current_user.id, comentario=etapa_data.observaciones,
    ))
    db.commit()
    db.refresh(sol)
    return sol


@router.post("/{solicitud_id}/cancelar", response_model=SolCompraSchema)
def cancelar_solicitud(solicitud_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    sol = _get_solicitud(solicitud_id, current_user, db)
    if sol.estado == EstadoSolicitud.COMPLETADA:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La solicitud ya está completada")
    anterior = sol.estado
    sol.estado = EstadoSolicitud.CANCELADA
    db.add(EstadoCompra(solicitud_id=sol.id, estado_anterior=anterior.value, estado_nuevo=sol.estado.value,
                        oficina=sol.etapa_actual, usuario_id=current_user.id, comentario="Solicitud cancelada"))
    db.commit()
    db.refresh(sol)
    return sol
