import { useState } from 'react'
import {
  Box,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  Chip,
} from '@mui/material'
import { Add as AddIcon } from '@mui/icons-material'
import { useNavigate } from 'react-router-dom'

// Datos de ejemplo
const proyectosEjemplo = [
  {
    id: 1,
    codigo: 'PROINS-2024-001',
    titulo: 'Desarrollo de Materiales Perovskitas para Almacenamiento de Hidrógeno',
    estado: 'en_ejecucion',
    avance: 45,
  },
  {
    id: 2,
    codigo: 'PROINS-2024-002',
    titulo: 'Estudio de Nanomateriales para Aplicaciones Energéticas',
    estado: 'en_ejecucion',
    avance: 68,
  },
  {
    id: 3,
    codigo: 'PROINS-2024-003',
    titulo: 'Investigación en Sistemas de Energía Renovable',
    estado: 'en_ejecucion',
    avance: 32,
  },
]

export default function Proyectos() {
  const navigate = useNavigate()

  const getEstadoColor = (estado: string) => {
    switch (estado) {
      case 'en_ejecucion':
        return 'success'
      case 'finalizado':
        return 'default'
      case 'suspendido':
        return 'warning'
      default:
        return 'default'
    }
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Proyectos de Investigación
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => navigate('/proyectos/nuevo')}
        >
          Nuevo Proyecto
        </Button>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Código</TableCell>
              <TableCell>Título</TableCell>
              <TableCell>Estado</TableCell>
              <TableCell>Avance</TableCell>
              <TableCell>Acciones</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {proyectosEjemplo.map((proyecto) => (
              <TableRow
                key={proyecto.id}
                hover
                sx={{ cursor: 'pointer' }}
                onClick={() => navigate(`/proyectos/${proyecto.id}`)}
              >
                <TableCell>{proyecto.codigo}</TableCell>
                <TableCell>{proyecto.titulo}</TableCell>
                <TableCell>
                  <Chip
                    label="En Ejecución"
                    color={getEstadoColor(proyecto.estado)}
                    size="small"
                  />
                </TableCell>
                <TableCell>{proyecto.avance}%</TableCell>
                <TableCell>
                  <Button size="small">Ver Detalles</Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  )
}
