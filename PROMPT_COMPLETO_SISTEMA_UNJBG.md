# PROMPT COMPLETO: Sistema de Gestión de Proyectos de Investigación UNJBG

## OBJETIVO
Crear una aplicación web completa para la gestión y monitoreo de proyectos de investigación de la Universidad Nacional Jorge Basadre Grohmann (UNJBG) con integración a Google Drive para almacenamiento de documentos.

---

## REQUISITOS GENERALES

### 1. STACK TECNOLÓGICO RECOMENDADO

**Backend:**
- Python 3.11+ con FastAPI
- PostgreSQL 15 como base de datos
- SQLAlchemy como ORM
- JWT para autenticación
- Google Drive API v3 para almacenamiento
- openpyxl y pandas para procesamiento de Excel
- reportlab para generación de PDFs

**Frontend:**
- React 18 con TypeScript
- Vite como build tool
- Material-UI (MUI v5) para componentes
- React Router v6 para navegación
- Axios para peticiones HTTP
- React Context API para gestión de estado

**Infraestructura:**
- Docker y Docker Compose para desarrollo
- Variables de entorno para configuración
- CORS habilitado para desarrollo

---

## 2. ROLES Y PERMISOS

### Rol: MONITOR
- Ve TODOS los proyectos de todos los usuarios
- Acceso completo de lectura a todos los datos
- Puede generar reportes consolidados
- Dashboard con estadísticas generales

### Rol: USUARIO (Investigador)
- Ve SOLO sus propios proyectos
- Puede crear, editar y eliminar sus proyectos
- Sube documentos a su proyecto
- Registra gastos, compras, actividades
- Dashboard personalizado con sus proyectos

---

## 3. ESTRUCTURA DE LA BASE DE DATOS

### Tabla: users
```
- id (PK, Integer)
- email (String, Unique, Index)
- hashed_password (String)
- nombre_completo (String)
- role (Enum: 'monitor' | 'usuario')
- created_at (DateTime)
- updated_at (DateTime)
```

### Tabla: proyectos
```
- id (PK, Integer)
- user_id (FK -> users.id)
- codigo_proyecto (String, Unique) # Ej: "FIARN-2024-001"
- titulo (Text)
- investigador_principal (String)
- coinvestigadores (JSON) # Lista de nombres
- fecha_inicio (Date)
- fecha_fin (Date)
- monto_total (Decimal 10,2)
- monto_ejecutado (Decimal 10,2)
- estado (Enum: 'planificacion', 'en_ejecucion', 'finalizado', 'cancelado')
- objetivos (Text)
- descripcion (Text)
- area_conocimiento (String)
- linea_investigacion (String)
- tipo_financiamiento (String) # Canon, Recursos Ordinarios, etc.
- drive_folder_id (String) # ID de carpeta en Google Drive
- created_at (DateTime)
- updated_at (DateTime)
```

### Tabla: hitos
```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- nombre (String)
- descripcion (Text)
- fecha_inicio_planificada (Date)
- fecha_fin_planificada (Date)
- fecha_inicio_real (Date, Nullable)
- fecha_fin_real (Date, Nullable)
- porcentaje_avance (Integer) # 0-100
- estado (Enum: 'pendiente', 'en_proceso', 'completado', 'retrasado')
- entregables (JSON) # Lista de entregables esperados
- responsable (String)
- created_at (DateTime)
```

### Tabla: actividades
```
- id (PK, Integer)
- hito_id (FK -> hitos.id)
- proyecto_id (FK -> proyectos.id)
- nombre (String)
- descripcion (Text)
- fecha_inicio_planificada (Date)
- fecha_fin_planificada (Date)
- fecha_inicio_real (Date, Nullable)
- fecha_fin_real (Date, Nullable)
- porcentaje_avance (Integer) # 0-100
- estado (Enum: 'pendiente', 'en_proceso', 'completado', 'retrasado')
- responsable (String)
- created_at (DateTime)
```

### Tabla: gastos
```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- categoria (Enum: 'personal', 'equipamiento', 'materiales', 'servicios', 'viajes', 'otros')
- subcategoria (String)
- descripcion (Text)
- monto (Decimal 10,2)
- fecha_gasto (Date)
- proveedor (String, Nullable)
- numero_factura (String, Nullable)
- numero_orden_compra (String, Nullable)
- estado (Enum: 'planificado', 'comprometido', 'devengado', 'pagado')
- observaciones (Text, Nullable)
- created_at (DateTime)
```

