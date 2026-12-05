# Guía de Instalación - Sistema de Gestión de Proyectos UNJBG

## Con Docker (recomendado)

Requisitos: Docker 20.10+ con Docker Compose v2.

### 1. Configurar

```bash
git clone https://github.com/esacaris/monitoreo-proins.git
cd monitoreo-proins
cp .env.example .env
```

Edite `.env`:

| Variable | Descripción |
|---|---|
| `POSTGRES_PASSWORD` | Contraseña de la base de datos. Obligatoria. |
| `SECRET_KEY` | Clave para firmar las sesiones. Obligatoria. Genérela con `python3 -c "import secrets; print(secrets.token_urlsafe(48))"`. |
| `ADMIN_PASSWORD` | Contraseña inicial del usuario `admin`. Si la deja vacía se genera una y se muestra en los logs del backend. |

### 2. Iniciar

```bash
docker compose up -d
docker compose logs backend | grep -i administrador   # confirma la creación del admin
```

- Aplicación: http://localhost:3000
- API: http://localhost:8000/api/v1/docs

La base de datos no se publica fuera de la red de Docker.

### 3. Primeros pasos

1. Ingrese como `admin` (rol Monitor).
2. En **Usuarios**, cree las cuentas de los investigadores.
3. En **Proyectos**, cree cada proyecto y asigne su investigador principal (o deje que cada investigador cree el suyo).
4. En el proyecto, pestaña **Importar Excel**, cargue el Plan Operativo, la Matriz de Hitos y los informes trimestrales.

## Sin Docker (desarrollo)

Requisitos: Python 3.11, Node.js 18+, PostgreSQL 15.

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                # ajuste DATABASE_URL y ADMIN_PASSWORD
python init_db.py                   # crea tablas y el admin; agregue --demo para un investigador de prueba
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env                # VITE_API_URL=http://localhost:8000/api/v1
npm run dev                         # http://localhost:3000
```

### Pruebas

```bash
cd backend && pytest                # API completa sobre SQLite
cd frontend && npm run build        # verificación de tipos y compilación
```

## Producción

1. Defina `ENVIRONMENT=production`: el backend no arranca sin `SECRET_KEY`.
2. Ajuste `CORS_ORIGINS` al dominio real (separe varios con comas).
3. Sirva el frontend compilado (`npm run build`, carpeta `dist/`) con nginx u otro servidor, con HTTPS.
4. Ejecute el backend sin `--reload` (el `Dockerfile` ya lo hace) y monte un volumen persistente en `UPLOAD_DIR` para los documentos.
5. Programe respaldos de la base de datos y de `UPLOAD_DIR`.

## Respaldo de la base de datos

```bash
docker compose exec db pg_dump -U postgres monitoreo_proins > backup_$(date +%Y%m%d).sql
docker compose exec -T db psql -U postgres monitoreo_proins < backup_YYYYMMDD.sql
```

Los documentos subidos están en `backend/uploads/`; respáldelos junto con la base.

## Solución de problemas

- **`POSTGRES_PASSWORD`/`SECRET_KEY` no definida**: falta el archivo `.env` en la raíz o la variable está vacía.
- **No sé la contraseña del admin**: si dejó `ADMIN_PASSWORD` vacío, búsquela con `docker compose logs backend`. Se muestra solo la primera vez.
- **Puerto ocupado**: cambie el puerto publicado (`3000` u `8000`) en `docker-compose.yml`.
- **Cambié los modelos y no aparecen columnas nuevas**: no hay migraciones automáticas; agréguelas a mano o recree la base en desarrollo (`docker compose down -v`).

## Licencia

Uso exclusivo de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).
