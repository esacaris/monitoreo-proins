"""
Modelos de Gasto y Programación Financiera
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Gasto(Base):
    """Modelo de Gasto (Informe Financiero)"""
    __tablename__ = "gastos"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    hito_id = Column(Integer, ForeignKey("hitos.id"), nullable=True)

    # Período
    trimestre = Column(Integer, nullable=True)  # 1, 2, 3, 4...
    tipo_periodo = Column(String)  # "trimestral" o "hito"

    # Información del gasto
    partida_presupuestal = Column(String)
    clasificador = Column(String)
    codigo = Column(String)
    descripcion_gasto = Column(Text, nullable=False)

    # Órdenes y registros
    num_os_oc = Column(String)  # Número de Orden de Servicio / Orden de Compra
    fecha_os_oc = Column(Date)
    registro_siaf = Column(String)

    # Fase SIAF
    fase = Column(String)  # compromiso, devengado, conformidad, pagado

    # Importe
    importe_total = Column(Float, nullable=False)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="gastos")


class ProgramacionFinanciera(Base):
    """Modelo de Programación Financiera"""
    __tablename__ = "programacion_financiera"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)

    # Clasificación
    rubro = Column(String)  # p. ej. "MATERIALES E INSUMOS"
    clasificador = Column(String)
    codigo = Column(String)
    denominacion_gasto = Column(Text, nullable=False)

    # Mes (1-24)
    mes = Column(Integer, nullable=False)

    # Monto programado
    monto_programado = Column(Float, default=0.0)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="programacion_financiera")
