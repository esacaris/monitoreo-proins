"""
Modelo de Documentos
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class TipoDocumento(str, enum.Enum):
    """Tipos de documento"""
    OFICIO = "oficio"
    CARTA = "carta"
    INFORME_TECNICO = "informe_tecnico"
    INFORME_FINANCIERO = "informe_financiero"
    CONTRATO = "contrato"
    ORDEN_SERVICIO = "orden_servicio"
    ORDEN_COMPRA = "orden_compra"
    ACTA = "acta"
    RESOLUCIÓN = "resolucion"
    OTRO = "otro"


class Documento(Base):
    """Modelo de Documento"""
    __tablename__ = "documentos"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    solicitud_compra_id = Column(Integer, ForeignKey("solicitudes_compra.id"), nullable=True)

    # Tipo de documento
    tipo = Column(Enum(TipoDocumento), nullable=False)

    # Información del documento
    numero_documento = Column(String)
    titulo = Column(String, nullable=False)
    descripcion = Column(Text)

    # Archivo
    archivo_url = Column(String, nullable=False)
    archivo_nombre = Column(String)
    archivo_tamano = Column(Integer)  # en bytes
    archivo_tipo = Column(String)  # MIME type

    # Metadata
    fecha_documento = Column(DateTime(timezone=True))
    fecha_subida = Column(DateTime(timezone=True), server_default=func.now())

    # Autor/Responsable
    autor = Column(String)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="documentos")
