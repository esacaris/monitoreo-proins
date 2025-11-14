import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
  Paper,
} from '@mui/material'
import {
  Folder as FolderIcon,
  CheckCircle as CheckCircleIcon,
  Warning as WarningIcon,
  AttachMoney as AttachMoneyIcon,
} from '@mui/icons-material'

const statsCards = [
  {
    title: 'Proyectos Activos',
    value: '12',
    icon: <FolderIcon sx={{ fontSize: 40 }} />,
    color: '#1976d2',
  },
  {
    title: 'Hitos Completados',
    value: '28',
    icon: <CheckCircleIcon sx={{ fontSize: 40 }} />,
    color: '#2e7d32',
  },
  {
    title: 'Compras Pendientes',
    value: '5',
    icon: <WarningIcon sx={{ fontSize: 40 }} />,
    color: '#ed6c02',
  },
  {
    title: 'Presupuesto Ejecutado',
    value: '68%',
    icon: <AttachMoneyIcon sx={{ fontSize: 40 }} />,
    color: '#9c27b0',
  },
]

export default function Dashboard() {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        {statsCards.map((card, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="center">
                  <Box>
                    <Typography color="text.secondary" gutterBottom>
                      {card.title}
                    </Typography>
                    <Typography variant="h4" component="div">
                      {card.value}
                    </Typography>
                  </Box>
                  <Box sx={{ color: card.color }}>
                    {card.icon}
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Proyectos Recientes
            </Typography>
            <Typography color="text.secondary">
              Lista de proyectos en ejecución...
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Actividades Pendientes
            </Typography>
            <Typography color="text.secondary">
              Tareas por completar...
            </Typography>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  )
}
