"""
Schemas de Compras y Servicios
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class SeguimientoCompraBase(BaseModel):
    oficina: str
    orden: int
    estado: str = "pendiente"
    fecha_ingreso: Optional[date] = None
    fecha_salida: Optional[date] = None
    dias_transcurridos: Optional[int] = None
    responsable: Optional[str] = None
    observaciones: Optional[str] = None
    documentos_generados: Optional[str] = None


class SeguimientoCompraCreate(SeguimientoCompraBase):
    pass


class SeguimientoCompra(SeguimientoCompraBase):
    id: int
    solicitud_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SolicitudCompraBase(BaseModel):
    tipo: str  # "bien" o "servicio"
    descripcion: str
    clasificador: Optional[str] = None
    codigo: Optional[str] = None
    cantidad: Optional[int] = None
    unidad_medida: Optional[str] = None
    costo_referencial: Optional[float] = None
    costo_total: Optional[float] = None
    numero_oficio: Optional[str] = None
    fecha_oficio: Optional[date] = None
    num_os_oc: Optional[str] = None
    fecha_os_oc: Optional[date] = None
    numero_contrato: Optional[str] = None
    fecha_contrato: Optional[date] = None
    estado: str = "en_tramite"
    etapa_actual: Optional[str] = None
    fecha_solicitud: date
    fecha_recepcion_almacen: Optional[date] = None
    fecha_informe_culminacion: Optional[date] = None
    fecha_conformidad: Optional[date] = None
    observaciones: Optional[str] = None


class SolicitudCompraCreate(SolicitudCompraBase):
    proyecto_id: int


class SolicitudCompraUpdate(BaseModel):
    descripcion: Optional[str] = None
    cantidad: Optional[int] = None
    costo_referencial: Optional[float] = None
    costo_total: Optional[float] = None
    numero_oficio: Optional[str] = None
    fecha_oficio: Optional[date] = None
    num_os_oc: Optional[str] = None
    fecha_os_oc: Optional[date] = None
    numero_contrato: Optional[str] = None
    fecha_contrato: Optional[date] = None
    estado: Optional[str] = None
    etapa_actual: Optional[str] = None
    observaciones: Optional[str] = None


class SolicitudCompra(SolicitudCompraBase):
    id: int
    proyecto_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    seguimientos: List[SeguimientoCompra] = []

    class Config:
        from_attributes = True


class ActualizarEtapa(BaseModel):
    """Schema para actualizar una etapa del flujo"""
    estado: str  # "en_revision", "aprobado", "rechazado"
    responsable: Optional[str] = None
    observaciones: Optional[str] = None
    documentos_generados: Optional[str] = None
