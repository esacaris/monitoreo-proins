import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Alert, Box, Button, Chip, Paper, Switch, Typography } from '@mui/material'
import { PersonAdd as PersonAddIcon } from '@mui/icons-material'
import FormDialog from '../components/FormDialog'
import SimpleTable from '../components/SimpleTable'
import { usuariosApi } from '../services/proyectoService'
import { errorMessage } from '../services/api'
import type { Usuario } from '../services/types'
import { useAuth } from '../context/AuthContext'

export default function Usuarios() {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [nuevo, setNuevo] = useState(false)
  const [clave, setClave] = useState<Usuario | null>(null)
  const [error, setError] = useState('')
  const { data } = useQuery({ queryKey: ['usuarios'], queryFn: usuariosApi.listar })

  const refrescar = () => queryClient.invalidateQueries({ queryKey: ['usuarios'] })

  const alternarActivo = async (u: Usuario) => {
    setError('')
    try {
      await usuariosApi.actualizar(u.id, { is_active: !u.is_active })
      await refrescar()
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3} gap={2} flexWrap="wrap">
        <Typography variant="h4">Usuarios</Typography>
        <Button variant="contained" startIcon={<PersonAddIcon />} onClick={() => setNuevo(true)}>
          Nuevo usuario
        </Button>
      </Box>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      <Paper sx={{ p: 2 }}>
        <SimpleTable<Usuario>
          rows={data}
          rowKey={(u) => u.id}
          empty="No hay usuarios."
          columns={[
            { label: 'Usuario', render: (u) => u.username },
            { label: 'Nombre', render: (u) => u.full_name || '—' },
            { label: 'Email', render: (u) => u.email },
            { label: 'Rol', render: (u) => <Chip size="small" label={u.role === 'monitor' ? 'Monitor' : 'Investigador'} color={u.role === 'monitor' ? 'primary' : 'default'} /> },
            {
              label: 'Activo',
              render: (u) => (
                <Switch checked={u.is_active} disabled={u.id === user?.id} onChange={() => alternarActivo(u)} inputProps={{ 'aria-label': 'Activo' }} />
              ),
            },
            { label: '', align: 'right', render: (u) => <Button size="small" onClick={() => setClave(u)}>Cambiar contraseña</Button> },
          ]}
        />
      </Paper>

      <FormDialog
        open={nuevo}
        title="Nuevo usuario"
        submitLabel="Crear usuario"
        onClose={() => setNuevo(false)}
        fields={[
          { name: 'full_name', label: 'Nombre completo', required: true },
          { name: 'username', label: 'Nombre de usuario', required: true },
          { name: 'email', label: 'Email', type: 'email', required: true },
          { name: 'password', label: 'Contraseña inicial', type: 'password', required: true, helperText: 'Mínimo 8 caracteres' },
          {
            name: 'role', label: 'Rol', type: 'select', required: true, defaultValue: 'usuario',
            options: [{ value: 'usuario', label: 'Investigador (ve solo sus proyectos)' }, { value: 'monitor', label: 'Monitor (ve todos los proyectos)' }],
          },
        ]}
        onSubmit={async (v) => {
          await usuariosApi.crear({
            full_name: String(v.full_name), username: String(v.username), email: String(v.email),
            password: String(v.password), role: String(v.role),
          })
          await refrescar()
        }}
      />

      <FormDialog
        open={clave !== null}
        title={`Cambiar contraseña de ${clave?.username ?? ''}`}
        onClose={() => setClave(null)}
        fields={[{ name: 'password', label: 'Nueva contraseña', type: 'password', required: true, helperText: 'Mínimo 8 caracteres' }]}
        onSubmit={async (v) => {
          if (clave) await usuariosApi.actualizar(clave.id, { password: String(v.password) })
        }}
      />
    </Box>
  )
}
