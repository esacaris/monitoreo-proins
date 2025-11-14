# Sistema de Gestión de Proyectos de Investigación - UNJBG

Sistema web completo para la gestión de proyectos de investigación de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).

## 🎯 Características

- **Gestión de Proyectos**: Administración completa de proyectos de investigación
- **Importación Automática**: Carga de datos desde Excel y Word oficiales de UNJBG
- **Copiar/Pegar desde Excel**: Importación rápida de datos directamente desde hojas de cálculo
- **Seguimiento de Compras**: Flujo completo de seguimiento de bienes y servicios
- **Gestión Documental**: Almacenamiento de oficios, cartas e informes técnicos
- **Informes**: Generación automática de informes trimestrales y por hito
- **Inventarios**: Control de materiales e insumos de laboratorio
- **Seguimiento Presupuestario**: Control de ejecución financiera por partidas
- **Roles Diferenciados**: Acceso Monitor (todos los proyectos) y Usuario (solo sus proyectos)

## 🏗️ Arquitectura

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **ORM**: SQLAlchemy
- **Base de Datos**: PostgreSQL 15
- **Autenticación**: JWT
- **Validación**: Pydantic

### Frontend
- **Framework**: React 18 + TypeScript
- **UI**: Material-UI (MUI)
- **Estado**: React Query + Context API
- **Tablas**: AG-Grid / Handsontable
- **Gráficos**: Recharts
- **HTTP**: Axios

### DevOps
- **Containerización**: Docker + Docker Compose
- **Almacenamiento**: Volúmenes Docker

## 📦 Estructura del Proyecto

```
monitoreo-proins/
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── api/            # Endpoints
│   │   ├── core/           # Configuración
│   │   ├── db/             # Base de datos
│   │   ├── models/         # Modelos SQLAlchemy
│   │   ├── schemas/        # Schemas Pydantic
│   │   ├── services/       # Lógica de negocio
│   │   ├── utils/          # Utilidades
│   │   └── main.py         # App principal
│   ├── uploads/            # Archivos subidos
│   ├── media/              # Documentos generados
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # App React
│   ├── public/
│   ├── src/
│   │   ├── components/     # Componentes React
│   │   ├── pages/          # Páginas
│   │   ├── services/       # API calls
│   │   ├── hooks/          # Custom hooks
│   │   ├── utils/          # Utilidades
│   │   ├── types/          # TypeScript types
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🚀 Instalación y Ejecución

### Requisitos Previos
- Docker 20.10+
- Docker Compose 2.0+

### Ejecución con Docker (Recomendado)

1. Clonar el repositorio:
```bash
git clone https://github.com/esacaris/monitoreo-proins.git
cd monitoreo-proins
```

2. Levantar los servicios:
```bash
docker-compose up -d
```

3. La aplicación estará disponible en:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentación API: http://localhost:8000/docs

### Ejecución Local (Desarrollo)

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm start
```

## 📊 Módulos del Sistema

### 1. Gestión de Proyectos
- Registro de datos generales del proyecto
- Administración del equipo investigador
- Cronograma de actividades (24 meses)
- Plan operativo completo

### 2. Hitos e Indicadores
- Programación de hitos (1-4)
- Indicadores por hito
- Medios de verificación
- % de avance físico y financiero

### 3. Seguimiento de Compras/Servicios
Flujo completo por oficinas:
1. Emisión de oficio
2. Instituto General de Investigación (IGI)
3. Vicerrectorado de Investigación
4. Dirección General de Administración (DGA)
5. Unidad de Abastecimiento
6. Presupuesto
7. Planificación
8. Estudio de Mercado
9. Emisión de Orden
10. **BIENES**: Recepción en Almacén → Conformidad
11. **SERVICIOS**: Informe de Culminación → Conformidad

### 4. Informes
- **Trimestrales**: Avance técnico y financiero trimestral
- **Por Hito**: Informe técnico y financiero por hito
- Generación automática en formatos UNJBG

### 5. Inventarios
- Materiales de laboratorio
- Insumos de laboratorio
- Control de fechas de ingreso
- Evaluación (Conforme/No Conforme)

### 6. Seguimiento Presupuestario
- Programación vs Ejecución
- Por clasificador presupuestal
- Por partida presupuestal
- Fases SIAF (Compromiso, Devengado, etc.)

## 👥 Roles de Usuario

### Monitor de Proyecto
- Acceso a **todos** los proyectos registrados
- Visualización completa de información
- Generación de reportes consolidados
- Dashboard global

### Usuario (Investigador)
- Acceso **solo a sus proyectos**
- Carga y edición de información
- Generación de informes de sus proyectos
- Dashboard personalizado

## 📤 Importación de Datos

### Archivos Excel Admitidos
1. **Plan Operativo** (`PLAN OPERATIVO - ….xlsx`)
   - Hoja 5.1: Datos generales
   - Hoja 5.2: Programación técnica por actividades
   - Hoja 5.3: Programación técnica por hitos
   - Hoja 5.4: Programación financiera

2. **Matriz de Hitos** (`MATRIZ DE HITOS ….xlsx`)
   - Hoja 3.1: Programación de hitos e indicadores
   - Hoja 1: Resumen de adquisiciones

3. **Informes Trimestrales** (`TRIMESTRAL ….xlsx`)
   - TRIM (1), TRIM (2): Avance técnico trimestral
   - FINANCIERO TRI: Gastos monetarios

### Funcionalidad Copiar/Pegar
- Copiar directamente desde Excel
- Pegar en grids editables
- Validación automática de columnas
- Vista previa antes de guardar

## 🔐 Seguridad

- Autenticación JWT
- Encriptación de contraseñas (bcrypt)
- Validación de roles
- CORS configurado
- SQL Injection protection (SQLAlchemy)
- XSS protection

## 📝 Licencia

Este proyecto es de uso exclusivo de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).

## 👨‍💻 Desarrollo

Para contribuir al proyecto:
1. Fork del repositorio
2. Crear rama feature (`git checkout -b feature/AmazingFeature`)
3. Commit de cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

## 📞 Soporte

Para soporte y consultas, contactar al equipo de desarrollo de UNJBG.