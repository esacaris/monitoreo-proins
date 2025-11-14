"""
Endpoints de Importación de Excel
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime

from app.core.security import get_current_active_user
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.proyecto import Proyecto, EquipoProyecto
from app.models.hito import Hito, IndicadorHito
from app.models.actividad import Actividad, ActividadMes
from app.models.gasto import Gasto, ProgramacionFinanciera
from app.services.excel_importer import ExcelImporter

router = APIRouter()


def check_proyecto_access(proyecto_id: int, user: User, db: Session):
    """Verificar acceso al proyecto"""
    if user.role != "monitor":
        es_miembro = db.query(EquipoProyecto).filter(
            EquipoProyecto.proyecto_id == proyecto_id,
            EquipoProyecto.usuario_id == user.id
        ).first()
        if not es_miembro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sin permiso para este proyecto"
            )


@router.post("/plan-operativo/{proyecto_id}")
async def import_plan_operativo(
    proyecto_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Importar Plan Operativo desde Excel"""
    check_proyecto_access(proyecto_id, current_user, db)

    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")

    # Guardar archivo temporalmente
    temp_file = f"/tmp/{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # Importar datos
        importer = ExcelImporter()
        data = importer.import_plan_operativo(temp_file)

        # Actualizar datos generales del proyecto
        if data["datos_generales"]:
            for key, value in data["datos_generales"].items():
                if value and hasattr(proyecto, key):
                    setattr(proyecto, key, value)

        # Crear actividades
        actividades_creadas = 0
        for act_data in data["actividades"]:
            actividad = Actividad(
                proyecto_id=proyecto_id,
                componente=act_data.get("componente"),
                descripcion=act_data["descripcion"],
                unidad_medida=act_data.get("unidad_medida"),
                cantidad_meta=act_data.get("cantidad_meta"),
                medio_verificacion=act_data.get("medio_verificacion")
            )
            db.add(actividad)
            db.flush()

            # Crear meses
            for mes_data in act_data.get("meses", []):
                mes = ActividadMes(
                    actividad_id=actividad.id,
                    mes=mes_data["mes"],
                    programado=mes_data.get("programado", False)
                )
                db.add(mes)

            actividades_creadas += 1

        # Crear programación financiera
        prog_creadas = 0
        for prog_data in data["programacion_financiera"]:
            for mes_data in prog_data.get("presupuesto_mensual", []):
                prog = ProgramacionFinanciera(
                    proyecto_id=proyecto_id,
                    clasificador=prog_data.get("clasificador"),
                    codigo=prog_data.get("codigo"),
                    denominacion_gasto=prog_data["denominacion_gasto"],
                    mes=mes_data["mes"],
                    monto_programado=mes_data["monto"]
                )
                db.add(prog)
                prog_creadas += 1

        db.commit()

        return {
            "success": True,
            "message": "Plan operativo importado exitosamente",
            "actividades_creadas": actividades_creadas,
            "programacion_financiera_creada": prog_creadas,
            "errores": data.get("errores", [])
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al importar: {str(e)}")
    finally:
        # Eliminar archivo temporal
        if os.path.exists(temp_file):
            os.remove(temp_file)


@router.post("/matriz-hitos/{proyecto_id}")
async def import_matriz_hitos(
    proyecto_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Importar Matriz de Hitos desde Excel"""
    check_proyecto_access(proyecto_id, current_user, db)

    temp_file = f"/tmp/{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        importer = ExcelImporter()
        data = importer.import_matriz_hitos(temp_file)

        hitos_creados = 0
        indicadores_creados = 0

        for hito_data in data["hitos"]:
            hito = Hito(
                proyecto_id=proyecto_id,
                numero_hito=hito_data["numero_hito"],
                duracion_meses=hito_data.get("duracion_meses"),
                fecha_inicio=hito_data.get("fecha_inicio"),
                fecha_fin=hito_data.get("fecha_fin")
            )
            db.add(hito)
            db.flush()
            hitos_creados += 1

            for ind_data in hito_data.get("indicadores", []):
                indicador = IndicadorHito(
                    hito_id=hito.id,
                    n_indicador=ind_data.get("n_indicador"),
                    descripcion_indicador=ind_data["descripcion_indicador"],
                    cantidad_a_presentar=ind_data.get("cantidad_a_presentar"),
                    medio_verificacion=ind_data.get("medio_verificacion"),
                    porcentaje_avance_fisico=ind_data.get("porcentaje_avance_fisico", 0),
                    presupuesto_total=ind_data.get("presupuesto_total", 0)
                )
                db.add(indicador)
                indicadores_creados += 1

        db.commit()

        return {
            "success": True,
            "message": "Matriz de hitos importada exitosamente",
            "hitos_creados": hitos_creados,
            "indicadores_creados": indicadores_creados,
            "errores": data.get("errores", [])
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al importar: {str(e)}")
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)


@router.post("/informe-trimestral/{proyecto_id}")
async def import_informe_trimestral(
    proyecto_id: int,
    trimestre: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Importar Informe Trimestral desde Excel"""
    check_proyecto_access(proyecto_id, current_user, db)

    temp_file = f"/tmp/{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        from app.models.informe import AvanceTrimestr alTecnico

        importer = ExcelImporter()
        data = importer.import_informe_trimestral(temp_file)

        avances_creados = 0
        gastos_creados = 0

        # Crear avances técnicos
        for avance_data in data["avances_tecnicos"]:
            avance = AvanceTrimestr alTecnico(
                proyecto_id=proyecto_id,
                trimestre=trimestre,
                nivel=avance_data.get("nivel"),
                indicador=avance_data.get("indicador"),
                actividad=avance_data.get("actividad"),
                unidad_medida=avance_data.get("unidad_medida"),
                meta_proyecto=avance_data.get("meta_proyecto"),
                meta_trimestre=avance_data.get("meta_trimestre"),
                valor_alcanzado=avance_data.get("valor_alcanzado"),
                porcentaje_avance=avance_data.get("porcentaje_avance", 0),
                observaciones=avance_data.get("observaciones")
            )
            db.add(avance)
            avances_creados += 1

        # Crear gastos
        for gasto_data in data["gastos_trimestrales"]:
            gasto = Gasto(
                proyecto_id=proyecto_id,
                trimestre=trimestre,
                tipo_periodo="trimestral",
                partida_presupuestal=gasto_data.get("partida_presupuestal"),
                descripcion_gasto=gasto_data["descripcion_gasto"],
                num_os_oc=gasto_data.get("num_os_oc"),
                fecha_os_oc=gasto_data.get("fecha_os_oc"),
                registro_siaf=gasto_data.get("registro_siaf"),
                fase=gasto_data.get("fase"),
                importe_total=gasto_data.get("importe_total", 0)
            )
            db.add(gasto)
            gastos_creados += 1

        db.commit()

        return {
            "success": True,
            "message": "Informe trimestral importado exitosamente",
            "avances_creados": avances_creados,
            "gastos_creados": gastos_creados,
            "errores": data.get("errores", [])
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al importar: {str(e)}")
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)


@router.post("/detectar-tipo")
async def detectar_tipo_archivo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """Detectar automáticamente el tipo de archivo Excel"""
    temp_file = f"/tmp/{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        importer = ExcelImporter()
        tipo = importer.detect_file_type(temp_file)

        return {
            "tipo_detectado": tipo,
            "nombre_archivo": file.filename
        }

    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
