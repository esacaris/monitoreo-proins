"""
Almacenamiento de documentos: disco local o Nextcloud (WebDAV).

Cada archivo se identifica con una referencia que se guarda en Documento.archivo_url:
- local: la ruta del archivo en disco (dentro de UPLOAD_DIR)
- nextcloud: "nextcloud:" seguido de la ruta dentro de la cuenta de Nextcloud
"""
import os
import re
import shutil
import unicodedata
from typing import Iterator, Optional
from urllib.parse import quote

import httpx

from app.core.config import settings

NEXTCLOUD_PREFIX = "nextcloud:"
CHUNK = 1024 * 1024


class StorageError(Exception):
    pass


def nombre_seguro(texto: str, max_len: int = 80) -> str:
    """Nombre apto para archivos y carpetas: sin tildes, sin separadores de ruta ni caracteres raros."""
    texto = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    texto = re.sub(r"[^A-Za-z0-9._-]+", "_", texto).strip("._-")
    return texto[:max_len] or "archivo"


class LocalStorage:
    def __init__(self, base: str):
        self.base = os.path.realpath(base)

    def save(self, src_path: str, key: str) -> str:
        dest = os.path.join(self.base, key)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src_path, dest)
        return dest

    def _resolve(self, ref: str) -> Optional[str]:
        real = os.path.realpath(ref)
        return real if real.startswith(self.base + os.sep) else None

    def open(self, ref: str) -> Iterator[bytes]:
        path = self._resolve(ref)
        if not path or not os.path.exists(path):
            raise StorageError("El archivo no está disponible")

        def chunks():
            with open(path, "rb") as f:
                while data := f.read(CHUNK):
                    yield data
        return chunks()

    def delete(self, ref: str) -> None:
        path = self._resolve(ref)
        if path and os.path.exists(path):
            os.remove(path)

    def check(self) -> str:
        os.makedirs(self.base, exist_ok=True)
        probe = os.path.join(self.base, ".prueba")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
        return f"Carpeta local {self.base}"


class NextcloudStorage:
    def __init__(self, url: str, user: str, password: str, root: str, client: Optional[httpx.Client] = None):
        if not (url and user and password):
            raise StorageError("Faltan NEXTCLOUD_URL, NEXTCLOUD_USER o NEXTCLOUD_PASSWORD")
        self.dav = f"{url.rstrip('/')}/remote.php/dav/files/{quote(user)}"
        self.root = root.strip("/")
        self.client = client or httpx.Client(
            auth=(user, password),
            timeout=httpx.Timeout(30.0, read=300.0, write=300.0),
        )

    def _url(self, path: str) -> str:
        return f"{self.dav}/{quote(path)}"

    def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        try:
            return self.client.request(method, self._url(path), **kwargs)
        except httpx.HTTPError as e:
            raise StorageError(f"No se pudo conectar con Nextcloud: {e}") from e

    def _ensure_dirs(self, folder: str) -> None:
        current = ""
        for part in folder.split("/"):
            current = f"{current}/{part}" if current else part
            r = self._request("MKCOL", current)
            if r.status_code not in (201, 405):  # 405: la carpeta ya existe
                raise StorageError(f"Nextcloud rechazó crear la carpeta '{current}' ({r.status_code})")

    def save(self, src_path: str, key: str) -> str:
        path = f"{self.root}/{key}"
        self._ensure_dirs(path.rsplit("/", 1)[0])
        with open(src_path, "rb") as f:
            r = self._request("PUT", path, content=f)
        if r.status_code not in (201, 204):
            raise StorageError(f"Nextcloud rechazó el archivo ({r.status_code})")
        return NEXTCLOUD_PREFIX + path

    def open(self, ref: str) -> Iterator[bytes]:
        path = ref[len(NEXTCLOUD_PREFIX):]
        try:
            response = self.client.send(self.client.build_request("GET", self._url(path)), stream=True)
        except httpx.HTTPError as e:
            raise StorageError(f"No se pudo conectar con Nextcloud: {e}") from e
        if response.status_code != 200:
            response.close()
            raise StorageError("El archivo no está disponible en Nextcloud")

        def chunks():
            try:
                yield from response.iter_bytes(CHUNK)
            finally:
                response.close()
        return chunks()

    def delete(self, ref: str) -> None:
        r = self._request("DELETE", ref[len(NEXTCLOUD_PREFIX):])
        if r.status_code not in (204, 404):
            raise StorageError(f"Nextcloud rechazó eliminar el archivo ({r.status_code})")

    def check(self) -> str:
        self._ensure_dirs(self.root)
        r = self._request("PUT", f"{self.root}/.prueba", content=b"ok")
        if r.status_code not in (201, 204):
            raise StorageError(f"No se puede escribir en '{self.root}' ({r.status_code})")
        self._request("DELETE", f"{self.root}/.prueba")
        return f"Nextcloud {self.dav} (carpeta {self.root})"


_nextcloud: Optional[NextcloudStorage] = None


def get_storage():
    global _nextcloud
    if settings.STORAGE_BACKEND == "nextcloud":
        if _nextcloud is None:
            _nextcloud = NextcloudStorage(settings.NEXTCLOUD_URL, settings.NEXTCLOUD_USER,
                                          settings.NEXTCLOUD_PASSWORD, settings.NEXTCLOUD_ROOT)
        return _nextcloud
    return LocalStorage(settings.UPLOAD_DIR)


def storage_for(ref: str):
    """Almacenamiento donde está guardada una referencia (permite convivir archivos antiguos y nuevos)."""
    if ref.startswith(NEXTCLOUD_PREFIX):
        if settings.STORAGE_BACKEND != "nextcloud":
            raise StorageError("El archivo está en Nextcloud pero Nextcloud no está configurado")
        return get_storage()
    return LocalStorage(settings.UPLOAD_DIR)
