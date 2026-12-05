"""
Modelos de Compras y Servicios con Seguimiento por Oficinas
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Float, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class TipoSolicitud(str, enum.Enum):
    """Tipo de solicitud"""
    BIEN = "bien"
    SERVICIO = "servicio"


class EstadoSolicitud(str, enum.Enum):
    """Estado global de la solicitud"""
    EN_TRAMITE = "en_tramite"
    APROBADA = "aprobada"
    RECHAZADA = "rechazada"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"


class SolicitudCompra(Base):
    """Modelo de Solicitud de Compra/Servicio"""
    __tablename__ = "solicitudes_compra"

    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)

    # Tipo
    tipo = Column(Enum(TipoSolicitud), nullable=False)

    # Información de la solicitud
    descripcion = Column(Text, nullable=False)
    clasificador = Column(String)
    codigo = Column(String)
    cantidad = Column(Integer)
    unidad_medida = Column(String)
    costo_referencial = Column(Float)
    costo_total = Column(Float)

    # Documentos
    numero_oficio = Column(String)
    fecha_oficio = Column(Date)

    # Orden de Servicio/Compra
    num_os_oc = Column(String)
    fecha_os_oc = Column(Date)

    # Contrato (si aplica)
    numero_contrato = Column(String)
    fecha_contrato = Column(Date)

    # Estado general
    estado = Column(Enum(EstadoSolicitud), default=EstadoSolicitud.EN_TRAMITE)

    # Etapa actual del flujo
    etapa_actual = Column(String)  # nombre de la oficina actual

    # Fechas importantes
    fecha_solicitud = Column(Date, nullable=False)
    fecha_recepcion_almacen = Column(Date)  # Para BIENES
    fecha_informe_culminacion = Column(Date)  # Para SERVICIOS
    fecha_conformidad = Column(Date)

    # Observaciones
    observaciones = Column(Text)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    proyecto = relationship("Proyecto", back_populates="solicitudes_compra")
    seguimientos = relationship(
        "SeguimientoCompra", back_populates="solicitud", cascade="all, delete-orphan",
        order_by="SeguimientoCompra.orden",
    )


class OficinaFlujo(str, enum.Enum):
    """Oficinas del flujo de aprobación"""
    EMISION_OFICIO = "emision_oficio"
    IGI = "igi"  # Instituto General de Investigación
    VICERRECTORADO = "vicerrectorado"  # Vicerrectorado de Investigación
    DGA = "dga"  # Dirección General de Administración
    ABASTECIMIENTO = "abastecimiento"  # Unidad de Abastecimiento
    PRESUPUESTO = "presupuesto"
    PLANIFICACION = "planificacion"
    ESTUDIO_MERCADO = "estudio_mercado"
    EMISION_ORDEN = "emision_orden"
    RECEPCION_ALMACEN = "recepcion_almacen"  # Solo para BIENES
    INFORME_CULMINACION = "informe_culminacion"  # Solo para SERVICIOS
    CONFORMIDAD = "conformidad"


class EstadoEtapa(str, enum.Enum):
    """Estado de cada etapa del flujo"""
    PENDIENTE = "pendiente"
    EN_REVISION = "en_revision"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"
    OMITIDO = "omitido"  # Para etapas que no aplican según el tipo


class SeguimientoCompra(Base):
    """Modelo de Seguimiento por Oficina"""
    __tablename__ = "seguimientos_compra"

    id = Column(Integer, primary_key=True, index=True)
    solicitud_id = Column(Integer, ForeignKey("solicitudes_compra.id"), nullable=False)

    # Oficina
    oficina = Column(Enum(OficinaFlujo), nullable=False)
    orden = Column(Integer, nullable=False)  # Orden en el flujo (1, 2, 3...)

    # Estado de esta etapa
    estado = Column(Enum(EstadoEtapa), default=EstadoEtapa.PENDIENTE)

    # Fechas
    fecha_ingreso = Column(Date)  # Cuándo llegó a esta oficina
    fecha_salida = Column(Date)  # Cuándo salió de esta oficina
    dias_transcurridos = Column(Integer)

    # Responsable y observaciones
    responsable = Column(String)
    observaciones = Column(Text)
    documentos_generados = Column(Text)  # Documentos generados en esta etapa

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    solicitud = relationship("SolicitudCompra", back_populates="seguimientos")


class OficinaAprobacion(Base):
    """Modelo de Configuración de Oficinas de Aprobación"""
    __tablename__ = "oficinas_aprobacion"

    id = Column(Integer, primary_key=True, index=True)

    # Información de la oficina
    codigo = Column(String, unique=True, nullable=False)
    nombre = Column(String, nullable=False)
    descripcion = Column(Text)
    orden_flujo = Column(Integer, nullable=False)

    # Configuración
    aplica_bienes = Column(Boolean, default=True)
    aplica_servicios = Column(Boolean, default=True)
    es_obligatoria = Column(Boolean, default=True)
    tiempo_estimado_dias = Column(Integer)

    # Responsables
    responsable_principal = Column(String)
    email_contacto = Column(String)

    # Campos de auditoría
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class EstadoCompra(Base):
    """Modelo para registrar cambios de estado (auditoría)"""
    __tablename__ = "estados_compra"

    id = Column(Integer, primary_key=True, index=True)
    solicitud_id = Column(Integer, ForeignKey("solicitudes_compra.id"), nullable=False)

    # Estado
    estado_anterior = Column(String)
    estado_nuevo = Column(String)

    # Oficina/etapa
    oficina = Column(String)

    # Responsable del cambio
    usuario_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    comentario = Column(Text)

    # Fecha del cambio
    fecha_cambio = Column(DateTime(timezone=True), server_default=func.now())
