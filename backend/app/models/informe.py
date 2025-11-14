"""
Modelos de Informes (Técnicos y Trimestrales)
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class InformeHito(Base):
    """Modelo de Informe Técnico por Hito"""
    __tablename__ = "informes_hito"

    id = Column(Integer, primary_key=True, index=True)
    hito_id = Column(Integer, ForeignKey("hitos.id"), nullable=False)

    # Información del informe
    numero_informe = Column(String)
    periodo_inicio = Column(Date)
    periodo_fin = Column(Date)

    # Contenido del informe
    resumen_cumplimiento_indicadores = Column(Text)
    autoanalisis_resultados = Column(Text)
    otros_resultados = Column(Text)
    problemas_tecnicos = Column(Text)
    problemas_admin_fin = Column(Text)
    observaciones_supervision = Column(Text)

    # Estado
    estado = Column(String, default="en_revision")  # en_revision, aprobado, observado
    fecha_envio = Column(Date)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    hito = relationship("Hito", back_populates="informes")


class AvanceTrimestr alTecnico(Base):
    """Modelo de Avance Trimestral Técnico"""
    __tablename__ = "avances_trimestrales"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    hito_id = Column(Integer, ForeignKey("hitos.id"), nullable=True)

    # Trimestre
    trimestre = Column(Integer, nullable=False)  # 1, 2, 3, 4...
    fecha_inicio = Column(Date)
    fecha_fin = Column(Date)
    duracion_meses = Column(Integer)

    # Información del avance
    nivel = Column(String)  # "proposito", "componente", "actividad"
    indicador = Column(Text)
    actividad = Column(Text)
    unidad_medida = Column(String)

    # Metas
    meta_proyecto = Column(Integer)
    meta_trimestre = Column(Integer)
    valor_alcanzado = Column(Integer)
    porcentaje_avance = Column(Integer, default=0)

    # Observaciones
    observaciones = Column(Text)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    hito = relationship("Hito", back_populates="avances_trimestrales")
