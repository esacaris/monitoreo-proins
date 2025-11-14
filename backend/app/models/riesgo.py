"""
Modelo de Riesgos por Hito
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class RiesgoHito(Base):
    """Modelo de Riesgo por Hito"""
    __tablename__ = "riesgos_hito"

    id = Column(Integer, primary_key=True, index=True)
    hito_id = Column(Integer, ForeignKey("hitos.id"), nullable=False)

    # Información del riesgo
    descripcion = Column(Text, nullable=False)
    estado_actual = Column(String)  # "activado", "mitigado", "transferido"
    acciones_tomadas = Column(Text)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    hito = relationship("Hito", back_populates="riesgos")
