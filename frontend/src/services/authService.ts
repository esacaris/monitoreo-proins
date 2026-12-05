import api from './api'
import type { Usuario } from './types'

export type User = Usuario

const authService = {
  async login(username: string, password: string) {
    const form = new URLSearchParams({ username, password })
    const response = await api.post('/auth/login', form)
    localStorage.setItem('token', response.data.access_token)
  },

  async getCurrentUser(): Promise<Usuario> {
    const response = await api.get('/auth/me')
    return response.data
  },

  logout() {
    localStorage.removeItem('token')
  },

  isAuthenticated() {
    return !!localStorage.getItem('token')
  },
}

export default authService
