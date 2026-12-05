"""
Modelos de Hito e Indicador de Hito
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Hito(Base):
    """Modelo de Hito del Proyecto"""
    __tablename__ = "hitos"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    numero_hito = Column(Integer, nullable=False)

    # Información del hito
    descripcion = Column(Text)
    duracion_meses = Column(Integer)
    fecha_inicio = Column(Date)
    fecha_fin = Column(Date)
    # Meses relativos al inicio del proyecto (Plan Operativo, hoja 5.3)
    mes_inicio = Column(Integer)
    mes_fin = Column(Integer)

    # Programación: peso del hito en el avance físico y financiero total, y monto asignado
    peso_fisico = Column(Float)
    peso_financiero = Column(Float)
    presupuesto = Column(Float)

    # Porcentajes de avance
    porcentaje_avance_fisico = Column(Float, default=0.0)
    porcentaje_avance_financiero = Column(Float, default=0.0)
    porcentaje_avance_hito = Column(Float, default=0.0)

    # Estado
    estado = Column(String, default="en_curso")  # en_curso, cerrado, observado

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="hitos")
    indicadores = relationship("IndicadorHito", back_populates="hito", cascade="all, delete-orphan")
    informes = relationship("InformeHito", back_populates="hito", cascade="all, delete-orphan")
    avances_trimestrales = relationship("AvanceTrimestralTecnico", back_populates="hito", cascade="all, delete-orphan")
    riesgos = relationship("RiesgoHito", back_populates="hito", cascade="all, delete-orphan")


class IndicadorHito(Base):
    """Modelo de Indicador por Hito (Matriz de Hitos)"""
    __tablename__ = "indicadores_hito"

    id = Column(Integer, primary_key=True, index=True)
    hito_id = Column(Integer, ForeignKey("hitos.id"), nullable=False)

    # Información del indicador
    n_indicador = Column(String)
    descripcion_indicador = Column(Text, nullable=False)
    cantidad_a_presentar = Column(Integer)
    medio_verificacion = Column(Text)

    # Porcentajes
    porcentaje_avance_fisico = Column(Float, default=0.0)
    porcentaje_medios_verificables = Column(Float, default=0.0)
    porcentaje_indicador = Column(Float, default=0.0)
    porcentaje_avance_hito = Column(Float, default=0.0)
    porcentaje_avance_financiero = Column(Float, default=0.0)

    # Presupuesto asociado
    presupuesto_total = Column(Float, default=0.0)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    hito = relationship("Hito", back_populates="indicadores")
