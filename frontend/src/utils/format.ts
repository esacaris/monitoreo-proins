export const soles = (n: number | null | undefined) =>
  (n ?? 0).toLocaleString('es-PE', { style: 'currency', currency: 'PEN' })

export const fecha = (iso: string | null | undefined) => {
  if (!iso) return '—'
  const [y, m, d] = iso.slice(0, 10).split('-')
  return `${d}/${m}/${y}`
}

/** Porcentaje de ejecución, o «—» si aún no hay presupuesto programado. */
export const ejecucion = (porcentaje: number, programado: number) => (programado > 0 ? `${porcentaje}%` : '—')

export const hoy = () => new Date().toISOString().slice(0, 10)

export const tamano = (bytes: number | null | undefined) => {
  if (!bytes) return '—'
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

export const ESTADO_PROYECTO: Record<string, { label: string; color: 'success' | 'default' | 'warning' | 'error' }> = {
  en_ejecucion: { label: 'En ejecución', color: 'success' },
  finalizado: { label: 'Finalizado', color: 'default' },
  suspendido: { label: 'Suspendido', color: 'warning' },
  cancelado: { label: 'Cancelado', color: 'error' },
}

export const ROL_EQUIPO: Record<string, string> = {
  investigador_principal: 'Investigador principal',
  co_investigador: 'Coinvestigador',
  tesista_pregrado: 'Tesista de pregrado',
  tesista_posgrado: 'Tesista de posgrado',
  asistente: 'Asistente',
}

export const OFICINA: Record<string, string> = {
  emision_oficio: 'Emisión de oficio',
  igi: 'IGI',
  vicerrectorado: 'Vicerrectorado de Investigación',
  dga: 'DGA',
  abastecimiento: 'Abastecimiento',
  presupuesto: 'Presupuesto',
  planificacion: 'Planificación',
  estudio_mercado: 'Estudio de mercado',
  emision_orden: 'Emisión de orden',
  recepcion_almacen: 'Recepción en almacén',
  informe_culminacion: 'Informe de culminación',
  conformidad: 'Conformidad',
}

export const ESTADO_SOLICITUD: Record<string, { label: string; color: 'info' | 'success' | 'error' | 'default' | 'warning' }> = {
  en_tramite: { label: 'En trámite', color: 'info' },
  aprobada: { label: 'Aprobada', color: 'success' },
  completada: { label: 'Completada', color: 'success' },
  rechazada: { label: 'Rechazada', color: 'error' },
  cancelada: { label: 'Cancelada', color: 'default' },
}

export const TIPO_DOCUMENTO: Record<string, string> = {
  oficio: 'Oficio',
  carta: 'Carta',
  informe_tecnico: 'Informe técnico',
  informe_financiero: 'Informe financiero',
  contrato: 'Contrato',
  orden_servicio: 'Orden de servicio',
  orden_compra: 'Orden de compra',
  acta: 'Acta',
  resolucion: 'Resolución',
  otro: 'Otro',
}
