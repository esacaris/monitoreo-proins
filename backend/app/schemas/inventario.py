"""
Schemas de Inventario
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class InventarioMaterialBase(BaseModel):
    numero_registro: Optional[str] = None
    fecha_ingreso: date
    tipo: Optional[str] = "material"
    descripcion: str
    marca: Optional[str] = None
    cantidad: int
    evaluacion: Optional[str] = None  # "C" o "NC"
    observaciones: Optional[str] = None
    responsable: Optional[str] = None


class InventarioMaterialCreate(InventarioMaterialBase):
    proyecto_id: int


class InventarioMaterial(InventarioMaterialBase):
    id: int
    proyecto_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class InventarioInsumoBase(BaseModel):
    numero_registro: Optional[str] = None
    fecha_ingreso: date
    tipo: str = "insumo"
    descripcion: str
    marca: Optional[str] = None
    cantidad: int
    evaluacion: Optional[str] = None  # "C" o "NC"
    observaciones: Optional[str] = None
    responsable: Optional[str] = None


class InventarioInsumoCreate(InventarioInsumoBase):
    proyecto_id: int


class InventarioInsumo(InventarioInsumoBase):
    id: int
    proyecto_id: int
    created_at: datetime

    class Config:
        from_attributes = True
