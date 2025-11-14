"""Endpoints de Documentos"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime
from app.core.security import get_current_active_user
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import EquipoProyecto
from app.models.documento import Documento
from app.schemas.documento import DocumentoUpload, Documento as DocSchema

router = APIRouter()

def check_access(proyecto_id: int, user: User, db: Session):
    if user.role != "monitor" and not db.query(EquipoProyecto).filter(
        EquipoProyecto.proyecto_id == proyecto_id, EquipoProyecto.usuario_id == user.id
    ).first():
        raise HTTPException(403)

@router.get("/proyecto/{proyecto_id}", response_model=List[DocSchema])
def list_documentos(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(Documento).filter(Documento.proyecto_id == proyecto_id).all()

@router.post("/upload", response_model=DocSchema, status_code=201)
async def upload_documento(
    proyecto_id: int,
    tipo: str,
    titulo: str,
    file: UploadFile = File(...),
    descripcion: str = None,
    numero_documento: str = None,
    autor: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Upload de documento"""
    check_access(proyecto_id, current_user, db)

    # Crear directorio si no existe
    upload_dir = f"{settings.UPLOAD_DIR}/{proyecto_id}"
    os.makedirs(upload_dir, exist_ok=True)

    # Generar nombre único
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    file_path = f"{upload_dir}/{filename}"

    # Guardar archivo
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Crear registro en BD
    doc = Documento(
        proyecto_id=proyecto_id,
        tipo=tipo,
        titulo=titulo,
        descripcion=descripcion,
        numero_documento=numero_documento,
        autor=autor,
        archivo_url=file_path,
        archivo_nombre=file.filename,
        archivo_tamano=os.path.getsize(file_path),
        archivo_tipo=file.content_type
    )

    db.add(doc)
    db.commit()
    db.refresh(doc)

    return doc

@router.delete("/{documento_id}", status_code=204)
def delete_documento(documento_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    doc = db.query(Documento).filter(Documento.id == documento_id).first()
    if not doc:
        raise HTTPException(404)
    check_access(doc.proyecto_id, current_user, db)

    # Eliminar archivo físico
    if os.path.exists(doc.archivo_url):
        os.remove(doc.archivo_url)

    db.delete(doc)
    db.commit()
