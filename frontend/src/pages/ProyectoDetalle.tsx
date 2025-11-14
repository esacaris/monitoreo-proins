import { useParams } from 'react-router-dom'
import {
  Box,
  Button,
  Card,
  CardContent,
  Grid,
  Typography,
  Tab,
  Tabs,
  Paper,
} from '@mui/material'
import { useState } from 'react'
import {
  Upload as UploadIcon,
  Download as DownloadIcon,
} from '@mui/icons-material'

interface TabPanelProps {
  children?: React.ReactNode
  index: number
  value: number
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`tabpanel-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  )
}

export default function ProyectoDetalle() {
  const { id } = useParams()
  const [tabValue, setTabValue] = useState(0)

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue)
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <div>
          <Typography variant="h4" gutterBottom>
            Desarrollo de Materiales Perovskitas
          </Typography>
          <Typography color="text.secondary">
            Código: PROINS-2024-001
          </Typography>
        </div>
        <Box>
          <Button
            variant="outlined"
            startIcon={<UploadIcon />}
            sx={{ mr: 1 }}
          >
            Importar Excel
          </Button>
          <Button
            variant="contained"
            startIcon={<DownloadIcon />}
          >
            Generar Informe
          </Button>
        </Box>
      </Box>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Avance Físico
              </Typography>
              <Typography variant="h4">45%</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Avance Financiero
              </Typography>
              <Typography variant="h4">52%</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Hito Actual
              </Typography>
              <Typography variant="h4">2 de 4</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Duración
              </Typography>
              <Typography variant="h4">24 meses</Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Paper>
        <Tabs value={tabValue} onChange={handleTabChange}>
          <Tab label="Información General" />
          <Tab label="Hitos" />
          <Tab label="Actividades" />
          <Tab label="Presupuesto" />
          <Tab label="Compras" />
          <Tab label="Inventarios" />
          <Tab label="Informes" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Typography variant="h6" gutterBottom>
            Información General del Proyecto
          </Typography>
          <Typography paragraph>
            Investigador Principal: Dr. Juan Pérez
          </Typography>
          <Typography paragraph>
            Facultad: Ingeniería
          </Typography>
          <Typography paragraph>
            Línea de Investigación: Materiales Avanzados
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Typography variant="h6" gutterBottom>
            Hitos del Proyecto
          </Typography>
          <Typography>
            Lista de hitos e indicadores...
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          <Typography variant="h6" gutterBottom>
            Cronograma de Actividades
          </Typography>
          <Typography>
            Programación mensual de actividades...
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>
            Seguimiento Presupuestario
          </Typography>
          <Typography>
            Programación vs Ejecución financiera...
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={4}>
          <Typography variant="h6" gutterBottom>
            Seguimiento de Compras y Servicios
          </Typography>
          <Typography>
            Estado de solicitudes de compra...
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={5}>
          <Typography variant="h6" gutterBottom>
            Inventarios
          </Typography>
          <Typography>
            Materiales e insumos de laboratorio...
          </Typography>
        </TabPanel>

        <TabPanel value={tabValue} index={6}>
          <Typography variant="h6" gutterBottom>
            Informes
          </Typography>
          <Typography>
            Informes trimestrales y por hito...
          </Typography>
        </TabPanel>
      </Paper>
    </Box>
  )
}
