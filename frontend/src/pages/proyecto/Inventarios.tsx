import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Alert, Box, Button, IconButton, Typography } from '@mui/material'
import { Add as AddIcon, Delete as DeleteIcon } from '@mui/icons-material'
import FormDialog, { limpiar } from '../../components/FormDialog'
import SimpleTable from '../../components/SimpleTable'
import { recursosApi } from '../../services/proyectoService'
import { errorMessage } from '../../services/api'
import type { ItemInventario } from '../../services/types'
import { fecha, hoy } from '../../utils/format'
import useRefrescar from './useRefrescar'

type Clase = 'materiales' | 'insumos'

export default function Inventarios({ proyectoId }: { proyectoId: number }) {
  return (
    <Box>
      <Seccion proyectoId={proyectoId} clase="materiales" titulo="Materiales y bienes duraderos" />
      <Box mt={4} />
      <Seccion proyectoId={proyectoId} clase="insumos" titulo="Insumos de laboratorio" />
    </Box>
  )
}

function Seccion({ proyectoId, clase, titulo }: { proyectoId: number; clase: Clase; titulo: string }) {
  const [dialogo, setDialogo] = useState(false)
  const [error, setError] = useState('')
  const refrescar = useRefrescar(proyectoId)
  const { data } = useQuery({
    queryKey: [clase, proyectoId],
    queryFn: () => (clase === 'materiales' ? recursosApi.materiales(proyectoId) : recursosApi.insumos(proyectoId)),
  })

  const eliminar = async (item: ItemInventario) => {
    if (!window.confirm(`¿Eliminar «${item.descripcion}» del inventario?`)) return
    try {
      await recursosApi.eliminarInventario(clase, item.id)
      await refrescar(clase)
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  return (
    <Box>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
        <Typography variant="h6">{titulo}</Typography>
        <Button startIcon={<AddIcon />} onClick={() => setDialogo(true)}>Registrar ingreso</Button>
      </Box>
      <SimpleTable<ItemInventario>
        rows={data}
        rowKey={(i) => i.id}
        empty="Sin registros."
        columns={[
          { label: 'N° registro', render: (i) => i.numero_registro || '—' },
          { label: 'Ingreso', render: (i) => fecha(i.fecha_ingreso) },
          { label: 'Descripción', render: (i) => i.descripcion },
          { label: 'Marca', render: (i) => i.marca || '—' },
          { label: 'Cantidad', align: 'right', render: (i) => i.cantidad },
          { label: 'Evaluación', render: (i) => (i.evaluacion === 'C' ? 'Conforme' : i.evaluacion === 'NC' ? 'No conforme' : '—') },
          { label: 'Responsable', render: (i) => i.responsable || '—' },
          {
            label: '', align: 'right',
            render: (i) => (
              <IconButton size="small" aria-label="Eliminar registro" onClick={() => eliminar(i)}>
                <DeleteIcon fontSize="small" />
              </IconButton>
            ),
          },
        ]}
      />
      <FormDialog
        open={dialogo}
        title={`Registrar ingreso: ${titulo.toLowerCase()}`}
        onClose={() => setDialogo(false)}
        fields={[
          { name: 'descripcion', label: 'Descripción', required: true },
          { name: 'cantidad', label: 'Cantidad', type: 'number', required: true },
          { name: 'fecha_ingreso', label: 'Fecha de ingreso', type: 'date', required: true, defaultValue: hoy() },
          { name: 'numero_registro', label: 'N° de registro' },
          { name: 'marca', label: 'Marca' },
          {
            name: 'evaluacion', label: 'Evaluación', type: 'select',
            options: [{ value: 'C', label: 'Conforme' }, { value: 'NC', label: 'No conforme' }],
          },
          { name: 'responsable', label: 'Responsable' },
          { name: 'observaciones', label: 'Observaciones', type: 'textarea' },
        ]}
        onSubmit={async (v) => {
          await recursosApi.crearInventario(clase, { ...limpiar(v, ['cantidad']), proyecto_id: proyectoId })
          await refrescar(clase)
        }}
      />
    </Box>
  )
}
