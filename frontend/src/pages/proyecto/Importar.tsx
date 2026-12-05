import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Alert, Box, Button, Card, CardContent, Checkbox, FormControlLabel, Grid, TextField, Typography } from '@mui/material'
import { Upload as UploadIcon } from '@mui/icons-material'
import { importacionApi, TipoImportacion } from '../../services/proyectoService'
import { errorMessage } from '../../services/api'
import { soles } from '../../utils/format'

const FORMATOS: { tipo: TipoImportacion; titulo: string; descripcion: string; reemplazable: boolean }[] = [
  {
    tipo: 'plan-operativo',
    titulo: 'Plan Operativo',
    descripcion: 'Hojas «anexo 5.1» (datos generales), «5.2» (actividades por componente), «5.3» (hitos e indicadores) y «5.4» (programación financiera por rubro).',
    reemplazable: true,
  },
  {
    tipo: 'matriz-hitos',
    titulo: 'Matriz de Hitos',
    descripcion: 'Hoja «3.1». Si un hito ya existe se actualiza; sus informes se conservan.',
    reemplazable: false,
  },
  {
    tipo: 'informe-trimestral',
    titulo: 'Informe Trimestral',
    descripcion: 'Hojas «TRIM» (avance técnico) y «FINANCIERO TRI» (gastos).',
    reemplazable: true,
  },
]

export default function Importar({ proyectoId }: { proyectoId: number }) {
  return (
    <Box>
      <Typography color="text.secondary" sx={{ mb: 2 }}>
        Suba los formatos oficiales en Excel (.xlsx). El sistema busca la fila de encabezados de cada hoja, así que puede haber títulos encima de la tabla.
      </Typography>
      <Grid container spacing={2}>
        {FORMATOS.map((f) => (
          <Grid item xs={12} md={4} key={f.tipo}>
            <Formato proyectoId={proyectoId} {...f} />
          </Grid>
        ))}
      </Grid>
    </Box>
  )
}

function Formato({ proyectoId, tipo, titulo, descripcion, reemplazable }: { proyectoId: number } & (typeof FORMATOS)[number]) {
  const queryClient = useQueryClient()
  const [archivo, setArchivo] = useState<File | null>(null)
  const [reemplazar, setReemplazar] = useState(false)
  const [trimestre, setTrimestre] = useState('1')
  const [enviando, setEnviando] = useState(false)
  const [resultado, setResultado] = useState<{ ok: boolean; texto: string; avisos: string[] } | null>(null)

  const importar = async () => {
    if (!archivo) return
    setEnviando(true)
    setResultado(null)
    try {
      const r = await importacionApi.importar(tipo, proyectoId, archivo, {
        reemplazar,
        trimestre: tipo === 'informe-trimestral' ? Number(trimestre) : undefined,
      })
      const conteos = Object.entries(r)
        .filter(([k, v]) => typeof v === 'number' && k !== 'success')
        .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${k.includes('presupuesto') ? soles(v as number) : v}`)
        .join(' · ')
      setResultado({ ok: true, texto: `${r.message ?? 'Importado'}. ${conteos}`, avisos: r.errores ?? [] })
      await queryClient.invalidateQueries({ predicate: (q) => q.queryKey.includes(proyectoId) || q.queryKey[0] === 'estadisticas' })
    } catch (err) {
      setResultado({ ok: false, texto: errorMessage(err, 'No se pudo importar'), avisos: [] })
    } finally {
      setEnviando(false)
    }
  }

  return (
    <Card variant="outlined" sx={{ height: '100%' }}>
      <CardContent>
        <Typography variant="h6">{titulo}</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>{descripcion}</Typography>
        <Button variant="outlined" component="label" fullWidth sx={{ mb: 1, textTransform: 'none' }}>
          {archivo ? archivo.name : 'Elegir archivo .xlsx'}
          <input type="file" hidden accept=".xlsx,.xlsm" onChange={(e) => setArchivo(e.target.files?.[0] ?? null)} />
        </Button>
        {tipo === 'informe-trimestral' && (
          <TextField
            label="Trimestre" type="number" size="small" fullWidth sx={{ my: 1 }}
            value={trimestre} inputProps={{ min: 1, max: 40 }}
            onChange={(e) => setTrimestre(e.target.value)}
          />
        )}
        {reemplazable && (
          <FormControlLabel
            control={<Checkbox checked={reemplazar} onChange={(e) => setReemplazar(e.target.checked)} />}
            label={<Typography variant="body2">Reemplazar datos ya importados</Typography>}
          />
        )}
        <Button variant="contained" fullWidth startIcon={<UploadIcon />} disabled={!archivo || enviando} onClick={importar} sx={{ mt: 1 }}>
          {enviando ? 'Importando…' : 'Importar'}
        </Button>
        {resultado && (
          <Alert severity={resultado.ok ? (resultado.avisos.length ? 'warning' : 'success') : 'error'} sx={{ mt: 2 }}>
            {resultado.texto}
            {resultado.avisos.map((a) => (
              <div key={a}>• {a}</div>
            ))}
          </Alert>
        )}
      </CardContent>
    </Card>
  )
}
