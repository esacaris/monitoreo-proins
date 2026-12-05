import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import { Add as AddIcon } from '@mui/icons-material'
import FormDialog, { Field, FormValues } from '../components/FormDialog'
import { proyectosApi, usuariosApi } from '../services/proyectoService'
import { errorMessage } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { ESTADO_PROYECTO, fecha } from '../utils/format'

export default function Proyectos() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { user } = useAuth()
  const esMonitor = user?.role === 'monitor'
  const [dialogo, setDialogo] = useState(false)

  const { data: proyectos, isLoading, error } = useQuery({ queryKey: ['proyectos'], queryFn: proyectosApi.listar })
  const { data: usuarios } = useQuery({ queryKey: ['usuarios'], queryFn: usuariosApi.listar, enabled: esMonitor })

  const investigadores = (usuarios ?? []).filter((u) => u.role === 'usuario' && u.is_active)

  const campos: Field[] = [
    { name: 'codigo', label: 'Código', required: true, helperText: 'Ej.: PROINS-2024-001' },
    { name: 'titulo', label: 'Título', required: true, type: 'textarea' },
    { name: 'facultad', label: 'Facultad' },
    { name: 'linea_investigacion', label: 'Línea de investigación' },
    { name: 'laboratorio', label: 'Laboratorio' },
    { name: 'fecha_inicio', label: 'Fecha de inicio', type: 'date', required: true },
    { name: 'fecha_fin', label: 'Fecha de fin', type: 'date', required: true },
    { name: 'objetivo_general', label: 'Objetivo general', type: 'textarea' },
    ...(esMonitor
      ? [{
          name: 'investigador',
          label: 'Investigador principal',
          type: 'select' as const,
          options: investigadores.map((u) => ({ value: u.id, label: u.full_name || u.username })),
          helperText: 'Tendrá acceso al proyecto. Puede asignarlo después.',
        }]
      : []),
  ]

  const crear = async (v: FormValues) => {
    const investigador = investigadores.find((u) => String(u.id) === String(v.investigador))
    const nuevo = await proyectosApi.crear({
      codigo: String(v.codigo),
      titulo: String(v.titulo),
      facultad: (v.facultad as string) || undefined,
      linea_investigacion: (v.linea_investigacion as string) || undefined,
      laboratorio: (v.laboratorio as string) || undefined,
      objetivo_general: (v.objetivo_general as string) || undefined,
      fecha_inicio: String(v.fecha_inicio),
      fecha_fin: String(v.fecha_fin),
      equipo: investigador
        ? [{ usuario_id: investigador.id, nombre: investigador.full_name || investigador.username, rol: 'investigador_principal' }]
        : [],
    })
    await queryClient.invalidateQueries({ queryKey: ['proyectos'] })
    await queryClient.invalidateQueries({ queryKey: ['estadisticas'] })
    navigate(`/proyectos/${nuevo.id}`)
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3} gap={2} flexWrap="wrap">
        <Typography variant="h4">Proyectos de Investigación</Typography>
        <Button variant="contained" startIcon={<AddIcon />} onClick={() => setDialogo(true)}>
          Nuevo proyecto
        </Button>
      </Box>

      {isLoading && <CircularProgress />}
      {error && <Alert severity="error">{errorMessage(error, 'No se pudieron cargar los proyectos')}</Alert>}
      {proyectos && proyectos.length === 0 && (
        <Paper sx={{ p: 3 }}>
          <Typography color="text.secondary">
            {esMonitor ? 'Aún no hay proyectos registrados.' : 'Aún no participa en ningún proyecto. Cree uno o pida al Monitor que lo agregue al equipo.'}
          </Typography>
        </Paper>
      )}
      {proyectos && proyectos.length > 0 && (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Código</TableCell>
                <TableCell>Título</TableCell>
                <TableCell>Facultad</TableCell>
                <TableCell>Estado</TableCell>
                <TableCell>Inicio</TableCell>
                <TableCell>Fin</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {proyectos.map((p) => (
                <TableRow key={p.id} hover sx={{ cursor: 'pointer' }} onClick={() => navigate(`/proyectos/${p.id}`)}>
                  <TableCell sx={{ whiteSpace: 'nowrap' }}>{p.codigo}</TableCell>
                  <TableCell>{p.titulo}</TableCell>
                  <TableCell>{p.facultad || '—'}</TableCell>
                  <TableCell>
                    <Chip size="small" label={ESTADO_PROYECTO[p.estado]?.label ?? p.estado} color={ESTADO_PROYECTO[p.estado]?.color} />
                  </TableCell>
                  <TableCell>{fecha(p.fecha_inicio)}</TableCell>
                  <TableCell>{fecha(p.fecha_fin)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      <FormDialog open={dialogo} title="Nuevo proyecto" fields={campos} submitLabel="Crear proyecto" onClose={() => setDialogo(false)} onSubmit={crear} />
    </Box>
  )
}
