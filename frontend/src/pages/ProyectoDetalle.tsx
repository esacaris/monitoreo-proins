import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Alert, Box, Card, CardContent, Chip, CircularProgress, Grid, Paper, Tab, Tabs, Typography } from '@mui/material'
import { proyectosApi } from '../services/proyectoService'
import { errorMessage } from '../services/api'
import { ESTADO_PROYECTO, ejecucion, soles } from '../utils/format'
import General from './proyecto/General'
import HitosActividades from './proyecto/HitosActividades'
import Presupuesto from './proyecto/Presupuesto'
import Compras from './proyecto/Compras'
import Inventarios from './proyecto/Inventarios'
import Documentos from './proyecto/Documentos'
import Importar from './proyecto/Importar'

const PESTANAS = ['Información general', 'Hitos y actividades', 'Presupuesto', 'Compras y servicios', 'Inventarios', 'Documentos', 'Importar Excel']

export default function ProyectoDetalle() {
  const id = Number(useParams().id)
  const [tab, setTab] = useState(0)

  const proyecto = useQuery({ queryKey: ['proyecto', id], queryFn: () => proyectosApi.obtener(id) })
  const resumen = useQuery({ queryKey: ['resumen', id], queryFn: () => proyectosApi.resumen(id) })

  if (proyecto.isLoading) return <CircularProgress />
  if (proyecto.error || !proyecto.data) {
    return <Alert severity="error">{errorMessage(proyecto.error, 'No se pudo cargar el proyecto')}</Alert>
  }

  const p = proyecto.data
  const r = resumen.data
  const indicadores = [
    { titulo: 'Avance físico', valor: r ? `${r.avance_fisico}%` : '—' },
    { titulo: 'Ejecución presupuestal', valor: r ? ejecucion(r.porcentaje_ejecucion, r.presupuesto_programado) : '—', detalle: !r ? '' : r.presupuesto_programado > 0 ? `${soles(r.monto_ejecutado)} de ${soles(r.presupuesto_programado)}` : `${soles(r.monto_ejecutado)} gastado; falta importar el Plan Operativo` },
    { titulo: 'Hitos', valor: r ? String(r.total_hitos) : '—' },
    { titulo: 'Compras en trámite', valor: r ? `${r.compras_en_tramite} de ${r.total_compras}` : '—' },
  ]

  return (
    <Box>
      <Box mb={3}>
        <Box display="flex" alignItems="center" gap={1} flexWrap="wrap">
          <Typography color="text.secondary">{p.codigo}</Typography>
          <Chip size="small" label={ESTADO_PROYECTO[p.estado]?.label ?? p.estado} color={ESTADO_PROYECTO[p.estado]?.color} />
        </Box>
        <Typography variant="h5">{p.titulo}</Typography>
      </Box>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        {indicadores.map((i) => (
          <Grid item xs={6} md={3} key={i.titulo}>
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography color="text.secondary" variant="body2" gutterBottom>
                  {i.titulo}
                </Typography>
                <Typography variant="h5">{i.valor}</Typography>
                {i.detalle && (
                  <Typography variant="caption" color="text.secondary">
                    {i.detalle}
                  </Typography>
                )}
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Paper>
        <Tabs value={tab} onChange={(_, v) => setTab(v)} variant="scrollable" scrollButtons="auto">
          {PESTANAS.map((t) => (
            <Tab key={t} label={t} />
          ))}
        </Tabs>
        <Box sx={{ p: { xs: 2, sm: 3 } }}>
          {tab === 0 && <General proyecto={p} />}
          {tab === 1 && <HitosActividades proyectoId={id} />}
          {tab === 2 && <Presupuesto proyectoId={id} />}
          {tab === 3 && <Compras proyectoId={id} />}
          {tab === 4 && <Inventarios proyectoId={id} />}
          {tab === 5 && <Documentos proyectoId={id} />}
          {tab === 6 && <Importar proyectoId={id} />}
        </Box>
      </Paper>
    </Box>
  )
}
