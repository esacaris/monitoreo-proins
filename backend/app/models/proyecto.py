"""
Modelos de Proyecto y Equipo
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class EstadoProyecto(str, enum.Enum):
    """Estados del proyecto"""
    EN_EJECUCION = "en_ejecucion"
    FINALIZADO = "finalizado"
    SUSPENDIDO = "suspendido"
    CANCELADO = "cancelado"


class Proyecto(Base):
    """Modelo de Proyecto de Investigación"""
    __tablename__ = "proyectos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True, index=True, nullable=False)
    titulo = Column(String, nullable=False)

    # Información básica
    linea_investigacion = Column(String)
    facultad = Column(String)
    laboratorio = Column(String)
    objetivo_general = Column(Text)
    justificacion = Column(Text)

    # Fechas
    fecha_inicio = Column(Date, nullable=False)
    fecha_fin = Column(Date, nullable=False)

    # Estado
    estado = Column(Enum(EstadoProyecto), default=EstadoProyecto.EN_EJECUCION)

    # Archivo del proyecto (documento Word)
    archivo_proyecto_url = Column(String)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    equipo = relationship("EquipoProyecto", back_populates="proyecto", cascade="all, delete-orphan")
    hitos = relationship("Hito", back_populates="proyecto", cascade="all, delete-orphan")
    actividades = relationship("Actividad", back_populates="proyecto", cascade="all, delete-orphan")
    gastos = relationship("Gasto", back_populates="proyecto", cascade="all, delete-orphan")
    programacion_financiera = relationship("ProgramacionFinanciera", back_populates="proyecto", cascade="all, delete-orphan")
    inventario_materiales = relationship("InventarioMaterial", back_populates="proyecto", cascade="all, delete-orphan")
    inventario_insumos = relationship("InventarioInsumo", back_populates="proyecto", cascade="all, delete-orphan")
    documentos = relationship("Documento", back_populates="proyecto", cascade="all, delete-orphan")
    solicitudes_compra = relationship("SolicitudCompra", back_populates="proyecto", cascade="all, delete-orphan")


class RolEquipo(str, enum.Enum):
    """Roles en el equipo de investigación"""
    INVESTIGADOR_PRINCIPAL = "investigador_principal"
    CO_INVESTIGADOR = "co_investigador"
    TESISTA_PRE = "tesista_pregrado"
    TESISTA_POST = "tesista_posgrado"
    ASISTENTE = "asistente"


class EquipoProyecto(Base):
    """Modelo de Equipo de Proyecto"""
    __tablename__ = "equipo_proyectos"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Información del miembro
    nombre = Column(String, nullable=False)
    rol = Column(Enum(RolEquipo), nullable=False)
    dedicacion_horas = Column(Integer)
    dedicacion_porcentaje = Column(Integer)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="equipo")
    usuario = relationship("User", back_populates="proyectos")