### Tabla: solicitudes_compra
**CRÍTICO: Sistema de seguimiento de 11 etapas para compras y servicios**

```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- tipo (Enum: 'bien', 'servicio')
- descripcion (Text)
- monto (Decimal 10,2)
- proveedor_sugerido (String, Nullable)
- justificacion (Text)
- fecha_solicitud (Date)
- estado_actual (String) # Nombre de la etapa actual
- fecha_ultima_actualizacion (DateTime)
- observaciones (Text, Nullable)
- created_at (DateTime)
```

### Tabla: seguimiento_compra
**Seguimiento detallado de cada etapa**

```
- id (PK, Integer)
- solicitud_compra_id (FK -> solicitudes_compra.id)
- etapa (String) # Nombre de la oficina/etapa
- estado (Enum: 'pendiente', 'en_proceso', 'aprobado', 'rechazado', 'observado')
- fecha_ingreso (DateTime, Nullable)
- fecha_salida (DateTime, Nullable)
- dias_transcurridos (Integer, Nullable)
- responsable_oficina (String, Nullable)
- observaciones (Text, Nullable)
- documentos (JSON, Nullable) # URLs de documentos en Drive
- created_at (DateTime)
```

### FLUJO DE 11 ETAPAS PARA BIENES:
1. **Emisión de Oficio** - Emisión del documento de solicitud
2. **IGI** - Instituto de Gobierno e Informática (evaluación técnica)
3. **Vicerrectorado** - Aprobación del Vicerrectorado de Investigación
4. **DGA** - Dirección General de Administración
5. **Abastecimiento** - Oficina de Abastecimiento
6. **Presupuesto** - Oficina de Presupuesto (certificación presupuestal)
7. **Planificación** - Oficina de Planificación
8. **Estudio de Mercado** - Investigación de precios y proveedores
9. **Emisión de Orden** - Generación de Orden de Compra
10. **Recepción en Almacén** - Ingreso físico del bien
11. **Conformidad** - Conformidad final del bien/servicio

### FLUJO DE 10 ETAPAS PARA SERVICIOS:
(Igual que bienes, pero SIN "Recepción en Almacén")

### Tabla: inventarios
```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- tipo (Enum: 'material_fungible', 'equipo', 'reactivo', 'otro')
- codigo_patrimonial (String, Nullable) # Para equipos
- nombre (String)
- descripcion (Text)
- cantidad (Decimal 10,2)
- unidad_medida (String) # unidad, kg, litros, etc.
- valor_unitario (Decimal 10,2)
- valor_total (Decimal 10,2)
- ubicacion (String) # Laboratorio, ambiente
- estado (Enum: 'disponible', 'en_uso', 'mantenimiento', 'baja')
- fecha_adquisicion (Date)
- proveedor (String, Nullable)
- observaciones (Text, Nullable)
- created_at (DateTime)
```

### Tabla: informes
```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- tipo (Enum: 'trimestral', 'semestral', 'anual', 'final')
- periodo (String) # "Q1-2024", "Semestre I-2024"
- fecha_presentacion (Date)
- resumen_ejecutivo (Text)
- actividades_realizadas (Text)
- resultados_obtenidos (Text)
- dificultades (Text, Nullable)
- perspectivas (Text, Nullable)
- porcentaje_avance_general (Integer) # 0-100
- monto_ejecutado_periodo (Decimal 10,2)
- estado (Enum: 'borrador', 'enviado', 'aprobado', 'observado')
- observaciones_evaluador (Text, Nullable)
- drive_file_id (String, Nullable) # PDF del informe en Drive
- created_at (DateTime)
```

### Tabla: avances_trimestrales_tecnico
```
- id (PK, Integer)
- informe_id (FK -> informes.id)
- proyecto_id (FK -> proyectos.id)
- trimestre (Integer) # 1, 2, 3, 4
- anio (Integer)
- objetivo_especifico (Text)
- actividad (String)
- porcentaje_avance (Integer)
- observaciones (Text, Nullable)
- created_at (DateTime)
```

