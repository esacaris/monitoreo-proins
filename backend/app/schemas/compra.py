"""
Schemas de Compras y Servicios
"""
from datetime import date, datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

from app.models.compra import TipoSolicitud, EstadoSolicitud, OficinaFlujo, EstadoEtapa


class SeguimientoCompra(BaseModel):
    id: int
    solicitud_id: int
    oficina: OficinaFlujo
    orden: int
    estado: EstadoEtapa
    fecha_ingreso: Optional[date] = None
    fecha_salida: Optional[date] = None
    dias_transcurridos: Optional[int] = None
    responsable: Optional[str] = None
    observaciones: Optional[str] = None
    documentos_generados: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class SolicitudCompraBase(BaseModel):
    tipo: TipoSolicitud
    descripcion: str = Field(min_length=1)
    clasificador: Optional[str] = None
    codigo: Optional[str] = None
    cantidad: Optional[int] = Field(default=None, ge=0)
    unidad_medida: Optional[str] = None
    costo_referencial: Optional[float] = Field(default=None, ge=0)
    costo_total: Optional[float] = Field(default=None, ge=0)
    numero_oficio: Optional[str] = None
    fecha_oficio: Optional[date] = None
    num_os_oc: Optional[str] = None
    fecha_os_oc: Optional[date] = None
    numero_contrato: Optional[str] = None
    fecha_contrato: Optional[date] = None
    fecha_solicitud: date
    observaciones: Optional[str] = None


class SolicitudCompraCreate(SolicitudCompraBase):
    proyecto_id: int


class SolicitudCompra(SolicitudCompraBase):
    id: int
    proyecto_id: int
    estado: EstadoSolicitud
    etapa_actual: Optional[str] = None
    fecha_recepcion_almacen: Optional[date] = None
    fecha_informe_culminacion: Optional[date] = None
    fecha_conformidad: Optional[date] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    seguimientos: List[SeguimientoCompra] = []

    class Config:
        from_attributes = True


class ActualizarEtapa(BaseModel):
    """Registrar el resultado de la etapa en curso.

    aprobado: la etapa termina y el expediente pasa a la siguiente oficina.
    rechazado: el expediente queda detenido en esta oficina.
    en_revision: reabre una etapa rechazada (por ejemplo, tras subsanar observaciones).
    """
    estado: Literal["aprobado", "rechazado", "en_revision"]
    fecha: Optional[date] = None
    responsable: Optional[str] = None
    observaciones: Optional[str] = None
    documentos_generados: Optional[str] = None
