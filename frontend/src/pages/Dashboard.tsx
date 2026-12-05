import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  Alert,
  Box,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Grid,
  LinearProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import {
  Folder as FolderIcon,
  ShoppingCart as ShoppingCartIcon,
  AccountBalance as AccountBalanceIcon,
  AttachMoney as AttachMoneyIcon,
} from '@mui/icons-material'
import { proyectosApi } from '../services/proyectoService'
import { errorMessage } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { ESTADO_PROYECTO, ejecucion, soles } from '../utils/format'

export default function Dashboard() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const { data, isLoading, error } = useQuery({ queryKey: ['estadisticas'], queryFn: proyectosApi.estadisticas })

  if (isLoading) return <CircularProgress />
  if (error || !data) return <Alert severity="error">{errorMessage(error, 'No se pudo cargar el dashboard')}</Alert>

  const tarjetas = [
    { titulo: 'Proyectos en ejecución', valor: `${data.proyectos_en_ejecucion} de ${data.total_proyectos}`, icono: <FolderIcon />, color: '#1976d2' },
    { titulo: 'Compras en trámite', valor: String(data.compras_en_tramite), icono: <ShoppingCartIcon />, color: '#ed6c02' },
    { titulo: 'Presupuesto programado', valor: soles(data.presupuesto_programado), icono: <AccountBalanceIcon />, color: '#2e7d32' },
    { titulo: 'Ejecución presupuestal', valor: ejecucion(data.porcentaje_ejecucion, data.presupuesto_programado), icono: <AttachMoneyIcon />, color: '#9c27b0' },
  ]

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        {user?.role === 'monitor' ? 'Todos los proyectos de investigación' : 'Sus proyectos de investigación'}
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        {tarjetas.map((t) => (
          <Grid item xs={12} sm={6} md={3} key={t.titulo}>
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="center" gap={1}>
                  <Box minWidth={0}>
                    <Typography color="text.secondary" gutterBottom>
                      {t.titulo}
                    </Typography>
                    <Typography variant="h5" component="div" noWrap>
                      {t.valor}
                    </Typography>
                  </Box>
                  <Box sx={{ color: t.color, '& svg': { fontSize: 40 } }}>{t.icono}</Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Paper sx={{ p: 2 }}>
        <Typography variant="h6" gutterBottom>
          Avance por proyecto
        </Typography>
        {data.proyectos.length === 0 ? (
          <Typography color="text.secondary">Aún no hay proyectos registrados.</Typography>
        ) : (
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Código</TableCell>
                  <TableCell>Título</TableCell>
                  <TableCell>Estado</TableCell>
                  <TableCell sx={{ minWidth: 140 }}>Avance físico</TableCell>
                  <TableCell sx={{ minWidth: 140 }}>Ejecución presupuestal</TableCell>
                  <TableCell align="right">Compras en trámite</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {data.proyectos.map((p) => (
                  <TableRow key={p.proyecto_id} hover sx={{ cursor: 'pointer' }} onClick={() => navigate(`/proyectos/${p.proyecto_id}`)}>
                    <TableCell>{p.codigo}</TableCell>
                    <TableCell>{p.titulo}</TableCell>
                    <TableCell>
                      <Chip size="small" label={ESTADO_PROYECTO[p.estado]?.label ?? p.estado} color={ESTADO_PROYECTO[p.estado]?.color} />
                    </TableCell>
                    <TableCell>
                      <Barra valor={p.avance_fisico} />
                    </TableCell>
                    <TableCell>
                      {p.presupuesto_programado > 0 ? (
                        <Barra valor={p.porcentaje_ejecucion} detalle={`${soles(p.monto_ejecutado)} de ${soles(p.presupuesto_programado)}`} />
                      ) : (
                        <Typography variant="body2" color="text.secondary">Sin programación</Typography>
                      )}
                    </TableCell>
                    <TableCell align="right">{p.compras_en_tramite}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </Paper>
    </Box>
  )
}

function Barra({ valor, detalle }: { valor: number; detalle?: string }) {
  return (
    <Box title={detalle}>
      <Typography variant="body2">{valor}%</Typography>
      <LinearProgress variant="determinate" value={Math.min(valor, 100)} />
    </Box>
  )
}