### Tabla: avances_trimestrales_financiero
```
- id (PK, Integer)
- informe_id (FK -> informes.id)
- proyecto_id (FK -> proyectos.id)
- trimestre (Integer)
- anio (Integer)
- partida (String) # Código de partida presupuestal
- descripcion (String)
- monto_programado (Decimal 10,2)
- monto_ejecutado (Decimal 10,2)
- porcentaje_ejecucion (Decimal 5,2)
- saldo (Decimal 10,2)
- created_at (DateTime)
```

### Tabla: documentos
```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- tipo (Enum: 'plan_trabajo', 'informe', 'acta', 'convenio', 'resolucion', 'oficio', 'factura', 'otro')
- nombre (String)
- descripcion (Text, Nullable)
- fecha_documento (Date)
- drive_file_id (String) # ID del archivo en Google Drive
- drive_file_url (String) # URL pública o de visualización
- mime_type (String) # application/pdf, image/jpeg, etc.
- tamaño_bytes (Integer)
- subido_por (FK -> users.id)
- created_at (DateTime)
```

### Tabla: riesgos
```
- id (PK, Integer)
- proyecto_id (FK -> proyectos.id)
- descripcion (Text)
- probabilidad (Enum: 'baja', 'media', 'alta')
- impacto (Enum: 'bajo', 'medio', 'alto')
- estrategia_mitigacion (Text)
- responsable (String)
- estado (Enum: 'identificado', 'mitigado', 'materializado', 'cerrado')
- created_at (DateTime)
```

---

## 4. FUNCIONALIDADES CLAVE

### A. AUTENTICACIÓN Y AUTORIZACIÓN
- Login con email y password (JWT)
- Middleware para verificar roles
- Endpoints protegidos según rol
- Refresh token para renovar sesión

### B. IMPORTACIÓN DE ARCHIVOS EXCEL

#### ARCHIVO 1: Plan Operativo (Hoja 5.1)
**Estructura Excel:**
```
Columnas:
A: Objetivo Específico
B: Actividad
C: Cronograma - Mes 1
D: Cronograma - Mes 2
... (hasta 36 meses)
```

**Lógica de importación:**
1. Detectar el archivo por nombre o contenido de la hoja "5.1"
2. Leer desde fila 3 (las primeras 2 son encabezados)
3. Por cada fila:
   - Crear un Hito basado en el Objetivo Específico
   - Crear una Actividad relacionada al Hito
   - Interpretar las "X" en las columnas de meses como fechas planificadas
   - Calcular fecha_inicio y fecha_fin según las columnas con "X"

#### ARCHIVO 2: Matriz de Hitos (Hoja 5.2)
**Estructura Excel:**
```
Columnas:
A: Hito
B: Actividad
C: Fecha Inicio
D: Fecha Fin
E: Responsable
F: Entregable
G: Indicador
```

**Lógica de importación:**
1. Leer desde fila 2
2. Crear Hitos únicos (agrupar por columna A)
3. Crear Actividades bajo cada Hito
4. Parsear fechas en formato DD/MM/YYYY
5. Guardar entregables en formato JSON

#### ARCHIVO 3: Presupuesto (Hoja 5.3)
**Estructura Excel:**
```
Columnas:
A: Partida
B: Descripción
C: Cantidad
D: Unidad
E: Precio Unitario
F: Total
```

**Lógica de importación:**
1. Leer desde fila 2
2. Mapear Partida a categoría de gasto
3. Crear registros en tabla gastos con estado='planificado'
4. Calcular monto_total del proyecto sumando todos los gastos

#### ARCHIVO 4: Informe Trimestral Técnico
**Estructura Excel:**
```
Columnas:
A: Trimestre
B: Objetivo Específico
C: Actividad
D: % Avance
E: Observaciones
```

**Lógica de importación:**
1. Crear un registro en tabla informes (tipo='trimestral')
2. Por cada fila crear registro en avances_trimestrales_tecnico
3. Vincular al proyecto e informe correspondiente

#### ARCHIVO 5: Informe Trimestral Financiero
**Estructura Excel:**
```
Columnas:
A: Partida
B: Descripción
C: Monto Programado
D: Monto Ejecutado
E: % Ejecución
F: Saldo
```

