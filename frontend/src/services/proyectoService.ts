import api from './api'
import type {
  Actividad,
  Documento,
  Estadisticas,
  Gasto,
  Hito,
  ItemInventario,
  ProgramacionFinanciera,
  Proyecto,
  ProyectoForm,
  ProyectoListItem,
  ResumenProyecto,
  SolicitudCompra,
  Usuario,
} from './types'

const get = async <T>(url: string): Promise<T> => (await api.get<T>(url)).data
const post = async <T>(url: string, body?: unknown): Promise<T> => (await api.post<T>(url, body)).data

export const proyectosApi = {
  listar: () => get<ProyectoListItem[]>('/proyectos/'),
  estadisticas: () => get<Estadisticas>('/proyectos/estadisticas'),
  obtener: (id: number) => get<Proyecto>(`/proyectos/${id}`),
  resumen: (id: number) => get<ResumenProyecto>(`/proyectos/${id}/resumen`),
  crear: (data: ProyectoForm) => post<Proyecto>('/proyectos/', data),
  actualizar: async (id: number, data: Partial<ProyectoForm> & { estado?: string }) =>
    (await api.put<Proyecto>(`/proyectos/${id}`, data)).data,
  eliminar: (id: number) => api.delete(`/proyectos/${id}`),
  agregarMiembro: (id: number, data: { usuario_id: number; nombre: string; rol: string }) =>
    post(`/proyectos/${id}/equipo`, data),
  quitarMiembro: (id: number, miembroId: number) => api.delete(`/proyectos/${id}/equipo/${miembroId}`),
}

export const recursosApi = {
  hitos: (pid: number) => get<Hito[]>(`/hitos/proyecto/${pid}`),
  actividades: (pid: number) => get<Actividad[]>(`/actividades/proyecto/${pid}`),
  gastos: (pid: number) => get<Gasto[]>(`/gastos/proyecto/${pid}`),
  programacion: (pid: number) => get<ProgramacionFinanciera[]>(`/gastos/programacion/${pid}`),
  crearGasto: (data: Record<string, unknown>) => post<Gasto>('/gastos/', data),
  eliminarGasto: (id: number) => api.delete(`/gastos/${id}`),
  materiales: (pid: number) => get<ItemInventario[]>(`/inventarios/materiales/${pid}`),
  insumos: (pid: number) => get<ItemInventario[]>(`/inventarios/insumos/${pid}`),
  crearInventario: (clase: 'materiales' | 'insumos', data: Record<string, unknown>) =>
    post<ItemInventario>(`/inventarios/${clase}`, data),
  eliminarInventario: (clase: 'materiales' | 'insumos', id: number) => api.delete(`/inventarios/${clase}/${id}`),
}

export const comprasApi = {
  listar: (pid: number) => get<SolicitudCompra[]>(`/compras/proyecto/${pid}`),
  crear: (data: Record<string, unknown>) => post<SolicitudCompra>('/compras/', data),
  actualizarEtapa: async (id: number, oficina: string, data: { estado: string; fecha?: string; responsable?: string; observaciones?: string }) =>
    (await api.put<SolicitudCompra>(`/compras/${id}/etapa/${oficina}`, data)).data,
  cancelar: (id: number) => post<SolicitudCompra>(`/compras/${id}/cancelar`),
}

export const documentosApi = {
  listar: (pid: number) => get<Documento[]>(`/documentos/proyecto/${pid}`),
  subir: (data: FormData) => post<Documento>('/documentos/upload', data),
  eliminar: (id: number) => api.delete(`/documentos/${id}`),
  async descargar(doc: Documento) {
    const response = await api.get(`/documentos/${doc.id}/descargar`, { responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    const a = document.createElement('a')
    a.href = url
    a.download = doc.archivo_nombre || `documento-${doc.id}`
    document.body.appendChild(a)
    a.click()
    a.remove()
    setTimeout(() => URL.revokeObjectURL(url), 60_000)
  },
}

export type TipoImportacion = 'plan-operativo' | 'matriz-hitos' | 'informe-trimestral'

export const importacionApi = {
  importar: async (tipo: TipoImportacion, pid: number, file: File, opciones: { reemplazar?: boolean; trimestre?: number }) => {
    const form = new FormData()
    form.append('file', file)
    const params: Record<string, string> = {}
    if (opciones.reemplazar) params.reemplazar = 'true'
    if (opciones.trimestre) params.trimestre = String(opciones.trimestre)
    return (await api.post<Record<string, unknown> & { errores: string[] }>(`/importacion/${tipo}/${pid}`, form, { params })).data
  },
}

export const usuariosApi = {
  listar: () => get<Usuario[]>('/auth/users'),
  crear: (data: { email: string; username: string; full_name: string; password: string; role: string }) =>
    post<Usuario>('/auth/register', data),
  actualizar: async (id: number, data: Partial<Usuario> & { password?: string }) =>
    (await api.patch<Usuario>(`/auth/users/${id}`, data)).data,
}
