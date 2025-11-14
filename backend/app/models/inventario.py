"""
Modelos de Inventario de Materiales e Insumos
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class InventarioMaterial(Base):
    """Modelo de Inventario de Materiales de Laboratorio"""
    __tablename__ = "inventario_materiales"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)

    # Número de registro
    numero_registro = Column(String)

    # Información del material
    fecha_ingreso = Column(Date, nullable=False)
    tipo = Column(String)  # "material" o "bien duradero"
    descripcion = Column(Text, nullable=False)
    marca = Column(String)
    cantidad = Column(Integer, nullable=False)

    # Evaluación
    evaluacion = Column(String)  # "C" (conforme) o "NC" (no conforme)
    observaciones = Column(Text)
    responsable = Column(String)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="inventario_materiales")


class InventarioInsumo(Base):
    """Modelo de Inventario de Insumos de Laboratorio"""
    __tablename__ = "inventario_insumos"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)

    # Número de registro
    numero_registro = Column(String)

    # Información del insumo
    fecha_ingreso = Column(Date, nullable=False)
    tipo = Column(String, default="insumo")
    descripcion = Column(Text, nullable=False)
    marca = Column(String)
    cantidad = Column(Integer, nullable=False)

    # Evaluación
    evaluacion = Column(String)  # "C" (conforme) o "NC" (no conforme)
    observaciones = Column(Text)
    responsable = Column(String)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="inventario_insumos")
