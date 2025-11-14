"""
Schemas de Actividad
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ActividadMesBase(BaseModel):
    mes: int
    programado: bool = False
    ejecutado: bool = False
    cantidad_programada: int = 0
    cantidad_ejecutada: int = 0
    porcentaje_avance: int = 0


class ActividadMesCreate(ActividadMesBase):
    pass


class ActividadMes(ActividadMesBase):
    id: int
    actividad_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ActividadBase(BaseModel):
    componente: Optional[int] = None
    descripcion: str
    unidad_medida: Optional[str] = None
    cantidad_meta: Optional[int] = None
    indicador_proposito: Optional[str] = None
    indicador_producto: Optional[str] = None
    medio_verificacion: Optional[str] = None
    estado: str = "no_iniciada"


class ActividadCreate(ActividadBase):
    proyecto_id: int
    hito_id: Optional[int] = None
    meses: Optional[List[ActividadMesCreate]] = []


class ActividadUpdate(BaseModel):
    componente: Optional[int] = None
    descripcion: Optional[str] = None
    unidad_medida: Optional[str] = None
    cantidad_meta: Optional[int] = None
    indicador_proposito: Optional[str] = None
    indicador_producto: Optional[str] = None
    medio_verificacion: Optional[str] = None
    estado: Optional[str] = None


class Actividad(ActividadBase):
    id: int
    proyecto_id: int
    hito_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    meses: List[ActividadMes] = []

    class Config:
        from_attributes = True
