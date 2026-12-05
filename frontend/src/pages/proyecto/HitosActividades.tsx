import { useQuery } from '@tanstack/react-query'
import { Box, LinearProgress, Typography } from '@mui/material'
import SimpleTable from '../../components/SimpleTable'
import { recursosApi } from '../../services/proyectoService'
import type { Actividad, Hito } from '../../services/types'
import { fecha, soles } from '../../utils/format'

export default function HitosActividades({ proyectoId }: { proyectoId: number }) {
  const hitos = useQuery({ queryKey: ['hitos', proyectoId], queryFn: () => recursosApi.hitos(proyectoId) })
  const actividades = useQuery({ queryKey: ['actividades', proyectoId], queryFn: () => recursosApi.actividades(proyectoId) })

  return (
    <Box>
      <Typography variant="h6" gutterBottom>Hitos</Typography>
      <SimpleTable<Hito>
        rows={hitos.data}
        rowKey={(h) => h.id}
        empty="No hay hitos. Impórtelos desde la Matriz de Hitos en la pestaña «Importar Excel»."
        columns={[
          { label: 'N°', render: (h) => h.numero_hito },
          { label: 'Periodo', render: (h) => `${fecha(h.fecha_inicio)} – ${fecha(h.fecha_fin)}`, minWidth: 180 },
          { label: 'Indicadores', render: (h) => h.indicadores.map((i) => `${i.n_indicador ?? ''} ${i.descripcion_indicador}`.trim()).join('; ') || '—' },
          { label: 'Presupuesto', align: 'right', render: (h) => soles(h.indicadores.reduce((s, i) => s + (i.presupuesto_total || 0), 0)) },
          {
            label: 'Avance físico', minWidth: 120,
            render: (h) => (
              <Box>
                <Typography variant="body2">{h.porcentaje_avance_fisico}%</Typography>
                <LinearProgress variant="determinate" value={Math.min(h.porcentaje_avance_fisico, 100)} />
              </Box>
            ),
          },
        ]}
      />

      <Typography variant="h6" gutterBottom sx={{ mt: 4 }}>Actividades del plan operativo</Typography>
      <SimpleTable<Actividad>
        rows={actividades.data}
        rowKey={(a) => a.id}
        empty="No hay actividades. Impórtelas desde el Plan Operativo en la pestaña «Importar Excel»."
        columns={[
          { label: 'Comp.', render: (a) => a.componente ?? '—' },
          { label: 'Actividad', render: (a) => a.descripcion },
          { label: 'Meta', render: (a) => [a.cantidad_meta, a.unidad_medida].filter(Boolean).join(' ') || '—' },
          { label: 'Meses programados', render: (a) => a.meses.filter((m) => m.programado).map((m) => m.mes).join(', ') || '—' },
        ]}
      />
    </Box>
  )
}
