"""Endpoints de Informes"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.hito import Hito
from app.models.informe import InformeHito, AvanceTrimestralTecnico
from app.schemas.informe import (
    InformeHitoCreate, InformeHito as InfHitoSchema,
    AvanceTrimestralTecnicoCreate, AvanceTrimestralTecnico as AvanceSchema
)
from app.api.deps import check_project_access as check_access

router = APIRouter()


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
    inf = InformeHito(**inf_in.model_dump())
    db.add(inf)
    db.commit()
    db.refresh(inf)
    return inf

@router.get("/trimestral/{proyecto_id}", response_model=List[AvanceSchema])
def list_avances_trimestrales(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(AvanceTrimestralTecnico).filter(AvanceTrimestralTecnico.proyecto_id == proyecto_id).all()

@router.post("/trimestral", response_model=AvanceSchema, status_code=201)
def create_avance_trimestral(av_in: AvanceTrimestralTecnicoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(av_in.proyecto_id, current_user, db)
    av = AvanceTrimestralTecnico(**av_in.model_dump())
    db.add(av)
    db.commit()
    db.refresh(av)
    return av
