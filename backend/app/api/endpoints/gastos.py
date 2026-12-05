"""Endpoints de Gastos y Programación Financiera"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.gasto import Gasto, ProgramacionFinanciera
from app.schemas.gasto import GastoCreate, Gasto as GastoSchema, ProgramacionFinancieraCreate, ProgramacionFinanciera as ProgFinSchema
from app.api.deps import check_project_access as check_access

router = APIRouter()


@router.get("/proyecto/{proyecto_id}", response_model=List[GastoSchema])
def list_gastos(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(Gasto).filter(Gasto.proyecto_id == proyecto_id).order_by(Gasto.id.desc()).all()

@router.post("/", response_model=GastoSchema, status_code=201)
def create_gasto(gasto_in: GastoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(gasto_in.proyecto_id, current_user, db)
    gasto = Gasto(**gasto_in.model_dump())
    db.add(gasto)
    db.commit()
    db.refresh(gasto)
    return gasto

@router.get("/programacion/{proyecto_id}", response_model=List[ProgFinSchema])
def list_programacion(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(ProgramacionFinanciera).filter(ProgramacionFinanciera.proyecto_id == proyecto_id).all()

@router.post("/programacion", response_model=ProgFinSchema, status_code=201)
def create_programacion(prog_in: ProgramacionFinancieraCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(prog_in.proyecto_id, current_user, db)
    prog = ProgramacionFinanciera(**prog_in.model_dump())
    db.add(prog)
    db.commit()
    db.refresh(prog)
    return prog


@router.delete("/{gasto_id}", status_code=204)
def delete_gasto(gasto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    gasto = db.query(Gasto).filter(Gasto.id == gasto_id).first()
    if not gasto:
        raise HTTPException(status_code=404, detail="Gasto no encontrado")
    check_access(gasto.proyecto_id, current_user, db)
    db.delete(gasto)
    db.commit()