**Lógica de importación:**
1. Vincular al mismo informe trimestral
2. Crear registros en avances_trimestrales_financiero
3. Actualizar monto_ejecutado del proyecto

### C. INTEGRACIÓN CON GOOGLE DRIVE

#### Configuración necesaria:
1. Crear proyecto en Google Cloud Console
2. Habilitar Google Drive API
3. Crear credenciales de Service Account
4. Descargar archivo JSON de credenciales
5. Compartir carpeta raíz de Drive con el email del Service Account

#### Estructura de carpetas en Drive:
```
UNJBG - Proyectos de Investigación/
├── [CODIGO_PROYECTO_1]/
│   ├── Documentos/
│   ├── Informes/
│   ├── Facturas/
│   └── Comprobantes/
├── [CODIGO_PROYECTO_2]/
│   └── ...
```

#### Funcionalidades Drive:
1. **Al crear un proyecto:** Crear carpeta automáticamente en Drive
2. **Subir documento:**
   - Subir archivo a la carpeta del proyecto
   - Guardar drive_file_id y drive_file_url en tabla documentos
   - Generar URL de visualización pública o compartida
3. **Descargar documento:** Obtener archivo desde Drive por file_id
4. **Eliminar documento:** Mover a papelera en Drive
5. **Listar documentos:** Obtener lista de archivos de la carpeta del proyecto

#### Código Python para Drive (ejemplo):
```python
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ['https://www.googleapis.com/auth/drive']
SERVICE_ACCOUNT_FILE = 'credentials.json'

credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES)
drive_service = build('drive', 'v3', credentials=credentials)

def crear_carpeta_proyecto(codigo_proyecto: str, parent_folder_id: str):
    file_metadata = {
        'name': codigo_proyecto,
        'mimeType': 'application/vnd.google-apps.folder',
        'parents': [parent_folder_id]
    }
    folder = drive_service.files().create(body=file_metadata, fields='id').execute()
    return folder.get('id')

def subir_archivo(file_path: str, folder_id: str, nombre: str):
    file_metadata = {
        'name': nombre,
        'parents': [folder_id]
    }
    media = MediaFileUpload(file_path, resumable=True)
    file = drive_service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id, webViewLink'
    ).execute()
    return file.get('id'), file.get('webViewLink')
```

### D. SISTEMA DE SEGUIMIENTO DE COMPRAS (11 ETAPAS)

#### Endpoints necesarios:
```
POST /api/compras/solicitud - Crear nueva solicitud
GET /api/compras/{id} - Ver detalle y todas las etapas
PUT /api/compras/{id}/avanzar - Avanzar a siguiente etapa
PUT /api/compras/{id}/rechazar - Rechazar en etapa actual
GET /api/compras/proyecto/{proyecto_id} - Listar por proyecto
GET /api/compras/estadisticas - Tiempos promedio por etapa
```

#### Lógica de avance de etapas:
1. Al crear solicitud, crear registros en seguimiento_compra para TODAS las 11 etapas con estado='pendiente'
2. La primera etapa automáticamente pasa a estado='en_proceso' y fecha_ingreso=NOW()
3. Al "avanzar":
   - Marcar etapa actual como 'aprobado' y fecha_salida=NOW()
   - Calcular dias_transcurridos
   - Marcar siguiente etapa como 'en_proceso' y fecha_ingreso=NOW()
   - Actualizar estado_actual de la solicitud
4. Al "rechazar":
   - Marcar etapa actual como 'rechazado'
   - Registrar observaciones
   - Detener el flujo (o retroceder según reglas de negocio)

#### Dashboard de compras:
- Mostrar todas las solicitudes con barra de progreso (X/11 etapas)
- Indicador visual: verde (aprobado), amarillo (en proceso), rojo (rechazado), gris (pendiente)
- Filtros por estado, proyecto, fecha
- Alertas de solicitudes con más de 15 días en una misma etapa

### E. REPORTES Y DASHBOARD

#### Dashboard Monitor (ve todos los proyectos):
- Total de proyectos por estado
- Monto total presupuestado vs ejecutado
- Gráfico de proyectos por área de conocimiento
- Tabla de proyectos con mayor ejecución presupuestal
- Alertas de proyectos con retraso
- Compras pendientes por etapa (contador)

