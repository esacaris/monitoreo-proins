import { useQuery } from '@tanstack/react-query'
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Box,
  Chip,
  LinearProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import { ExpandMore as ExpandMoreIcon } from '@mui/icons-material'
import { recursosApi } from '../../services/proyectoService'
import type { Actividad, Hito } from '../../services/types'
import { fecha, soles } from '../../utils/format'

export default function HitosActividades({ proyectoId }: { proyectoId: number }) {
  const hitos = useQuery({ queryKey: ['hitos', proyectoId], queryFn: () => recursosApi.hitos(proyectoId) })
  const actividades = useQuery({ queryKey: ['actividades', proyectoId], queryFn: () => recursosApi.actividades(proyectoId) })

  return (
    <Box>
      <Typography variant="h6" gutterBottom>Hitos</Typography>
      {hitos.data?.length === 0 && (
        <Typography color="text.secondary" sx={{ mb: 2 }}>
          No hay hitos. Se cargan al importar el Plan Operativo (hoja 5.3) o la Matriz de Hitos.
        </Typography>
      )}
      {hitos.data?.map((h) => <HitoItem key={h.id} hito={h} />)}

      <Typography variant="h6" gutterBottom sx={{ mt: 4 }}>Cronograma de actividades</Typography>
      {actividades.data?.length === 0 ? (
        <Typography color="text.secondary">
          No hay actividades. Se cargan al importar el Plan Operativo (hoja 5.2).
        </Typography>
      ) : (
        actividades.data && <Cronograma actividades={actividades.data} />
      )}
    </Box>
  )
}

function HitoItem({ hito: h }: { hito: Hito }) {
  const presupuesto = h.presupuesto ?? h.indicadores.reduce((s, i) => s + (i.presupuesto_total || 0), 0)
  const detalles = [
    h.mes_inicio && h.mes_fin ? `Meses ${h.mes_inicio}–${h.mes_fin}` : null,
    h.fecha_inicio ? `${fecha(h.fecha_inicio)} – ${fecha(h.fecha_fin)}` : null,
    h.peso_fisico != null ? `Peso físico ${h.peso_fisico}%` : null,
    presupuesto ? soles(presupuesto) : null,
    `${h.indicadores.length} ${h.indicadores.length === 1 ? 'indicador' : 'indicadores'}`,
  ].filter(Boolean)

  return (
    <Accordion disableGutters>
      <AccordionSummary expandIcon={<ExpandMoreIcon />}>
        <Box flexGrow={1} minWidth={0} pr={1}>
          <Typography fontWeight={600}>Hito {h.numero_hito}</Typography>
          <Typography variant="body2" color="text.secondary">{detalles.join(' · ')}</Typography>
          <Box display="flex" alignItems="center" gap={1} mt={1}>
            <LinearProgress variant="determinate" value={Math.min(h.porcentaje_avance_fisico, 100)} sx={{ flexGrow: 1 }} />
            <Typography variant="body2" sx={{ minWidth: 90 }}>{h.porcentaje_avance_fisico}% avance</Typography>
          </Box>
        </Box>
      </AccordionSummary>
      <AccordionDetails>
        {h.indicadores.length === 0 ? (
          <Typography color="text.secondary">Sin indicadores.</Typography>
        ) : (
          <Box component="ol" sx={{ m: 0, pl: 3 }}>
            {h.indicadores.map((i) => (
              <li key={i.id}>
                <Typography variant="body2">{i.descripcion_indicador}</Typography>
              </li>
            ))}
          </Box>
        )}
      </AccordionDetails>
    </Accordion>
  )
}

function Cronograma({ actividades }: { actividades: Actividad[] }) {
  const ultimoMes = Math.max(12, ...actividades.flatMap((a) => a.meses.map((m) => m.mes)))
  const meses = Array.from({ length: ultimoMes }, (_, i) => i + 1)
  const componentes = [...new Set(actividades.map((a) => a.componente ?? 0))]
  const celda = { px: 0.25, py: 0.5, minWidth: 22, textAlign: 'center' as const, borderLeft: '1px solid', borderColor: 'divider' }

  return (
    <TableContainer sx={{ border: 1, borderColor: 'divider', borderRadius: 1 }}>
      <Table size="small" sx={{ '& td, & th': { fontSize: 12 } }}>
        <TableHead>
          <TableRow>
            <TableCell sx={{ minWidth: 260, position: 'sticky', left: 0, bgcolor: 'background.paper', zIndex: 1 }}>Actividad</TableCell>
            <TableCell sx={{ minWidth: 90 }}>Meta</TableCell>
            {meses.map((m) => <TableCell key={m} sx={celda}>{m}</TableCell>)}
          </TableRow>
        </TableHead>
        <TableBody>
          {componentes.map((c) => (
            <Componente key={c} numero={c} actividades={actividades.filter((a) => (a.componente ?? 0) === c)} meses={meses} celda={celda} />
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  )
}

function Componente({ numero, actividades, meses, celda }: {
  numero: number; actividades: Actividad[]; meses: number[]; celda: Record<string, unknown>
}) {
  return (
    <>
      <TableRow>
        <TableCell colSpan={2 + meses.length} sx={{ bgcolor: 'action.hover', fontWeight: 600 }}>
          {numero ? `Componente ${numero}` : 'Sin componente'}
        </TableCell>
      </TableRow>
      {actividades.map((a) => {
        const programados = new Set(a.meses.filter((m) => m.programado).map((m) => m.mes))
        return (
          <TableRow key={a.id}>
            <TableCell sx={{ position: 'sticky', left: 0, bgcolor: 'background.paper', zIndex: 1 }}>
              {a.descripcion}
              {a.medio_verificacion && (
                <Typography variant="caption" color="text.secondary" display="block">{a.medio_verificacion}</Typography>
              )}
            </TableCell>
            <TableCell>
              {a.cantidad_meta != null ? <Chip size="small" label={`${a.cantidad_meta} ${a.unidad_medida ?? ''}`.trim()} /> : '—'}
            </TableCell>
            {meses.map((m) => (
              <TableCell key={m} sx={{ ...celda, bgcolor: programados.has(m) ? 'primary.main' : undefined }} title={programados.has(m) ? `Mes ${m}` : undefined} />
            ))}
          </TableRow>
        )
      })}
    </>
  )
}
