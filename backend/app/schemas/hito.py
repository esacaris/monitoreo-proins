"""
Schemas de Hito e Indicador
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class IndicadorHitoBase(BaseModel):
    n_indicador: Optional[str] = None
    descripcion_indicador: str
    cantidad_a_presentar: Optional[int] = None
    medio_verificacion: Optional[str] = None
    porcentaje_avance_fisico: float = 0.0
    porcentaje_medios_verificables: float = 0.0
    porcentaje_indicador: float = 0.0
    porcentaje_avance_hito: float = 0.0
    porcentaje_avance_financiero: float = 0.0
    presupuesto_total: float = 0.0


class IndicadorHitoCreate(IndicadorHitoBase):
    pass


class IndicadorHito(IndicadorHitoBase):
    id: int
    hito_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class HitoBase(BaseModel):
    numero_hito: int
    descripcion: Optional[str] = None
    duracion_meses: Optional[int] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    mes_inicio: Optional[int] = None
    mes_fin: Optional[int] = None
    peso_fisico: Optional[float] = None
    peso_financiero: Optional[float] = None
    presupuesto: Optional[float] = None
    porcentaje_avance_fisico: float = 0.0
    porcentaje_avance_financiero: float = 0.0
    porcentaje_avance_hito: float = 0.0
    estado: str = "en_curso"


class HitoCreate(HitoBase):
    proyecto_id: int
    indicadores: Optional[List[IndicadorHitoCreate]] = []


class HitoUpdate(BaseModel):
    descripcion: Optional[str] = None
    duracion_meses: Optional[int] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    porcentaje_avance_fisico: Optional[float] = None
    porcentaje_avance_financiero: Optional[float] = None
    porcentaje_avance_hito: Optional[float] = None
    estado: Optional[str] = None


class Hito(HitoBase):
    id: int
    proyecto_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    indicadores: List[IndicadorHito] = []

    class Config:
        from_attributes = True