#### Dashboard Usuario (ve solo sus proyectos):
- Mis proyectos activos
- Avance general de mis proyectos
- Próximos hitos y actividades
- Gastos recientes
- Compras en proceso
- Informes pendientes de presentar

#### Reportes exportables (PDF):
1. Reporte de proyecto individual
2. Reporte consolidado de todos los proyectos
3. Reporte de ejecución presupuestal
4. Reporte de compras (tiempos por etapa)
5. Reporte de inventarios

---

## 5. ENDPOINTS DE LA API

### Autenticación
```
POST /api/auth/register - Registrar nuevo usuario
POST /api/auth/login - Iniciar sesión (devuelve JWT)
GET /api/auth/me - Obtener usuario actual
```

### Proyectos
```
GET /api/proyectos - Listar (filtrado por rol)
POST /api/proyectos - Crear nuevo proyecto
GET /api/proyectos/{id} - Ver detalle
PUT /api/proyectos/{id} - Actualizar
DELETE /api/proyectos/{id} - Eliminar
GET /api/proyectos/{id}/estadisticas - Estadísticas del proyecto
```

### Hitos
```
GET /api/hitos/proyecto/{proyecto_id} - Listar por proyecto
POST /api/hitos - Crear hito
PUT /api/hitos/{id} - Actualizar
DELETE /api/hitos/{id} - Eliminar
PUT /api/hitos/{id}/avance - Actualizar % de avance
```

### Actividades
```
GET /api/actividades/proyecto/{proyecto_id} - Listar por proyecto
GET /api/actividades/hito/{hito_id} - Listar por hito
POST /api/actividades - Crear
PUT /api/actividades/{id} - Actualizar
DELETE /api/actividades/{id} - Eliminar
```

### Gastos
```
GET /api/gastos/proyecto/{proyecto_id} - Listar por proyecto
POST /api/gastos - Registrar gasto
PUT /api/gastos/{id} - Actualizar
DELETE /api/gastos/{id} - Eliminar
GET /api/gastos/proyecto/{proyecto_id}/resumen - Resumen por categoría
```

### Compras (CRÍTICO - 11 etapas)
```
POST /api/compras - Crear solicitud de compra
GET /api/compras/{id} - Ver detalle con todas las etapas
GET /api/compras/proyecto/{proyecto_id} - Listar por proyecto
PUT /api/compras/{id}/avanzar - Avanzar a siguiente etapa
PUT /api/compras/{id}/rechazar - Rechazar solicitud
PUT /api/compras/{id}/etapa/{etapa_id} - Actualizar etapa específica
GET /api/compras/estadisticas - Tiempos promedio por etapa
```

### Inventarios
```
GET /api/inventarios/proyecto/{proyecto_id} - Listar por proyecto
POST /api/inventarios - Registrar item
PUT /api/inventarios/{id} - Actualizar
DELETE /api/inventarios/{id} - Eliminar
```

### Informes
```
GET /api/informes/proyecto/{proyecto_id} - Listar por proyecto
POST /api/informes - Crear informe
PUT /api/informes/{id} - Actualizar
GET /api/informes/{id}/pdf - Generar PDF
```

### Documentos (con Drive)
```
GET /api/documentos/proyecto/{proyecto_id} - Listar documentos
POST /api/documentos/upload - Subir archivo a Drive
GET /api/documentos/{id}/download - Descargar desde Drive
DELETE /api/documentos/{id} - Eliminar de Drive
```

### Importación Excel
```
POST /api/importacion/excel - Subir archivo Excel
POST /api/importacion/detectar - Detectar tipo de archivo
POST /api/importacion/procesar - Procesar e importar datos
```

---

## 6. INTERFACES DE USUARIO (FRONTEND)

### Páginas principales:

#### 1. Login (`/login`)
- Formulario email + password
- Botón "Iniciar Sesión"
- Mensaje de error si credenciales incorrectas

#### 2. Dashboard (`/`)
- Tarjetas con estadísticas principales
- Gráficos (usar recharts o chart.js)
- Tabla de proyectos recientes
- Botón "Nuevo Proyecto"

