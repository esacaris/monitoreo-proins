# Instalación en una laptop con Windows conectada al NAS

Esta guía instala la plataforma en una laptop con Windows 10/11 que hace de servidor. Los documentos se guardan en el Nextcloud del NAS (WD My Cloud) y los respaldos diarios de la base de datos también.

```
 PC de los usuarios ──► Laptop (Windows + Docker Desktop) ──► NAS WD My Cloud (Nextcloud)
     navegador            plataforma + base de datos           documentos y respaldos
```

## Requisitos

- **Laptop:** Windows 10 (22H2) u 11 de 64 bits, 8 GB de RAM (16 GB recomendado), 20 GB libres en disco y virtualización activada en la BIOS.
- **Red:** la laptop debe estar en la red de la universidad (cable o WiFi), la misma desde la que los usuarios entrarán. Si está conectada con un cable directo solo al NAS, los demás no podrán entrar.
- **Nextcloud:** una cuenta exclusiva para la plataforma (por ejemplo `plataforma`), creada por el administrador del NAS. Recomendado: con esa cuenta, en Nextcloud > Ajustes > Seguridad, crear una **contraseña de aplicación** y usarla en el instalador.

## 1. Instalar Docker Desktop

1. Descargar Docker Desktop desde https://www.docker.com/products/docker-desktop/ e instalarlo con la opción **WSL 2**.
2. Reiniciar la laptop.
3. Abrir Docker Desktop, aceptar los términos y esperar a que abajo diga **Engine running**.
4. En Docker Desktop > Settings > General, dejar marcado **Start Docker Desktop when you sign in to your computer**.

## 2. Descargar la plataforma

En GitHub, en la rama de la plataforma, usar **Code > Download ZIP** y descomprimirlo, por ejemplo en `C:\Plataforma`. (Si la laptop tiene Git, también puede clonarse.)

## 3. Ejecutar el instalador

Abrir la carpeta `windows` y hacer clic derecho en **instalar.bat > Ejecutar como administrador** (como administrador abre el puerto en el firewall automáticamente). El instalador:

1. Comprueba que Docker Desktop esté funcionando.
2. Pregunta el puerto (por defecto `8080`), la dirección de Nextcloud **de la red interna** (la misma que figura en la guía de acceso del NAS para usar dentro de la UNJBG), el usuario, la contraseña y la carpeta donde guardar (por defecto `Plataforma_Proyectos`).
3. Genera las claves internas y guarda todo en `.env.servidor`. **No comparta ese archivo.**
4. Construye e inicia la plataforma (la primera vez tarda 10–20 minutos).
5. Comprueba que puede escribir en Nextcloud.
6. Abre el puerto en el firewall y evita que la laptop se suspenda enchufada.
7. Ofrece cargar datos de demostración.
8. Muestra la dirección para entrar y la contraseña del usuario `admin`.

Desde otras PC de la red se entra con `http://IP-DE-LA-LAPTOP:8080`. Para que esa dirección no cambie, pida al área de redes una IP fija (reserva DHCP) para la laptop.

## Dónde quedan los archivos en Nextcloud

```
Plataforma_Proyectos/
├── CODIGO-DEL-PROYECTO/
│   ├── Oficios/
│   ├── Cartas/
│   ├── Informes_Tecnicos/
│   ├── Ordenes_Compra/
│   └── …
└── _respaldos/
    └── monitoreo_AAAAMMDD_HHMM.sql.gz
```

Los archivos se pueden ver desde Nextcloud, pero **se deben subir y borrar desde la plataforma**: si se mueven o borran directamente en Nextcloud, la plataforma ya no los encontrará.

## Uso diario

Los accesos directos están en la carpeta `windows`:

| Archivo | Para qué |
|---|---|
| `instalar.bat` | Instalar, o actualizar tras descargar una versión nueva (conserva datos y configuración). |
| `iniciar.bat` / `detener.bat` | Encender o apagar la plataforma. |
| `respaldo_ahora.bat` | Hacer un respaldo en el momento (además del diario a las 2:00 a. m.). |
| `ver_registros.bat` | Ver los últimos mensajes del sistema si algo falla. |

Tras un reinicio de Windows, la plataforma vuelve a arrancar sola **cuando se inicia sesión** en la laptop (Docker Desktop arranca al iniciar sesión). Deje la sesión iniciada o configure el inicio de sesión automático.

## Restaurar un respaldo

1. Copiar el respaldo (`.sql.gz`) desde Nextcloud `_respaldos` a la carpeta de la plataforma y descomprimirlo (por ejemplo con 7-Zip) para obtener el `.sql`.
2. En una terminal, dentro de la carpeta de la plataforma:

```
docker compose -f docker-compose.servidor.yml --env-file .env.servidor exec -T db psql -U postgres -d monitoreo_proins -v ON_ERROR_STOP=1 < monitoreo_AAAAMMDD_HHMM.sql
```

El respaldo reemplaza todas las tablas por su contenido.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| «Docker Desktop no está en ejecución» | Abrir Docker Desktop, esperar «Engine running» y volver a ejecutar el instalador. |
| «ERROR de almacenamiento» | Revisar dirección, usuario y contraseña de Nextcloud en `.env.servidor` (desde la laptop, la dirección debe abrir Nextcloud en el navegador) y ejecutar `instalar.bat` de nuevo. |
| Otras PC no pueden entrar | Ejecutar `instalar.bat` como administrador (firewall), comprobar que estén en la misma red y usar la IP que muestra el instalador. |
| Subir un documento da error 502 | El NAS no responde: comprobar que esté encendido y que Nextcloud abra en el navegador. |
| Olvidé la contraseña de `admin` | Está en `.env.servidor` (`ADMIN_PASSWORD`) solo si no se cambió; si se cambió, otro usuario Monitor puede restablecerla desde Usuarios. |

## Seguridad

- El NAS y la plataforma usan HTTP sin cifrar. Para una prueba dentro de la red de la universidad es aceptable; antes de usarla con datos reales o desde fuera del campus, configure HTTPS.
- Cambie la contraseña de `admin` al primer ingreso y cree un usuario por persona.
