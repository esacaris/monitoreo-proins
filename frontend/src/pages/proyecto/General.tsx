import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Alert, Box, Button, Grid, IconButton, MenuItem, TextField, Typography } from '@mui/material'
import { Delete as DeleteIcon, PersonAdd as PersonAddIcon } from '@mui/icons-material'
import FormDialog from '../../components/FormDialog'
import SimpleTable from '../../components/SimpleTable'
import { proyectosApi, usuariosApi } from '../../services/proyectoService'
import { errorMessage } from '../../services/api'
import type { MiembroEquipo, Proyecto } from '../../services/types'
import { useAuth } from '../../context/AuthContext'
import { ESTADO_PROYECTO, ROL_EQUIPO, fecha } from '../../utils/format'
import useRefrescar from './useRefrescar'

export default function General({ proyecto }: { proyecto: Proyecto }) {
  const { user } = useAuth()
  const esMonitor = user?.role === 'monitor'
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const refrescar = useRefrescar(proyecto.id)
  const [dialogo, setDialogo] = useState(false)
  const [error, setError] = useState('')

  const { data: usuarios } = useQuery({ queryKey: ['usuarios'], queryFn: usuariosApi.listar, enabled: esMonitor })
  const disponibles = (usuarios ?? []).filter((u) => u.is_active && !proyecto.equipo.some((m) => m.usuario_id === u.id))

  const accion = async (fn: () => Promise<unknown>) => {
    setError('')
    try {
      await fn()
      await refrescar('proyecto')
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  const eliminarProyecto = async () => {
    if (!window.confirm(`¿Eliminar el proyecto ${proyecto.codigo} y todos sus datos? Esta acción no se puede deshacer.`)) return
    try {
      await proyectosApi.eliminar(proyecto.id)
      await queryClient.invalidateQueries({ queryKey: ['proyectos'] })
      await queryClient.invalidateQueries({ queryKey: ['estadisticas'] })
      navigate('/proyectos')
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  const datos = [
    ['Facultad', proyecto.facultad],
    ['Línea de investigación', proyecto.linea_investigacion],
    ['Laboratorio', proyecto.laboratorio],
    ['Fecha de inicio', fecha(proyecto.fecha_inicio)],
    ['Fecha de fin', fecha(proyecto.fecha_fin)],
    ['Objetivo general', proyecto.objetivo_general],
  ]

  return (
    <Box>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        {datos.map(([etiqueta, valor]) => (
          <Grid item xs={12} sm={etiqueta === 'Objetivo general' ? 12 : 6} key={etiqueta}>
            <Typography variant="body2" color="text.secondary">{etiqueta}</Typography>
            <Typography sx={{ whiteSpace: 'pre-wrap' }}>{valor || '—'}</Typography>
          </Grid>
        ))}
        <Grid item xs={12} sm={6}>
          <TextField
            select
            size="small"
            label="Estado del proyecto"
            value={proyecto.estado}
            onChange={(e) => accion(() => proyectosApi.actualizar(proyecto.id, { estado: e.target.value }))}
            sx={{ minWidth: 220 }}
          >
            {Object.entries(ESTADO_PROYECTO).map(([valor, { label }]) => (
              <MenuItem key={valor} value={valor}>{label}</MenuItem>
            ))}
          </TextField>
        </Grid>
      </Grid>

      <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
        <Typography variant="h6">Equipo</Typography>
        {esMonitor && (
          <Button startIcon={<PersonAddIcon />} onClick={() => setDialogo(true)}>
            Agregar miembro
          </Button>
        )}
      </Box>
      <SimpleTable<MiembroEquipo>
        rows={proyecto.equipo}
        rowKey={(m) => m.id}
        empty="El proyecto no tiene miembros. Solo el Monitor puede verlo."
        columns={[
          { label: 'Nombre', render: (m) => m.nombre },
          { label: 'Rol', render: (m) => ROL_EQUIPO[m.rol] ?? m.rol },
          ...(esMonitor
            ? [{
                label: '',
                align: 'right' as const,
                render: (m: MiembroEquipo) => (
                  <IconButton size="small" aria-label="Quitar del equipo" onClick={() => accion(() => proyectosApi.quitarMiembro(proyecto.id, m.id))}>
                    <DeleteIcon fontSize="small" />
                  </IconButton>
                ),
              }]
            : []),
        ]}
      />

      {esMonitor && (
        <Box mt={4}>
          <Button color="error" variant="outlined" startIcon={<DeleteIcon />} onClick={eliminarProyecto}>
            Eliminar proyecto
          </Button>
        </Box>
      )}

      <FormDialog
        open={dialogo}
        title="Agregar miembro al equipo"
        onClose={() => setDialogo(false)}
        fields={[
          {
            name: 'usuario_id', label: 'Usuario', type: 'select', required: true,
            options: disponibles.map((u) => ({ value: u.id, label: `${u.full_name || u.username} (${u.username})` })),
          },
          {
            name: 'rol', label: 'Rol', type: 'select', required: true, defaultValue: 'co_investigador',
            options: Object.entries(ROL_EQUIPO).map(([value, label]) => ({ value, label })),
          },
        ]}
        onSubmit={async (v) => {
          const u = disponibles.find((x) => String(x.id) === String(v.usuario_id))
          await proyectosApi.agregarMiembro(proyecto.id, {
            usuario_id: Number(v.usuario_id),
            nombre: u?.full_name || u?.username || '',
            rol: String(v.rol),
          })
          await refrescar('proyecto')
        }}
      />
    </Box>
  )
}
