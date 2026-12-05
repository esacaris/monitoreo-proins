import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Alert, Box, Button, IconButton, Typography } from '@mui/material'
import { Delete as DeleteIcon, Download as DownloadIcon, Upload as UploadIcon } from '@mui/icons-material'
import FormDialog from '../../components/FormDialog'
import SimpleTable from '../../components/SimpleTable'
import { documentosApi } from '../../services/proyectoService'
import { errorMessage } from '../../services/api'
import type { Documento } from '../../services/types'
import { TIPO_DOCUMENTO, fecha, tamano } from '../../utils/format'
import useRefrescar from './useRefrescar'

export default function Documentos({ proyectoId }: { proyectoId: number }) {
  const [dialogo, setDialogo] = useState(false)
  const [error, setError] = useState('')
  const refrescar = useRefrescar(proyectoId)
  const { data } = useQuery({ queryKey: ['documentos', proyectoId], queryFn: () => documentosApi.listar(proyectoId) })

  const ejecutar = async (fn: () => Promise<unknown>) => {
    setError('')
    try {
      await fn()
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  return (
    <Box>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
        <Typography variant="h6">Documentos del proyecto</Typography>
        <Button startIcon={<UploadIcon />} onClick={() => setDialogo(true)}>Subir documento</Button>
      </Box>
      <SimpleTable<Documento>
        rows={data}
        rowKey={(d) => d.id}
        empty="No hay documentos."
        columns={[
          { label: 'Tipo', render: (d) => TIPO_DOCUMENTO[d.tipo] ?? d.tipo },
          { label: 'Título', render: (d) => d.titulo },
          { label: 'N°', render: (d) => d.numero_documento || '—' },
          { label: 'Archivo', render: (d) => `${d.archivo_nombre ?? ''} (${tamano(d.archivo_tamano)})` },
          { label: 'Subido', render: (d) => fecha(d.fecha_subida) },
          {
            label: '', align: 'right',
            render: (d) => (
              <Box whiteSpace="nowrap">
                <IconButton size="small" aria-label="Descargar" onClick={() => ejecutar(() => documentosApi.descargar(d))}>
                  <DownloadIcon fontSize="small" />
                </IconButton>
                <IconButton
                  size="small"
                  aria-label="Eliminar"
                  onClick={() => window.confirm(`¿Eliminar «${d.titulo}»?`) && ejecutar(async () => {
                    await documentosApi.eliminar(d.id)
                    await refrescar('documentos')
                  })}
                >
                  <DeleteIcon fontSize="small" />
                </IconButton>
              </Box>
            ),
          },
        ]}
      />
      <FormDialog
        open={dialogo}
        title="Subir documento"
        submitLabel="Subir"
        onClose={() => setDialogo(false)}
        fields={[
          { name: 'file', label: 'Seleccionar archivo (máx. 50 MB)', type: 'file', required: true },
          {
            name: 'tipo', label: 'Tipo de documento', type: 'select', required: true, defaultValue: 'oficio',
            options: Object.entries(TIPO_DOCUMENTO).map(([value, label]) => ({ value, label })),
          },
          { name: 'titulo', label: 'Título', required: true },
          { name: 'numero_documento', label: 'N° de documento' },
          { name: 'autor', label: 'Autor / responsable' },
          { name: 'descripcion', label: 'Descripción', type: 'textarea' },
        ]}
        onSubmit={async (v) => {
          if (!v.file) throw new Error('Seleccione un archivo')
          const form = new FormData()
          form.append('proyecto_id', String(proyectoId))
          Object.entries(v).forEach(([k, val]) => {
            if (val) form.append(k, val)
          })
          await documentosApi.subir(form)
          await refrescar('documentos')
        }}
      />
    </Box>
  )
}
