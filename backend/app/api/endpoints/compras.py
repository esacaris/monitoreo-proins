"""Endpoints de Compras y Servicios"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import EquipoProyecto
from app.models.compra import SolicitudCompra, SeguimientoCompra, OficinaFlujo, EstadoEtapa
from app.schemas.compra import SolicitudCompraCreate, SolicitudCompra as SolCompraSchema, ActualizarEtapa

router = APIRouter()

def check_access(proyecto_id: int, user: User, db: Session):
    if user.role != "monitor" and not db.query(EquipoProyecto).filter(
        EquipoProyecto.proyecto_id == proyecto_id, EquipoProyecto.usuario_id == user.id
    ).first():
        raise HTTPException(403)

FLUJO_BIENES = [
    "emision_oficio", "igi", "vicerrectorado", "dga", "abastecimiento",
    "presupuesto", "planificacion", "estudio_mercado", "emision_orden",
    "recepcion_almacen", "conformidad"
]

FLUJO_SERVICIOS = [
    "emision_oficio", "igi", "vicerrectorado", "dga", "abastecimiento",
    "presupuesto", "planificacion", "estudio_mercado", "emision_orden",
    "informe_culminacion", "conformidad"
]

@router.get("/proyecto/{proyecto_id}", response_model=List[SolCompraSchema])
def list_compras(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(SolicitudCompra).filter(SolicitudCompra.proyecto_id == proyecto_id).all()

@router.post("/", response_model=SolCompraSchema, status_code=201)
def create_solicitud(sol_in: SolicitudCompraCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(sol_in.proyecto_id, current_user, db)

    sol = SolicitudCompra(**sol_in.dict())
    sol.etapa_actual = "emision_oficio"
    db.add(sol)
    db.flush()

    # Crear seguimientos según el tipo
    flujo = FLUJO_BIENES if sol.tipo == "bien" else FLUJO_SERVICIOS
    for i, oficina in enumerate(flujo, 1):
        seg = SeguimientoCompra(
            solicitud_id=sol.id,
            oficina=oficina,
            orden=i,
            estado="pendiente" if i > 1 else "en_revision"
        )
        db.add(seg)

    db.commit()
    db.refresh(sol)
    return sol

@router.put("/{solicitud_id}/etapa/{oficina}")
def actualizar_etapa(
    solicitud_id: int,
    oficina: str,
    etapa_data: ActualizarEtapa,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Actualizar estado de una etapa del flujo"""
    sol = db.query(SolicitudCompra).filter(SolicitudCompra.id == solicitud_id).first()
    if not sol:
        raise HTTPException(404)
    check_access(sol.proyecto_id, current_user, db)

    seg = db.query(SeguimientoCompra).filter(
        SeguimientoCompra.solicitud_id == solicitud_id,
        SeguimientoCompra.oficina == oficina
    ).first()

    if not seg:
        raise HTTPException(404, detail="Etapa no encontrada")

    seg.estado = etapa_data.estado
    seg.responsable = etapa_data.responsable
    seg.observaciones = etapa_data.observaciones
    seg.documentos_generados = etapa_data.documentos_generados

    # Si se aprueba, pasar a siguiente etapa
    if etapa_data.estado == "aprobado":
        from datetime import date
        seg.fecha_salida = date.today()

        # Activar siguiente etapa
        siguiente = db.query(SeguimientoCompra).filter(
            SeguimientoCompra.solicitud_id == solicitud_id,
            SeguimientoCompra.orden == seg.orden + 1
        ).first()

        if siguiente:
            siguiente.estado = "en_revision"
            siguiente.fecha_ingreso = date.today()
            sol.etapa_actual = siguiente.oficina

    db.commit()
    return {"message": "Etapa actualizada"}
