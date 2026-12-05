"""Endpoints de Documentos"""
import os
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import check_project_access, save_upload
from app.core.config import settings
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.documento import Documento, TipoDocumento
from app.models.user import User
from app.schemas.documento import Documento as DocSchema

router = APIRouter()


def _get_documento(documento_id: int, user: User, db: Session) -> Documento:
    doc = db.query(Documento).filter(Documento.id == documento_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Documento no encontrado")
    check_project_access(doc.proyecto_id, user, db)
    return doc


def _ruta_en_uploads(path: str) -> Optional[str]:
    base = os.path.realpath(settings.UPLOAD_DIR)
    real = os.path.realpath(path)
    return real if real.startswith(base + os.sep) else None


@router.get("/proyecto/{proyecto_id}", response_model=List[DocSchema])
def list_documentos(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_project_access(proyecto_id, current_user, db)
    return db.query(Documento).filter(Documento.proyecto_id == proyecto_id).order_by(Documento.id.desc()).all()


@router.post("/upload", response_model=DocSchema, status_code=status.HTTP_201_CREATED)
def upload_documento(
    proyecto_id: int = Form(...),
    tipo: TipoDocumento = Form(...),
    titulo: str = Form(..., min_length=1),
    file: UploadFile = File(...),
    descripcion: Optional[str] = Form(None),
    numero_documento: Optional[str] = Form(None),
    autor: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    check_project_access(proyecto_id, current_user, db)
    path, size = save_upload(file, os.path.join(settings.UPLOAD_DIR, str(proyecto_id)))

    doc = Documento(
        proyecto_id=proyecto_id,
        tipo=tipo,
        titulo=titulo,
        descripcion=descripcion,
        numero_documento=numero_documento,
        autor=autor,
        archivo_url=path,
        archivo_nombre=os.path.basename(file.filename or "archivo"),
        archivo_tamano=size,
        archivo_tipo=file.content_type,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/{documento_id}/descargar")
def descargar_documento(documento_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    doc = _get_documento(documento_id, current_user, db)
    path = _ruta_en_uploads(doc.archivo_url)
    if not path or not os.path.exists(path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El archivo no está disponible")
    return FileResponse(path, media_type=doc.archivo_tipo or "application/octet-stream", filename=doc.archivo_nombre)


@router.delete("/{documento_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_documento(documento_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    doc = _get_documento(documento_id, current_user, db)
    path = _ruta_en_uploads(doc.archivo_url)
    if path and os.path.exists(path):
        os.remove(path)
    db.delete(doc)
    db.commit()
