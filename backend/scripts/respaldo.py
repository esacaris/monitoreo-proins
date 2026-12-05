"""
Respaldo de la base de datos.

    python -m scripts.respaldo            # servicio: un respaldo al iniciar y luego uno diario a BACKUP_HOUR
    python -m scripts.respaldo --una-vez  # un solo respaldo

Cada respaldo es un .sql.gz en BACKUP_DIR (se conservan los últimos BACKUP_KEEP) y, si el
almacenamiento es Nextcloud, se copia también a <NEXTCLOUD_ROOT>/_respaldos.
"""
import glob
import gzip
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

from app.core.config import settings
from app.services.storage import NextcloudStorage, StorageError, get_storage


def respaldar() -> str:
    os.makedirs(settings.BACKUP_DIR, exist_ok=True)
    nombre = f"monitoreo_{datetime.now():%Y%m%d_%H%M}.sql.gz"
    destino = os.path.join(settings.BACKUP_DIR, nombre)
    url = settings.DATABASE_URL.replace("postgresql+psycopg2://", "postgresql://")
    dump = subprocess.run(["pg_dump", "--no-owner", "--clean", "--if-exists", url], capture_output=True, check=True)
    with gzip.open(destino, "wb") as f:
        f.write(dump.stdout)

    storage = get_storage()
    if isinstance(storage, NextcloudStorage):
        storage.save(destino, f"_respaldos/{nombre}")

    for viejo in sorted(glob.glob(os.path.join(settings.BACKUP_DIR, "monitoreo_*.sql.gz")))[:-settings.BACKUP_KEEP]:
        os.remove(viejo)
    return destino


def _ejecutar() -> bool:
    try:
        print(f"[{datetime.now():%Y-%m-%d %H:%M}] Respaldo creado: {respaldar()}", flush=True)
        return True
    except (subprocess.CalledProcessError, StorageError, OSError) as e:
        detalle = e.stderr.decode(errors="ignore") if isinstance(e, subprocess.CalledProcessError) else e
        print(f"[{datetime.now():%Y-%m-%d %H:%M}] ERROR en el respaldo: {detalle}", flush=True)
        return False


if __name__ == "__main__":
    exito = _ejecutar()
    if "--una-vez" in sys.argv:
        sys.exit(0 if exito else 1)
    while True:
        ahora = datetime.now()
        siguiente = ahora.replace(hour=settings.BACKUP_HOUR, minute=0, second=0, microsecond=0)
        if siguiente <= ahora:
            siguiente += timedelta(days=1)
        time.sleep((siguiente - ahora).total_seconds())
        _ejecutar()
