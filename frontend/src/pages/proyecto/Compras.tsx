import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Box,
  Button,
  Chip,
  LinearProgress,
  Step,
  StepContent,
  StepLabel,
  Stepper,
  Typography,
} from '@mui/material'
import { Add as AddIcon, ExpandMore as ExpandMoreIcon } from '@mui/icons-material'
import FormDialog, { Field, limpiar } from '../../components/FormDialog'
import { comprasApi } from '../../services/proyectoService'
import { errorMessage } from '../../services/api'
import type { Seguimiento, SolicitudCompra } from '../../services/types'
import { ESTADO_SOLICITUD, OFICINA, fecha, hoy, soles } from '../../utils/format'
import useRefrescar from './useRefrescar'

type Accion = { solicitud: SolicitudCompra; etapa: Seguimiento; estado: 'aprobado' | 'rechazado' | 'en_revision' }

const TITULO_ACCION = { aprobado: 'Aprobar etapa', rechazado: 'Registrar rechazo / observación', en_revision: 'Reabrir etapa' }

export default function Compras({ proyectoId }: { proyectoId: number }) {
  const refrescar = useRefrescar(proyectoId)
  const [nueva, setNueva] = useState(false)
  const [accion, setAccion] = useState<Accion | null>(null)
  const [error, setError] = useState('')
  const { data: solicitudes } = useQuery({ queryKey: ['compras', proyectoId], queryFn: () => comprasApi.listar(proyectoId) })

  const cancelar = async (s: SolicitudCompra) => {
    if (!window.confirm(`¿Cancelar la solicitud «${s.descripcion}»?`)) return
    try {
      await comprasApi.cancelar(s.id)
      await refrescar('compras')
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  const camposAccion: Field[] = [
    { name: 'fecha', label: accion?.estado === 'aprobado' ? 'Fecha de salida de la oficina' : 'Fecha', type: 'date', required: true, defaultValue: hoy() },
    { name: 'responsable', label: 'Responsable en la oficina' },
    { name: 'observaciones', label: 'Observaciones', type: 'textarea', required: accion?.estado === 'rechazado' },
  ]

  return (
    <Box>
      {error && <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError('')}>{error}</Alert>}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">Solicitudes de compra y servicio</Typography>
        <Button startIcon={<AddIcon />} onClick={() => setNueva(true)}>Nueva solicitud</Button>
      </Box>

      {solicitudes?.length === 0 && <Typography color="text.secondary">No hay solicitudes registradas.</Typography>}

      {solicitudes?.map((s) => {
        const aprobadas = s.seguimientos.filter((e) => e.estado === 'aprobado').length
        const activa = s.seguimientos.findIndex((e) => e.estado === 'en_revision' || e.estado === 'rechazado')
        const cerrada = s.estado === 'completada' || s.estado === 'cancelada'
        return (
          <Accordion key={s.id} disableGutters>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box flexGrow={1} minWidth={0} pr={1}>
                <Box display="flex" gap={1} alignItems="center" flexWrap="wrap">
                  <Typography fontWeight={600}>{s.descripcion}</Typography>
                  <Chip size="small" label={s.tipo === 'bien' ? 'Bien' : 'Servicio'} variant="outlined" />
                  <Chip size="small" label={ESTADO_SOLICITUD[s.estado]?.label ?? s.estado} color={ESTADO_SOLICITUD[s.estado]?.color} />
                </Box>
                <Typography variant="body2" color="text.secondary">
                  Solicitada el {fecha(s.fecha_solicitud)}
                  {s.costo_total ? ` · ${soles(s.costo_total)}` : ''}
                  {s.etapa_actual ? ` · Etapa actual: ${OFICINA[s.etapa_actual] ?? s.etapa_actual}` : ''}
                  {` · ${aprobadas} de ${s.seguimientos.length} etapas`}
                </Typography>
                <LinearProgress variant="determinate" value={(aprobadas / s.seguimientos.length) * 100} sx={{ mt: 1 }} />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Stepper orientation="vertical" activeStep={activa === -1 ? s.seguimientos.length : activa}>
                {s.seguimientos.map((e) => (
                  <Step key={e.id} completed={e.estado === 'aprobado'} expanded={e.estado === 'en_revision' || e.estado === 'rechazado'}>
                    <StepLabel
                      error={e.estado === 'rechazado'}
                      optional={<Typography variant="caption" color="text.secondary">{detalleEtapa(e)}</Typography>}
                    >
                      {OFICINA[e.oficina] ?? e.oficina}
                    </StepLabel>
                    <StepContent>
                      {e.observaciones && <Typography variant="body2" sx={{ mb: 1 }}>Observaciones: {e.observaciones}</Typography>}
                      {!cerrada && e.estado === 'en_revision' && (
                        <Box display="flex" gap={1} flexWrap="wrap">
                          <Button size="small" variant="contained" onClick={() => setAccion({ solicitud: s, etapa: e, estado: 'aprobado' })}>
                            Aprobar y pasar a la siguiente
                          </Button>
                          <Button size="small" color="error" onClick={() => setAccion({ solicitud: s, etapa: e, estado: 'rechazado' })}>
                            Rechazar / observar
                          </Button>
                        </Box>
                      )}
                      {!cerrada && e.estado === 'rechazado' && (
                        <Button size="small" variant="outlined" onClick={() => setAccion({ solicitud: s, etapa: e, estado: 'en_revision' })}>
                          Reabrir etapa (observación subsanada)
                        </Button>
                      )}
                    </StepContent>
                  </Step>
                ))}
              </Stepper>
              {!cerrada && (
                <Button size="small" color="inherit" sx={{ mt: 2 }} onClick={() => cancelar(s)}>
                  Cancelar solicitud
                </Button>
              )}
            </AccordionDetails>
          </Accordion>
        )
      })}

      <FormDialog
        open={nueva}
        title="Nueva solicitud"
        onClose={() => setNueva(false)}
        fields={[
          { name: 'tipo', label: 'Tipo', type: 'select', required: true, defaultValue: 'bien', options: [{ value: 'bien', label: 'Bien' }, { value: 'servicio', label: 'Servicio' }] },
          { name: 'descripcion', label: 'Descripción', type: 'textarea', required: true },
          { name: 'cantidad', label: 'Cantidad', type: 'number' },
          { name: 'unidad_medida', label: 'Unidad de medida' },
          { name: 'costo_total', label: 'Costo total estimado (S/)', type: 'number' },
          { name: 'clasificador', label: 'Clasificador de gasto' },
          { name: 'numero_oficio', label: 'N° de oficio' },
          { name: 'fecha_solicitud', label: 'Fecha de solicitud', type: 'date', required: true, defaultValue: hoy() },
        ]}
        onSubmit={async (v) => {
          await comprasApi.crear({ ...limpiar(v, ['cantidad', 'costo_total']), proyecto_id: proyectoId })
          await refrescar('compras')
        }}
      />

      <FormDialog
        open={accion !== null}
        title={accion ? `${TITULO_ACCION[accion.estado]}: ${OFICINA[accion.etapa.oficina] ?? accion.etapa.oficina}` : ''}
        submitLabel="Confirmar"
        onClose={() => setAccion(null)}
        fields={camposAccion}
        onSubmit={async (v) => {
          if (!accion) return
          await comprasApi.actualizarEtapa(accion.solicitud.id, accion.etapa.oficina, {
            estado: accion.estado,
            ...(limpiar(v) as { fecha?: string; responsable?: string; observaciones?: string }),
          })
          await refrescar('compras')
        }}
      />
    </Box>
  )
}

function detalleEtapa(e: Seguimiento): string {
  const partes = []
  if (e.fecha_ingreso) partes.push(`Ingreso ${fecha(e.fecha_ingreso)}`)
  if (e.fecha_salida) partes.push(`Salida ${fecha(e.fecha_salida)}`)
  if (e.dias_transcurridos !== null) partes.push(`${e.dias_transcurridos} días`)
  if (e.responsable) partes.push(e.responsable)
  if (e.estado === 'rechazado') partes.push('Rechazada')
  return partes.join(' · ')
}
