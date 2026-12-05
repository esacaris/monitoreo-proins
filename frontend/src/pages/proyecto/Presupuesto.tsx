import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Accordion, AccordionDetails, AccordionSummary, Alert, Box, Button, IconButton, Typography } from '@mui/material'
import { Add as AddIcon, Delete as DeleteIcon, ExpandMore as ExpandMoreIcon } from '@mui/icons-material'
import FormDialog, { limpiar } from '../../components/FormDialog'
import SimpleTable from '../../components/SimpleTable'
import { proyectosApi, recursosApi } from '../../services/proyectoService'
import { errorMessage } from '../../services/api'
import type { Gasto, ProgramacionFinanciera } from '../../services/types'
import { fecha, soles } from '../../utils/format'
import useRefrescar from './useRefrescar'

const FASES = ['compromiso', 'devengado', 'girado', 'pagado'].map((f) => ({ value: f, label: f[0].toUpperCase() + f.slice(1) }))

export default function Presupuesto({ proyectoId }: { proyectoId: number }) {
  const [dialogo, setDialogo] = useState(false)
  const [error, setError] = useState('')
  const refrescar = useRefrescar(proyectoId)
  const gastos = useQuery({ queryKey: ['gastos', proyectoId], queryFn: () => recursosApi.gastos(proyectoId) })
  const resumen = useQuery({ queryKey: ['resumen', proyectoId], queryFn: () => proyectosApi.resumen(proyectoId) })
  const programacion = useQuery({ queryKey: ['programacion', proyectoId], queryFn: () => recursosApi.programacion(proyectoId) })

  const eliminar = async (g: Gasto) => {
    if (!window.confirm(`¿Eliminar el gasto «${g.descripcion_gasto}»?`)) return
    try {
      await recursosApi.eliminarGasto(g.id)
      await refrescar('gastos')
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  const r = resumen.data
  return (
    <Box>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      {r && (
        <Typography sx={{ mb: 2 }}>
          Programado: <b>{soles(r.presupuesto_programado)}</b> · Ejecutado: <b>{soles(r.monto_ejecutado)}</b> ·
          Saldo: <b>{soles(r.presupuesto_programado - r.monto_ejecutado)}</b>
          {r.presupuesto_programado > 0 ? ` (${r.porcentaje_ejecucion}% ejecutado)` : ' (importe el Plan Operativo para cargar la programación)'}
        </Typography>
      )}
      {programacion.data && programacion.data.length > 0 && <ProgramacionPorRubro filas={programacion.data} />}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={1} mt={programacion.data?.length ? 4 : 0}>
        <Typography variant="h6">Gastos registrados</Typography>
        <Button startIcon={<AddIcon />} onClick={() => setDialogo(true)}>Registrar gasto</Button>
      </Box>
      <SimpleTable<Gasto>
        rows={gastos.data}
        rowKey={(g) => g.id}
        empty="No hay gastos registrados."
        columns={[
          { label: 'Partida', render: (g) => g.partida_presupuestal || '—' },
          { label: 'Descripción', render: (g) => g.descripcion_gasto },
          { label: 'O/S – O/C', render: (g) => [g.num_os_oc, fecha(g.fecha_os_oc)].filter((x) => x && x !== '—').join(' · ') || '—' },
          { label: 'SIAF', render: (g) => g.registro_siaf || '—' },
          { label: 'Fase', render: (g) => g.fase || '—' },
          { label: 'Trim.', render: (g) => g.trimestre ?? '—' },
          { label: 'Importe', align: 'right', render: (g) => soles(g.importe_total) },
          {
            label: '', align: 'right',
            render: (g) => (
              <IconButton size="small" aria-label="Eliminar gasto" onClick={() => eliminar(g)}>
                <DeleteIcon fontSize="small" />
              </IconButton>
            ),
          },
        ]}
      />

      <FormDialog
        open={dialogo}
        title="Registrar gasto"
        onClose={() => setDialogo(false)}
        fields={[
          { name: 'descripcion_gasto', label: 'Descripción del gasto', required: true },
          { name: 'importe_total', label: 'Importe total (S/)', type: 'number', required: true },
          { name: 'partida_presupuestal', label: 'Partida presupuestal' },
          { name: 'num_os_oc', label: 'N° O/S – O/C' },
          { name: 'fecha_os_oc', label: 'Fecha O/S – O/C', type: 'date' },
          { name: 'registro_siaf', label: 'Registro SIAF' },
          { name: 'fase', label: 'Fase', type: 'select', options: FASES },
          { name: 'trimestre', label: 'Trimestre', type: 'number' },
        ]}
        onSubmit={async (v) => {
          await recursosApi.crearGasto({ ...limpiar(v, ['importe_total', 'trimestre']), proyecto_id: proyectoId, tipo_periodo: 'trimestral' })
          await refrescar('gastos')
        }}
      />
    </Box>
  )
}

interface Partida {
  clave: string
  denominacion: string
  clasificador: string | null
  total: number
  meses: number[]
}

function ProgramacionPorRubro({ filas }: { filas: ProgramacionFinanciera[] }) {
  const rubros = new Map<string, Map<string, Partida>>()
  for (const f of filas) {
    const rubro = f.rubro || 'Sin rubro'
    const clave = [f.clasificador, f.codigo, f.denominacion_gasto].join('|')
    const partidas = rubros.get(rubro) ?? new Map<string, Partida>()
    const p = partidas.get(clave) ?? { clave, denominacion: f.denominacion_gasto, clasificador: f.clasificador, total: 0, meses: [] }
    p.total += f.monto_programado
    if (!p.meses.includes(f.mes)) p.meses.push(f.mes)
    partidas.set(clave, p)
    rubros.set(rubro, partidas)
  }
  const totalGeneral = filas.reduce((s, f) => s + f.monto_programado, 0)

  return (
    <Box>
      <Typography variant="h6" gutterBottom>Programación financiera por rubro</Typography>
      {[...rubros.entries()].map(([rubro, partidas]) => {
        const lista = [...partidas.values()]
        const total = lista.reduce((s, p) => s + p.total, 0)
        return (
          <Accordion key={rubro} disableGutters>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box display="flex" justifyContent="space-between" flexGrow={1} gap={2} pr={1} flexWrap="wrap">
                <Typography fontWeight={600}>{rubro}</Typography>
                <Typography>
                  {soles(total)}{' '}
                  <Typography component="span" variant="body2" color="text.secondary">
                    ({((total / totalGeneral) * 100).toFixed(1)}% · {lista.length} partidas)
                  </Typography>
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <SimpleTable<Partida>
                rows={lista}
                rowKey={(p) => p.clave}
                empty=""
                columns={[
                  { label: 'Descripción', render: (p) => p.denominacion },
                  { label: 'Clasificador', render: (p) => p.clasificador || '—' },
                  { label: 'Meses', render: (p) => p.meses.sort((a, b) => a - b).join(', ') },
                  { label: 'Programado', align: 'right', render: (p) => soles(p.total) },
                ]}
              />
            </AccordionDetails>
          </Accordion>
        )
      })}
    </Box>
  )
}
