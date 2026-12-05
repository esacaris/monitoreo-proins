"""Endpoints de Documentos"""
import os
import tempfile
import uuid
from datetime import date
from typing import List, Optional
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import check_project_access, save_upload
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.documento import Documento, TipoDocumento
from app.models.user import User
from app.schemas.documento import Documento as DocSchema
from app.services.storage import StorageError, get_storage, nombre_seguro, storage_for

router = APIRouter()

# Carpeta donde se guarda cada tipo de documento dentro de la carpeta del proyecto
CARPETA_POR_TIPO = {
    TipoDocumento.OFICIO: "Oficios",
    TipoDocumento.CARTA: "Cartas",
    TipoDocumento.INFORME_TECNICO: "Informes_Tecnicos",
    TipoDocumento.INFORME_FINANCIERO: "Informes_Financieros",
    TipoDocumento.CONTRATO: "Contratos",
    TipoDocumento.ORDEN_SERVICIO: "Ordenes_Servicio",
    TipoDocumento.ORDEN_COMPRA: "Ordenes_Compra",
    TipoDocumento.ACTA: "Actas",
    TipoDocumento.RESOLUCIÓN: "Resoluciones",
    TipoDocumento.OTRO: "Otros",
}


def _get_documento(documento_id: int, user: User, db: Session) -> Documento:
    doc = db.query(Documento).filter(Documento.id == documento_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Documento no encontrado")
    check_project_access(doc.proyecto_id, user, db)
    return doc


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
    proyecto = check_project_access(proyecto_id, current_user, db)
    nombre = os.path.basename(file.filename or "archivo")
    key = "/".join([
        nombre_seguro(proyecto.codigo),
        CARPETA_POR_TIPO.get(tipo, "Otros"),
        f"{date.today():%Y%m%d}_{uuid.uuid4().hex[:8]}_{nombre_seguro(nombre)}",
    ])

    with tempfile.TemporaryDirectory() as tmp:
        temporal, size = save_upload(file, tmp)
        try:
            ref = get_storage().save(temporal, key)
        except StorageError as e:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"No se pudo guardar el archivo: {e}")

    doc = Documento(
        proyecto_id=proyecto_id,
        tipo=tipo,
        titulo=titulo,
        descripcion=descripcion,
        numero_documento=numero_documento,
        autor=autor,
        archivo_url=ref,
        archivo_nombre=nombre,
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
    try:
        contenido = storage_for(doc.archivo_url).open(doc.archivo_url)
    except StorageError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    nombre = doc.archivo_nombre or f"documento-{doc.id}"
    return StreamingResponse(
        contenido,
        media_type=doc.archivo_tipo or "application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(nombre)}"},
    )


@router.delete("/{documento_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_documento(documento_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    doc = _get_documento(documento_id, current_user, db)
    try:
        storage_for(doc.archivo_url).delete(doc.archivo_url)
    except StorageError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"No se pudo eliminar el archivo: {e}")
    db.delete(doc)
    db.commit()
