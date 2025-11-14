"""Endpoints de Inventarios"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import EquipoProyecto
from app.models.inventario import InventarioMaterial, InventarioInsumo
from app.schemas.inventario import (
    InventarioMaterialCreate, InventarioMaterial as MatSchema,
    InventarioInsumoCreate, InventarioInsumo as InsSchema
)

router = APIRouter()

def check_access(proyecto_id: int, user: User, db: Session):
    if user.role != "monitor" and not db.query(EquipoProyecto).filter(
        EquipoProyecto.proyecto_id == proyecto_id, EquipoProyecto.usuario_id == user.id
    ).first():
        raise HTTPException(403)

@router.get("/materiales/{proyecto_id}", response_model=List[MatSchema])
def list_materiales(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(InventarioMaterial).filter(InventarioMaterial.proyecto_id == proyecto_id).all()

@router.post("/materiales", response_model=MatSchema, status_code=201)
def create_material(mat_in: InventarioMaterialCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(mat_in.proyecto_id, current_user, db)
    mat = InventarioMaterial(**mat_in.dict())
    db.add(mat)
    db.commit()
    db.refresh(mat)
    return mat

@router.get("/insumos/{proyecto_id}", response_model=List[InsSchema])
def list_insumos(proyecto_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(proyecto_id, current_user, db)
    return db.query(InventarioInsumo).filter(InventarioInsumo.proyecto_id == proyecto_id).all()

@router.post("/insumos", response_model=InsSchema, status_code=201)
def create_insumo(ins_in: InventarioInsumoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    check_access(ins_in.proyecto_id, current_user, db)
    ins = InventarioInsumo(**ins_in.dict())
    db.add(ins)
    db.commit()
    db.refresh(ins)
    return ins
