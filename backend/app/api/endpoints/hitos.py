"""
Endpoints de Hitos e Indicadores
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import Proyecto, EquipoProyecto
from app.models.hito import Hito, IndicadorHito
from app.schemas.hito import HitoCreate, HitoUpdate, Hito as HitoSchema

router = APIRouter()


def check_proyecto_access(proyecto_id: int, user: User, db: Session):
    """Verificar acceso al proyecto"""
    if user.role != "monitor":
        es_miembro = db.query(EquipoProyecto).filter(
            EquipoProyecto.proyecto_id == proyecto_id,
            EquipoProyecto.usuario_id == user.id
        ).first()
        if not es_miembro:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sin permiso")


@router.get("/proyecto/{proyecto_id}", response_model=List[HitoSchema])
def list_hitos_proyecto(
    proyecto_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Listar hitos de un proyecto"""
    check_proyecto_access(proyecto_id, current_user, db)
    hitos = db.query(Hito).filter(Hito.proyecto_id == proyecto_id).all()
    return hitos


@router.get("/{hito_id}", response_model=HitoSchema)
def get_hito(
    hito_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Obtener un hito"""
    hito = db.query(Hito).filter(Hito.id == hito_id).first()
    if not hito:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hito no encontrado")

    check_proyecto_access(hito.proyecto_id, current_user, db)
    return hito


@router.post("/", response_model=HitoSchema, status_code=status.HTTP_201_CREATED)
def create_hito(
    hito_in: HitoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Crear nuevo hito"""
    check_proyecto_access(hito_in.proyecto_id, current_user, db)

    hito = Hito(
        proyecto_id=hito_in.proyecto_id,
        numero_hito=hito_in.numero_hito,
        descripcion=hito_in.descripcion,
        duracion_meses=hito_in.duracion_meses,
        fecha_inicio=hito_in.fecha_inicio,
        fecha_fin=hito_in.fecha_fin,
        porcentaje_avance_fisico=hito_in.porcentaje_avance_fisico,
        porcentaje_avance_financiero=hito_in.porcentaje_avance_financiero,
        porcentaje_avance_hito=hito_in.porcentaje_avance_hito,
        estado=hito_in.estado
    )
    db.add(hito)
    db.flush()

    # Agregar indicadores
    for ind_data in hito_in.indicadores:
        indicador = IndicadorHito(hito_id=hito.id, **ind_data.dict())
        db.add(indicador)

    db.commit()
    db.refresh(hito)
    return hito


@router.put("/{hito_id}", response_model=HitoSchema)
def update_hito(
    hito_id: int,
    hito_in: HitoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Actualizar hito"""
    hito = db.query(Hito).filter(Hito.id == hito_id).first()
    if not hito:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hito no encontrado")

    check_proyecto_access(hito.proyecto_id, current_user, db)

    update_data = hito_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(hito, field, value)

    db.commit()
    db.refresh(hito)
    return hito


@router.delete("/{hito_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_hito(
    hito_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Eliminar hito"""
    hito = db.query(Hito).filter(Hito.id == hito_id).first()
    if not hito:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hito no encontrado")

    check_proyecto_access(hito.proyecto_id, current_user, db)

    db.delete(hito)
    db.commit()
    return None