#### 3. Lista de Proyectos (`/proyectos`)
- Tabla con columnas: Código, Título, Investigador, Estado, Monto, Avance, Acciones
- Filtros por estado, fecha, área
- Búsqueda por texto
- Botón "Nuevo Proyecto"

#### 4. Detalle de Proyecto (`/proyectos/:id`)
**Pestañas:**
- **General:** Información básica del proyecto
- **Hitos y Actividades:** Vista de Gantt o lista con progreso
- **Presupuesto:** Tabla de gastos, gráfico de ejecución
- **Compras:** Lista de solicitudes con barra de progreso de 11 etapas
- **Inventarios:** Tabla de equipos y materiales
- **Documentos:** Lista de archivos en Drive con botones descarga/vista
- **Informes:** Lista de informes trimestrales/anuales
- **Riesgos:** Matriz de riesgos

#### 5. Nueva Solicitud de Compra (`/proyectos/:id/nueva-compra`)
- Formulario: Tipo, Descripción, Monto, Justificación
- Al crear, mostrar timeline de 11 etapas
- Poder adjuntar documentos desde Drive

#### 6. Seguimiento de Compra (`/compras/:id`)
- Timeline visual de las 11 etapas
- Cada etapa muestra:
  - Estado (pendiente/en proceso/aprobado/rechazado)
  - Fecha ingreso y salida
  - Días transcurridos
  - Responsable
  - Observaciones
  - Documentos adjuntos
- Botones: "Aprobar y Avanzar", "Rechazar", "Agregar Observación"

#### 7. Importar Excel (`/importacion`)
- Drag & drop o selector de archivo
- Detectar automáticamente tipo de archivo
- Preview de datos antes de importar
- Seleccionar proyecto destino
- Botón "Importar"
- Mostrar errores si los hay

#### 8. Reportes (`/reportes`)
- Selector de tipo de reporte
- Filtros (fechas, proyectos, etc.)
- Botón "Generar PDF"
- Vista previa del reporte

---

## 7. REGLAS DE NEGOCIO IMPORTANTES

1. **Un usuario rol 'usuario' solo puede ver y editar sus propios proyectos**
2. **Un usuario rol 'monitor' puede ver todos los proyectos pero NO editarlos (solo lectura)**
3. **El monto_ejecutado de un proyecto se calcula automáticamente sumando gastos con estado='pagado'**
4. **Una solicitud de compra NO puede avanzar si no tiene todos los campos requeridos en la etapa actual**
5. **Al crear un proyecto, automáticamente crear carpeta en Google Drive**
6. **Los informes trimestrales se generan automáticamente el último día de cada trimestre (notificación)**
7. **Si una actividad está retrasada (fecha_fin_planificada < HOY y estado != 'completado'), marcar como 'retrasado'**
8. **Al importar Excel, validar que las fechas estén dentro del rango del proyecto**
9. **No permitir eliminar un proyecto si tiene gastos con estado='pagado' (solo archivar)**
10. **Las compras de tipo 'servicio' tienen 10 etapas (sin "Recepción en Almacén")**

---

## 8. CONFIGURACIÓN DE VARIABLES DE ENTORNO

