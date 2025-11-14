"""
Modelos de Actividad y Programación Mensual
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Actividad(Base):
    """Modelo de Actividad del Plan Operativo"""
    __tablename__ = "actividades"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    hito_id = Column(Integer, ForeignKey("hitos.id"), nullable=True)

    # Información de la actividad
    componente = Column(Integer)  # 1, 2, 3, 4
    descripcion = Column(Text, nullable=False)
    unidad_medida = Column(String)
    cantidad_meta = Column(Integer)

    # Indicadores
    indicador_proposito = Column(Text)
    indicador_producto = Column(Text)
    medio_verificacion = Column(Text)

    # Estado
    estado = Column(String, default="no_iniciada")  # no_iniciada, en_proceso, concluida

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="actividades")
    meses = relationship("ActividadMes", back_populates="actividad", cascade="all, delete-orphan")


class ActividadMes(Base):
    """Modelo de Programación Mensual de Actividades"""
    __tablename__ = "actividades_mes"

    id = Column(Integer, primary_key=True, index=True)
    actividad_id = Column(Integer, ForeignKey("actividades.id"), nullable=False)

    # Mes (1-24)
    mes = Column(Integer, nullable=False)

    # Programación y ejecución
    programado = Column(Boolean, default=False)
    ejecutado = Column(Boolean, default=False)
    cantidad_programada = Column(Integer, default=0)
    cantidad_ejecutada = Column(Integer, default=0)
    porcentaje_avance = Column(Integer, default=0)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    actividad = relationship("Actividad", back_populates="meses")
