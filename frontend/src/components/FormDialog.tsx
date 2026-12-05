import { useEffect, useState } from 'react'
import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  MenuItem,
  Stack,
  TextField,
} from '@mui/material'
import { errorMessage } from '../services/api'

export interface Field {
  name: string
  label: string
  type?: 'text' | 'number' | 'date' | 'select' | 'textarea' | 'file' | 'password' | 'email'
  options?: { value: string | number; label: string }[]
  required?: boolean
  defaultValue?: string
  helperText?: string
}

export type FormValues = Record<string, string | File | null>

interface Props {
  open: boolean
  title: string
  fields: Field[]
  submitLabel?: string
  onClose: () => void
  onSubmit: (values: FormValues) => Promise<unknown>
}

const initial = (fields: Field[]): FormValues =>
  Object.fromEntries(fields.map((f) => [f.name, f.type === 'file' ? null : f.defaultValue ?? '']))

export default function FormDialog({ open, title, fields, submitLabel = 'Guardar', onClose, onSubmit }: Props) {
  const [values, setValues] = useState<FormValues>(() => initial(fields))
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (open) {
      setValues(initial(fields))
      setError('')
    }
    // Reiniciar solo al abrir: `fields` suele crearse en cada render del padre.
  }, [open])

  const set = (name: string, value: string | File | null) => setValues((v) => ({ ...v, [name]: value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await onSubmit(values)
      onClose()
    } catch (err) {
      setError(errorMessage(err, 'No se pudo guardar'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Dialog open={open} onClose={saving ? undefined : onClose} fullWidth maxWidth="sm">
      <form onSubmit={handleSubmit}>
        <DialogTitle>{title}</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ mt: 1 }}>
            {error && <Alert severity="error">{error}</Alert>}
            {fields.map((f) => {
              if (f.type === 'file') {
                const file = values[f.name] as File | null
                return (
                  <Button key={f.name} variant="outlined" component="label">
                    {file ? file.name : f.label}
                    <input
                      type="file"
                      hidden
                      required={f.required}
                      onChange={(e) => set(f.name, e.target.files?.[0] ?? null)}
                    />
                  </Button>
                )
              }
              return (
                <TextField
                  key={f.name}
                  name={f.name}
                  label={f.label}
                  required={f.required}
                  type={f.type === 'select' || f.type === 'textarea' ? undefined : f.type}
                  select={f.type === 'select'}
                  multiline={f.type === 'textarea'}
                  minRows={f.type === 'textarea' ? 3 : undefined}
                  value={(values[f.name] as string) ?? ''}
                  onChange={(e) => set(f.name, e.target.value)}
                  helperText={f.helperText}
                  InputLabelProps={f.type === 'date' ? { shrink: true } : undefined}
                  inputProps={f.type === 'number' ? { step: 'any', min: 0 } : undefined}
                  fullWidth
                >
                  {f.options?.map((o) => (
                    <MenuItem key={o.value} value={o.value}>
                      {o.label}
                    </MenuItem>
                  ))}
                </TextField>
              )
            })}
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={onClose} disabled={saving}>
            Cancelar
          </Button>
          <Button type="submit" variant="contained" disabled={saving}>
            {submitLabel}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

/** Convierte cadenas vacías en null y los campos numéricos indicados en números. */
export function limpiar(values: FormValues, numericos: string[] = []): Record<string, unknown> {
  return Object.fromEntries(
    Object.entries(values).map(([k, v]) => {
      if (v === '' || v === null) return [k, null]
      if (numericos.includes(k) && typeof v === 'string') return [k, Number(v)]
      return [k, v]
    })
  )
}