### Backend (.env)
```
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/unjbg_db

# JWT
SECRET_KEY=tu-secret-key-muy-seguro-cambiar-en-produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Google Drive
GOOGLE_DRIVE_CREDENTIALS_FILE=credentials.json
GOOGLE_DRIVE_ROOT_FOLDER_ID=id-de-carpeta-raiz-en-drive

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# App
DEBUG=True
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

---

## 9. ESTRUCTURA DE ARCHIVOS

```
monitoreo-proins/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── proyecto.py
│   │   │   ├── hito.py
│   │   │   ├── actividad.py
│   │   │   ├── gasto.py
│   │   │   ├── compra.py
│   │   │   ├── inventario.py
│   │   │   ├── informe.py
│   │   │   ├── documento.py
│   │   │   └── riesgo.py
│   │   ├── schemas/
│   │   │   └── (Pydantic schemas para cada modelo)
│   │   ├── api/
│   │   │   └── endpoints/
│   │   │       ├── auth.py
│   │   │       ├── proyectos.py
│   │   │       ├── hitos.py
│   │   │       ├── actividades.py
│   │   │       ├── gastos.py
│   │   │       ├── compras.py
│   │   │       ├── inventarios.py
│   │   │       ├── informes.py
│   │   │       ├── documentos.py
│   │   │       └── importacion.py
│   │   ├── services/
│   │   │   ├── excel_importer.py
│   │   │   ├── drive_service.py
│   │   │   └── pdf_generator.py
│   │   └── db/
│   │       ├── base.py
│   │       └── session.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Proyectos.tsx
│   │   │   ├── ProyectoDetalle.tsx
│   │   │   ├── NuevaCompra.tsx
│   │   │   ├── SeguimientoCompra.tsx
│   │   │   ├── Importacion.tsx
│   │   │   └── Reportes.tsx
│   │   ├── components/
│   │   │   ├── Layout.tsx
│   │   │   ├── Navbar.tsx
│   │   │   ├── TimelineCompra.tsx
│   │   │   ├── GraficoAvance.tsx
│   │   │   └── TablaGastos.tsx
│   │   ├── context/
│   │   │   └── AuthContext.tsx
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   ├── authService.ts
│   │   │   ├── proyectoService.ts
│   │   │   ├── compraService.ts
│   │   │   └── driveService.ts
│   │   └── types/
│   │       └── index.ts
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── Dockerfile
│   └── .env
├── docker-compose.yml
├── README.md
└── .gitignore
```

---

## 10. INSTRUCCIONES DE IMPLEMENTACIÓN

### Paso 1: Configurar Base de Datos
1. Crear todas las tablas según el esquema definido
2. Crear índices en campos FK y campos de búsqueda frecuente
3. Crear usuarios iniciales:
   - admin@unjbg.edu.pe / admin123 (rol: monitor)
   - investigador@unjbg.edu.pe / investigador123 (rol: usuario)

### Paso 2: Implementar Backend
1. Crear modelos SQLAlchemy para todas las tablas
2. Implementar schemas Pydantic para validación
3. Crear endpoints para cada recurso
4. Implementar servicio de Google Drive
5. Implementar servicio de importación Excel
6. Implementar generación de PDFs
7. Agregar middleware de autenticación JWT
8. Implementar lógica de roles y permisos

### Paso 3: Implementar Frontend
1. Configurar React + TypeScript + Vite
2. Instalar Material-UI
3. Crear AuthContext y sistema de login
4. Implementar todas las páginas
5. Crear componentes reutilizables
6. Integrar con API del backend
7. Agregar manejo de errores y loading states

### Paso 4: Integración Google Drive
1. Crear proyecto en Google Cloud Console
2. Generar credenciales Service Account
3. Compartir carpeta raíz con Service Account
4. Implementar funciones de subida/descarga
5. Probar creación de carpetas y subida de archivos

### Paso 5: Testing
1. Probar importación de archivos Excel con datos reales
2. Probar flujo completo de 11 etapas de compras
3. Probar roles y permisos (monitor vs usuario)
4. Probar subida y descarga de archivos a Drive
5. Probar generación de reportes PDF

### Paso 6: Documentación
1. Crear README con instrucciones de instalación
2. Documentar endpoints de API (Swagger/OpenAPI)
3. Crear guía de usuario

---

## 11. DATOS DE PRUEBA

### Proyecto de ejemplo:
```
Código: FIARN-2024-001
Título: Estudio del Impacto Ambiental de la Minería en Tacna
Investigador Principal: Dr. Juan Pérez Gómez
Coinvestigadores: Dra. María López, Ing. Carlos Ruiz
Fecha Inicio: 01/01/2024
Fecha Fin: 31/12/2026
Monto Total: S/. 500,000.00
Tipo Financiamiento: Canon
```

### Hitos de ejemplo:
1. Revisión bibliográfica (Meses 1-6)
2. Diseño de metodología (Meses 4-8)
3. Trabajo de campo (Meses 9-20)
4. Análisis de resultados (Meses 21-30)
5. Redacción de informe final (Meses 31-36)

### Solicitud de compra de ejemplo:
```
Tipo: Bien
Descripción: Espectrómetro de Absorción Atómica marca PerkinElmer modelo AA400
Monto: S/. 80,000.00
Justificación: Necesario para análisis de metales pesados en muestras de suelo
```

---

## 12. COMPONENTES VISUALES CLAVE

### Timeline de 11 etapas (usar Material-UI Stepper):
```jsx
<Stepper activeStep={etapaActual} orientation="vertical">
  {etapas.map((etapa, index) => (
    <Step key={etapa.nombre}>
      <StepLabel
        error={etapa.estado === 'rechazado'}
        icon={getIconoEstado(etapa.estado)}
      >
        {etapa.nombre}
        <Typography variant="caption">
          {etapa.diasTranscurridos} días
        </Typography>
      </StepLabel>
      <StepContent>
        <Typography>{etapa.observaciones}</Typography>
        {puedeAvanzar && (
          <Button onClick={() => avanzarEtapa(etapa.id)}>
            Aprobar y Avanzar
          </Button>
        )}
      </StepContent>
    </Step>
  ))}
