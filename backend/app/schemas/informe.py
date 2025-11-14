"""
Schemas de Informes
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class InformeHitoBase(BaseModel):
    numero_informe: Optional[str] = None
    periodo_inicio: Optional[date] = None
    periodo_fin: Optional[date] = None
    resumen_cumplimiento_indicadores: Optional[str] = None
    autoanalisis_resultados: Optional[str] = None
    otros_resultados: Optional[str] = None
    problemas_tecnicos: Optional[str] = None
    problemas_admin_fin: Optional[str] = None
    observaciones_supervision: Optional[str] = None
    estado: str = "en_revision"
    fecha_envio: Optional[date] = None


class InformeHitoCreate(InformeHitoBase):
    hito_id: int


class InformeHitoUpdate(BaseModel):
    resumen_cumplimiento_indicadores: Optional[str] = None
    autoanalisis_resultados: Optional[str] = None
    otros_resultados: Optional[str] = None
    problemas_tecnicos: Optional[str] = None
    problemas_admin_fin: Optional[str] = None
    observaciones_supervision: Optional[str] = None
    estado: Optional[str] = None


class InformeHito(InformeHitoBase):
    id: int
    hito_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AvanceTrimestr alTecnicoBase(BaseModel):
    trimestre: int
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    duracion_meses: Optional[int] = None
    nivel: Optional[str] = None  # "proposito", "componente", "actividad"
    indicador: Optional[str] = None
    actividad: Optional[str] = None
    unidad_medida: Optional[str] = None
    meta_proyecto: Optional[int] = None
    meta_trimestre: Optional[int] = None
    valor_alcanzado: Optional[int] = None
    porcentaje_avance: int = 0
    observaciones: Optional[str] = None


class AvanceTrimestr alTecnicoCreate(AvanceTrimestr alTecnicoBase):
    proyecto_id: int
    hito_id: Optional[int] = None


class AvanceTrimestr alTecnico(AvanceTrimestr alTecnicoBase):
    id: int
    proyecto_id: int
    hito_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
