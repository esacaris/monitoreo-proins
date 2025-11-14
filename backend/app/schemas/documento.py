"""
Schemas de Documento
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentoBase(BaseModel):
    tipo: str  # "oficio", "carta", "informe_tecnico", etc.
    numero_documento: Optional[str] = None
    titulo: str
    descripcion: Optional[str] = None
    fecha_documento: Optional[datetime] = None
    autor: Optional[str] = None


class DocumentoCreate(DocumentoBase):
    proyecto_id: int
    solicitud_compra_id: Optional[int] = None


class Documento(DocumentoBase):
    id: int
    proyecto_id: int
    solicitud_compra_id: Optional[int] = None
    archivo_url: str
    archivo_nombre: Optional[str] = None
    archivo_tamano: Optional[int] = None
    archivo_tipo: Optional[str] = None
    fecha_subida: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentoUpload(BaseModel):
    """Schema para upload de documento"""
    proyecto_id: int
    tipo: str
    titulo: str
    descripcion: Optional[str] = None
    numero_documento: Optional[str] = None
    autor: Optional[str] = None
