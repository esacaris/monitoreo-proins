"""
Dependencias compartidas por los endpoints
"""
import os
import uuid

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.proyecto import Proyecto, EquipoProyecto
from app.models.user import User, UserRole


def is_monitor(user: User) -> bool:
    return user.role == UserRole.MONITOR


def check_project_access(proyecto_id: int, user: User, db: Session) -> Proyecto:
    """Devuelve el proyecto si existe y el usuario es Monitor o miembro de su equipo."""
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proyecto no encontrado")
    if is_monitor(user):
        return proyecto
    es_miembro = db.query(EquipoProyecto).filter(
        EquipoProyecto.proyecto_id == proyecto_id,
        EquipoProyecto.usuario_id == user.id,
    ).first()
    if not es_miembro:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sin permiso para este proyecto")
    return proyecto


def safe_extension(filename: str | None, allowed: set[str] | None = None) -> str:
    ext = os.path.splitext(os.path.basename(filename or ""))[1].lower()
    if not ext.isascii() or not ext[1:].isalnum() or len(ext) > 10:
        ext = ""
    if allowed is not None and ext not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de archivo no permitido. Permitidos: {', '.join(sorted(allowed))}",
        )
    return ext


def save_upload(file: UploadFile, directory: str, allowed: set[str] | None = None) -> tuple[str, int]:
    """Guarda el archivo con un nombre aleatorio dentro de `directory`, respetando MAX_FILE_SIZE.

    El nombre original del usuario nunca se usa en la ruta del disco.
    """
    ext = safe_extension(file.filename, allowed)
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, f"{uuid.uuid4().hex}{ext}")
    size = 0
    try:
        with open(path, "wb") as out:
            while chunk := file.file.read(1024 * 1024):
                size += len(chunk)
                if size > settings.MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"El archivo supera el máximo de {settings.MAX_FILE_SIZE // (1024 * 1024)} MB",
                    )
                out.write(chunk)
    except Exception:
        if os.path.exists(path):
            os.remove(path)
        raise
    return path, size
