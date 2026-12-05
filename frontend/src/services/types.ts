export type Rol = 'monitor' | 'usuario'

export interface Usuario {
  id: number
  email: string
  username: string
  full_name: string | null
  role: Rol
  is_active: boolean
}

export type EstadoProyecto = 'en_ejecucion' | 'finalizado' | 'suspendido' | 'cancelado'
export type RolEquipo = 'investigador_principal' | 'co_investigador' | 'tesista_pregrado' | 'tesista_posgrado' | 'asistente'

export interface MiembroEquipo {
  id: number
  usuario_id: number
  nombre: string
  rol: RolEquipo
  dedicacion_horas: number | null
  dedicacion_porcentaje: number | null
}

export interface ProyectoListItem {
  id: number
  codigo: string
  titulo: string
  estado: EstadoProyecto
  facultad: string | null
  fecha_inicio: string
  fecha_fin: string
}

export interface Proyecto extends ProyectoListItem {
  linea_investigacion: string | null
  laboratorio: string | null
  objetivo_general: string | null
  justificacion: string | null
  equipo: MiembroEquipo[]
}

export interface ProyectoForm {
  codigo: string
  titulo: string
  linea_investigacion?: string
  facultad?: string
  laboratorio?: string
  objetivo_general?: string
  fecha_inicio: string
  fecha_fin: string
  equipo?: { usuario_id: number; nombre: string; rol: RolEquipo }[]
}

export interface ResumenProyecto {
  proyecto_id: number
  codigo: string
  titulo: string
  estado: EstadoProyecto
  total_hitos: number
  total_actividades: number
  total_gastos: number
  total_documentos: number
  total_compras: number
  compras_en_tramite: number
  compras_completadas: number
  compras_rechazadas: number
  presupuesto_programado: number
  monto_ejecutado: number
  porcentaje_ejecucion: number
  avance_fisico: number
}

export interface Estadisticas {
  total_proyectos: number
  proyectos_en_ejecucion: number
  compras_en_tramite: number
  presupuesto_programado: number
  monto_ejecutado: number
  porcentaje_ejecucion: number
  proyectos: ResumenProyecto[]
}

export interface Indicador {
  id: number
  n_indicador: string | null
  descripcion_indicador: string
  cantidad_a_presentar: number | null
  porcentaje_avance_fisico: number
  presupuesto_total: number
}

export interface Hito {
  id: number
  numero_hito: number
  descripcion: string | null
  duracion_meses: number | null
  fecha_inicio: string | null
  fecha_fin: string | null
  mes_inicio: number | null
  mes_fin: number | null
  peso_fisico: number | null
  peso_financiero: number | null
  presupuesto: number | null
  porcentaje_avance_fisico: number
  porcentaje_avance_financiero: number
  estado: string
  indicadores: Indicador[]
}

export interface ProgramacionFinanciera {
  id: number
  rubro: string | null
  clasificador: string | null
  codigo: string | null
  denominacion_gasto: string
  mes: number
  monto_programado: number
}

export interface Actividad {
  id: number
  componente: number | null
  descripcion: string
  unidad_medida: string | null
  cantidad_meta: number | null
  estado: string
  medio_verificacion: string | null
  meses: { mes: number; programado: boolean }[]
}

export interface Gasto {
  id: number
  partida_presupuestal: string | null
  descripcion_gasto: string
  num_os_oc: string | null
  fecha_os_oc: string | null
  registro_siaf: string | null
  fase: string | null
  importe_total: number
  trimestre: number | null
}

export interface ItemInventario {
  id: number
  numero_registro: string | null
  fecha_ingreso: string
  tipo: string | null
  descripcion: string
  marca: string | null
  cantidad: number
  evaluacion: string | null
  responsable: string | null
}

export type EstadoEtapa = 'pendiente' | 'en_revision' | 'aprobado' | 'rechazado' | 'omitido'
export type EstadoSolicitud = 'en_tramite' | 'aprobada' | 'rechazada' | 'completada' | 'cancelada'

export interface Seguimiento {
  id: number
  oficina: string
  orden: number
  estado: EstadoEtapa
  fecha_ingreso: string | null
  fecha_salida: string | null
  dias_transcurridos: number | null
  responsable: string | null
  observaciones: string | null
}

export interface SolicitudCompra {
  id: number
  tipo: 'bien' | 'servicio'
  descripcion: string
  cantidad: number | null
  costo_total: number | null
  fecha_solicitud: string
  estado: EstadoSolicitud
  etapa_actual: string | null
  seguimientos: Seguimiento[]
}

export interface Documento {
  id: number
  tipo: string
  titulo: string
  numero_documento: string | null
  archivo_nombre: string | null
  archivo_tamano: number | null
  fecha_subida: string
}
