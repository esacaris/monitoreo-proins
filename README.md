# Sistema de Gestión de Proyectos de Investigación - UNJBG

Aplicación web para registrar y monitorear los proyectos de investigación de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).

## Funcionalidades

- **Proyectos y equipos**: datos generales, estado y miembros con su rol (investigador principal, coinvestigador, tesistas, asistentes).
- **Roles**: el **Monitor** ve y administra todos los proyectos y crea las cuentas de usuario; el **Investigador** ve solo los proyectos de cuyo equipo forma parte. Quien crea un proyecto queda como investigador principal.
- **Importación de Excel** en los formatos de la UNJBG:
  - Plan Operativo (hojas «anexo 5.1», «5.2», «5.3», «5.4»): datos generales, actividades por componente con su cronograma mensual, hitos con sus indicadores, pesos y montos (las fechas se calculan desde el inicio del proyecto) y programación financiera por rubro. Avisa si la programación no suma el presupuesto declarado.
  - Matriz de Hitos (hoja «3.1»): hitos e indicadores. Reimportar actualiza los hitos existentes.
  - Informe Trimestral (hojas «TRIM» y «FINANCIERO TRI»): avance técnico y gastos del trimestre.
- **Compras y servicios**: seguimiento del expediente por las 11 oficinas, en orden, con fechas de ingreso y salida, días en cada oficina, responsable, observaciones, rechazo y reapertura. Cada cambio queda registrado en un historial.
- **Presupuesto**: programado vs. ejecutado, saldo y porcentaje de ejecución; registro de gastos con O/S–O/C, SIAF y fase.
- **Inventarios**: materiales, bienes duraderos e insumos de laboratorio.
- **Documentos**: oficios, cartas, informes, contratos, etc., guardados en disco o en Nextcloud por proyecto y tipo. Solo se descargan con sesión iniciada y permiso sobre el proyecto.
- **Respaldos**: copia diaria de la base de datos (y a Nextcloud si está configurado).
- **Dashboard**: avance físico, ejecución presupuestal y compras en trámite por proyecto.

### Flujo de compras

1. Emisión de oficio
2. IGI
3. Vicerrectorado de Investigación
4. DGA
5. Abastecimiento
6. Presupuesto
7. Planificación
8. Estudio de mercado
9. Emisión de orden
10. **Bienes**: Recepción en almacén · **Servicios**: Informe de culminación
11. Conformidad

Solo se puede actualizar la etapa en curso: aprobarla pasa el expediente a la siguiente oficina; rechazarla lo detiene hasta que se reabre.

## Tecnología

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL 15, JWT, Pydantic, openpyxl/pandas.
- **Frontend**: React 18, TypeScript, Vite, Material-UI, React Query, Axios.
- **Despliegue**: Docker Compose.

## Inicio rápido

```bash
git clone https://github.com/esacaris/monitoreo-proins.git
cd monitoreo-proins
cp .env.example .env      # complete POSTGRES_PASSWORD, SECRET_KEY y ADMIN_PASSWORD
docker compose up -d
```

- Aplicación: http://localhost:3000 (usuario `admin` y la contraseña definida en `ADMIN_PASSWORD`)
- API y documentación: http://localhost:8000/api/v1/docs

Detalles, ejecución sin Docker y producción en [INSTALL.md](INSTALL.md).

### Laptop con Windows y NAS con Nextcloud

Para instalarla en una laptop con Windows que guarda los documentos y respaldos en Nextcloud, siga [docs/INSTALACION_WINDOWS.md](docs/INSTALACION_WINDOWS.md) (instalador `windows/instalar.bat`).

## Pruebas

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Las pruebas usan SQLite por defecto. Para correrlas contra PostgreSQL, defina `DATABASE_URL` antes de `pytest`.

## Pendiente

- **Validar la Matriz de Hitos y el Informe Trimestral con archivos reales.** El Plan Operativo ya se ajustó a un formato real de la UNJBG; los otros dos importadores se basan en la descripción de los formatos.
- **Google Drive.** Los documentos se guardan en disco o en Nextcloud (`STORAGE_BACKEND`); Google Drive no está implementado.
- **Informes en PDF/Excel.** `app/services/report_generator.py` tiene un borrador que aún no está conectado a ningún endpoint.
- **Migraciones de base de datos** (Alembic). Las tablas se crean al arrancar; cambios en los modelos requieren migrar a mano.
- Edición de hitos, actividades e informes por hito desde la interfaz (hoy se cargan por importación o por la API).

## Licencia

Uso exclusivo de la Universidad Nacional Jorge Basadre Grohmann (UNJBG).
