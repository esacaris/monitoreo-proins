# Guía de Instalación - Sistema de Gestión de Proyectos UNJBG

## Requisitos del Sistema

### Software Necesario
- **Docker**: v20.10 o superior
- **Docker Compose**: v2.0 o superior
- **Git**: Para clonar el repositorio

### Recursos Mínimos Recomendados
- CPU: 2 cores
- RAM: 4GB
- Disco: 10GB de espacio libre

## Instalación Rápida con Docker

### 1. Clonar el Repositorio

```bash
git clone https://github.com/esacaris/monitoreo-proins.git
cd monitoreo-proins
```

### 2. Configurar Variables de Entorno

Copiar el archivo de ejemplo y configurar las variables:

```bash
cp backend/.env.example backend/.env
```

Editar `backend/.env` con tus configuraciones:

```env
DATABASE_URL=postgresql://postgres:postgres123@db:5432/monitoreo_proins
SECRET_KEY=tu-secret-key-super-segura-cambiar-en-produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 3. Levantar los Servicios

```bash
docker-compose up -d
```

Este comando levantará:
- **Base de datos PostgreSQL** en puerto `5432`
- **Backend FastAPI** en puerto `8000`
- **Frontend React** en puerto `3000`

### 4. Verificar que los Servicios Estén Corriendo

```bash
docker-compose ps
```

Deberías ver 3 contenedores corriendo:
- `monitoreo-proins-db`
- `monitoreo-proins-backend`
- `monitoreo-proins-frontend`

### 5. Acceder a la Aplicación

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Documentación API**: http://localhost:8000/docs
- **Base de datos**: localhost:5432

## Instalación Manual (Desarrollo)

Si prefieres ejecutar los servicios sin Docker:

### Backend

```bash
cd backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Linux/Mac:
source venv/bin/activate
# En Windows:
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar base de datos PostgreSQL manualmente
# Crear base de datos: monitoreo_proins

# Ejecutar migraciones (opcional)
# alembic upgrade head

# Ejecutar servidor
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
npm run dev
```

La aplicación estará disponible en:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## Configuración Inicial

### 1. Crear Usuario Administrador

Acceder al contenedor del backend:

```bash
docker-compose exec backend python
```

Ejecutar en el intérprete de Python:

```python
from app.db.session import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

admin = User(
    email="admin@unjbg.edu.pe",
    username="admin",
    hashed_password=get_password_hash("admin123"),
    full_name="Administrador del Sistema",
    role=UserRole.MONITOR,
    is_active=True,
    is_superuser=True
)

db.add(admin)
db.commit()
print("Usuario administrador creado exitosamente")
exit()
```

### 2. Configurar Oficinas de Aprobación

Las oficinas del flujo de compras se pueden configurar a través del endpoint:
`POST /api/v1/oficinas`

O ejecutando el script de inicialización (próximamente).

## Importación de Datos

### Formatos de Excel Soportados

El sistema puede importar automáticamente los siguientes formatos:

1. **Plan Operativo** (`PLAN OPERATIVO - ….xlsx`)
   - Hojas: 5.1, 5.2, 5.3, 5.4

2. **Matriz de Hitos** (`MATRIZ DE HITOS ….xlsx`)
   - Hojas: 3.1, Hoja1

3. **Informes Trimestrales** (`TRIMESTRAL ….xlsx`)
   - Hojas: TRIM (1), TRIM (2), FINANCIERO TRI

### Proceso de Importación

1. Acceder al proyecto en la interfaz web
2. Click en "Importar Excel"
3. Seleccionar el archivo Excel
4. El sistema detectará automáticamente el tipo y procesará las hojas
5. Vista previa de datos importados
6. Confirmar importación

## Solución de Problemas

### Error: Puerto ya en uso

Si recibes un error de que el puerto ya está en uso:

```bash
# Detener contenedores
docker-compose down

# Verificar puertos en uso
# Linux/Mac:
lsof -i :3000
lsof -i :8000
lsof -i :5432

# Windows:
netstat -ano | findstr :3000
netstat -ano | findstr :8000
netstat -ano | findstr :5432

# Cambiar puertos en docker-compose.yml si es necesario
```

### Error: Base de datos no se conecta

```bash
# Ver logs
docker-compose logs db

# Reiniciar contenedor de base de datos
docker-compose restart db

# Verificar credenciales en backend/.env
```

### Error: Módulos no encontrados en Frontend

```bash
# Reconstruir contenedor de frontend
docker-compose down
docker-compose build frontend
docker-compose up -d
```

## Actualización del Sistema

Para actualizar a la última versión:

```bash
# Detener servicios
docker-compose down

# Obtener últimos cambios
git pull origin main

# Reconstruir contenedores
docker-compose build

# Iniciar servicios
docker-compose up -d

# Ejecutar migraciones si hay cambios en la base de datos
docker-compose exec backend alembic upgrade head
```

## Backup de Base de Datos

### Crear Backup

```bash
docker-compose exec db pg_dump -U postgres monitoreo_proins > backup_$(date +%Y%m%d).sql
```

### Restaurar Backup

```bash
docker-compose exec -T db psql -U postgres monitoreo_proins < backup_YYYYMMDD.sql
```

## Modo Producción

Para despliegue en producción:

1. Cambiar variables de entorno en `backend/.env`:
   - `ENVIRONMENT=production`
   - `SECRET_KEY=clave-segura-aleatoria-de-producción`
   - Usar contraseñas seguras para la base de datos

2. Configurar HTTPS con nginx o similar

3. Usar docker-compose para producción:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

4. Configurar backups automáticos de base de datos

## Soporte

Para soporte técnico:
- Revisar la documentación en `/docs`
- Consultar la API documentation en http://localhost:8000/docs
- Reportar issues en el repositorio de GitHub

## Licencia

Este proyecto es de uso exclusivo de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).