</Stepper>
```

### Gráfico de ejecución presupuestal (usar recharts):
```jsx
<PieChart width={400} height={400}>
  <Pie
    data={[
      { name: 'Ejecutado', value: montoEjecutado },
      { name: 'Disponible', value: montoTotal - montoEjecutado }
    ]}
    dataKey="value"
    nameKey="name"
    fill="#8884d8"
  />
</PieChart>
```

---

## 13. CONSIDERACIONES DE SEGURIDAD

1. **Passwords:** Hash con bcrypt antes de guardar
2. **JWT:** Usar SECRET_KEY fuerte y cambiar en producción
3. **CORS:** Configurar origins permitidos
4. **SQL Injection:** Usar SQLAlchemy ORM (parametrizado)
5. **XSS:** Sanitizar inputs en frontend
6. **Google Drive:** Usar Service Account, NO OAuth de usuario
7. **Archivos subidos:** Validar tipo y tamaño de archivos
8. **Rate Limiting:** Implementar en endpoints públicos
9. **HTTPS:** Usar en producción
10. **Logs:** No loggear passwords ni tokens

---

## 14. OPTIMIZACIONES

1. **Paginación:** En listas de proyectos, gastos, compras
2. **Caché:** Redis para sesiones de usuario
3. **Lazy Loading:** En tablas grandes del frontend
4. **Índices DB:** En campos de búsqueda y FK
5. **Compresión:** Gzip para respuestas HTTP
6. **CDN:** Para assets estáticos
7. **Debouncing:** En campos de búsqueda
8. **Virtualization:** Para listas muy largas (react-window)

---

## 15. DESPLIEGUE

### Desarrollo (Docker Compose):
```bash
docker-compose up -d
```

### Producción:
- **Backend:** Railway, Render, AWS EC2
- **Frontend:** Vercel, Netlify, AWS S3 + CloudFront
- **Base de datos:** AWS RDS PostgreSQL, Supabase
- **Google Drive:** Service Account configurado

---

## RESUMEN DE PRIORIDADES

### ALTA PRIORIDAD (Implementar primero):
1. ✅ Autenticación JWT con roles
2. ✅ CRUD de Proyectos con filtrado por rol
3. ✅ Sistema de 11 etapas para compras
4. ✅ Integración con Google Drive
5. ✅ Importación de archivos Excel

### MEDIA PRIORIDAD:
1. Dashboard con estadísticas
2. Gestión de Hitos y Actividades
3. Registro de Gastos
4. Generación de informes trimestrales

### BAJA PRIORIDAD:
1. Gestión de Riesgos
2. Reportes PDF avanzados
3. Notificaciones por email
4. Gráficos avanzados

---

## NOTAS FINALES

- Este sistema es específico para UNJBG pero puede adaptarse a otras universidades
- Las 11 etapas de compras son un requisito administrativo real de UNJBG
- Google Drive se usa porque es gratuito y compatible con cuentas institucionales
- La importación de Excel facilita la migración de datos existentes
- El sistema debe ser responsive (mobile-friendly)
- Considerar implementar PWA para acceso offline

---

**IMPORTANTE:** Este prompt contiene TODA la información necesaria para recrear el sistema completo. Incluye modelos de datos, lógica de negocio, flujos de trabajo, integraciones, UI/UX y consideraciones técnicas. Cualquier IA con capacidad de programación debería poder generar el código completo a partir de esta especificación.
