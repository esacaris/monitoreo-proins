"""
Schemas de Gasto y Programación Financiera
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class GastoBase(BaseModel):
    partida_presupuestal: Optional[str] = None
    clasificador: Optional[str] = None
    codigo: Optional[str] = None
    descripcion_gasto: str
    num_os_oc: Optional[str] = None
    fecha_os_oc: Optional[date] = None
    registro_siaf: Optional[str] = None
    fase: Optional[str] = None
    importe_total: float
    trimestre: Optional[int] = None
    tipo_periodo: Optional[str] = None


class GastoCreate(GastoBase):
    proyecto_id: int
    hito_id: Optional[int] = None


class GastoUpdate(BaseModel):
    partida_presupuestal: Optional[str] = None
    clasificador: Optional[str] = None
    codigo: Optional[str] = None
    descripcion_gasto: Optional[str] = None
    num_os_oc: Optional[str] = None
    fecha_os_oc: Optional[date] = None
    registro_siaf: Optional[str] = None
    fase: Optional[str] = None
    importe_total: Optional[float] = None


class Gasto(GastoBase):
    id: int
    proyecto_id: int
    hito_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ProgramacionFinancieraBase(BaseModel):
    rubro: Optional[str] = None
    clasificador: Optional[str] = None
    codigo: Optional[str] = None
    denominacion_gasto: str
    mes: int
    monto_programado: float = 0.0


class ProgramacionFinancieraCreate(ProgramacionFinancieraBase):
    proyecto_id: int


class ProgramacionFinanciera(ProgramacionFinancieraBase):
    id: int
    proyecto_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ResumenFinanciero(BaseModel):
    """Resumen financiero del proyecto"""
    presupuesto_total: float
    ejecutado_total: float
    porcentaje_ejecucion: float
    por_clasificador: dict
