/**
 * Servicio de Proyectos
 */
import api from './api'

export interface Proyecto {
  id: number
  codigo: string
  titulo: string
  linea_investigacion?: string
  facultad?: string
  laboratorio?: string
  objetivo_general?: string
  justificacion?: string
  fecha_inicio: string
  fecha_fin: string
  estado: string
  created_at: string
}

export interface CreateProyectoData {
  codigo: string
  titulo: string
  linea_investigacion?: string
  facultad?: string
  laboratorio?: string
  objetivo_general?: string
  justificacion?: string
  fecha_inicio: string
  fecha_fin: string
  equipo?: any[]
}

const proyectoService = {
  async getAll() {
    const response = await api.get('/proyectos/')
    return response.data
  },

  async getById(id: number) {
    const response = await api.get(`/proyectos/${id}`)
    return response.data
  },

  async create(data: CreateProyectoData) {
    const response = await api.post('/proyectos/', data)
    return response.data
  },

  async update(id: number, data: Partial<CreateProyectoData>) {
    const response = await api.put(`/proyectos/${id}`, data)
    return response.data
  },

  async delete(id: number) {
    await api.delete(`/proyectos/${id}`)
  },

  async getResumen(id: number) {
    const response = await api.get(`/proyectos/${id}/resumen`)
    return response.data
  },

  async search(query: string) {
    const response = await api.get(`/proyectos/search/?q=${query}`)
    return response.data
  },

  async importPlanOperativo(proyectoId: number, file: File) {
    const formData = new FormData()
    formData.append('file', file)

    const response = await api.post(
      `/importacion/plan-operativo/${proyectoId}`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  async importMatrizHitos(proyectoId: number, file: File) {
    const formData = new FormData()
    formData.append('file', file)

    const response = await api.post(
      `/importacion/matriz-hitos/${proyectoId}`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },
}

export default proyectoService
