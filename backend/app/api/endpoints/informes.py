"""Endpoints de Informes"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import EquipoProyecto
from app.models.hito import Hito
from app.models.informe import InformeHito, AvanceTrimestr alTecnico
from app.schemas.informe import (
    InformeHitoCreate, InformeHito as InfHitoSchema,
    AvanceTrimestr alTecnicoCreate, AvanceTrimestr alTecnico as AvanceSchema
)

router = APIRouter()

def check_access(proyecto_id: int, user: User, db: Session):
    if user.role != "monitor" and not db.query(EquipoProyecto).filter(
        EquipoProyecto.proyecto_id == proyecto_id, EquipoProyecto.usuario_id == user.id
    ).first():
        raise HTTPException(403)

@router.get("/hito/{hito_id}", response_model=List[InfHitoSchema])
def list_informes_hito(hito_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    hito = db.query(Hito).filter(Hito.id == hito_id).first()
    if not hito:
        raise HTTPException(404)
    check_access(hito.proyecto_id, current_user, db)
    return db.query(InformeHito).filter(InformeHito.hito_id == hito_id).all()

@router.post("/hito", response_model=InfHitoSchema, status_code=201)
def create_informe_hito(inf_in: InformeHitoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    hito = db.query(Hito).filter(Hito.id == inf_in.hito_id).first()
    if not hito:
        raise HTTPException(404)
    check_access(hito.proyecto_id, current_user, db)
    inf = InformeHito(**inf_in.dict())
    db.add(inf)
    db.commit()
    db.refresh(inf)
    return inf

@router.get("/trimestral/{proyecto_id}", response_model=List[AvanceSchema])
def list_avances_trimestrales(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(AvanceTrimestr alTecnico).filter(AvanceTrimestr alTecnico.proyecto_id == proyecto_id).all()

@router.post("/trimestral", response_model=AvanceSchema, status_code=201)
def create_avance_trimestral(av_in: AvanceTrimestr alTecnicoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(av_in.proyecto_id, current_user, db)
    av = AvanceTrimestr alTecnico(**av_in.dict())
    db.add(av)
    db.commit()
    db.refresh(av)
    return av
