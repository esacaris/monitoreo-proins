"""
Endpoints de Importación de Excel
"""
import tempfile
from datetime import timedelta

from dateutil.relativedelta import relativedelta

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import check_project_access, save_upload
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.actividad import Actividad, ActividadMes
from app.models.gasto import Gasto, ProgramacionFinanciera
from app.models.hito import Hito, IndicadorHito
from app.models.informe import AvanceTrimestralTecnico
from app.models.proyecto import Proyecto
from app.models.user import User
from app.services.excel_importer import ExcelImporter

router = APIRouter()

EXCEL_EXTENSIONS = {".xlsx", ".xlsm"}


def _parse(file: UploadFile, parser):
    """Guarda el Excel en un directorio temporal y lo procesa con `parser`."""
    with tempfile.TemporaryDirectory() as tmp:
        path, _ = save_upload(file, tmp, EXCEL_EXTENSIONS)
        try:
            return parser(path)
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"No se pudo leer el Excel: {e}")


def _sin_datos(data: dict, *keys: str):
    if not any(data[k] for k in keys):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "No se encontraron datos para importar", "errores": data.get("errores", [])},
        )


def _upsert_hitos(db: Session, proyecto: Proyecto, hitos: list) -> tuple[int, int, int]:
    """Crea o actualiza hitos por número. Los informes y riesgos de un hito existente se conservan.

    Si el Excel indica meses relativos (MES 1 … MES 6), las fechas se calculan desde el inicio del proyecto.
    """
    creados = actualizados = total_indicadores = 0
    for datos in hitos:
        datos = dict(datos)
        indicadores = datos.pop("indicadores", [])
        hito = db.query(Hito).filter(Hito.proyecto_id == proyecto.id, Hito.numero_hito == datos["numero_hito"]).first()
        if hito:
            actualizados += 1
        else:
            hito = Hito(proyecto_id=proyecto.id, numero_hito=datos["numero_hito"])
            db.add(hito)
            creados += 1
        for campo, valor in datos.items():
            if valor is not None:
                setattr(hito, campo, valor)
        if hito.mes_inicio and not datos.get("fecha_inicio"):
            hito.fecha_inicio = proyecto.fecha_inicio + relativedelta(months=hito.mes_inicio - 1)
        if hito.mes_fin and not datos.get("fecha_fin"):
            hito.fecha_fin = proyecto.fecha_inicio + relativedelta(months=hito.mes_fin) - timedelta(days=1)
        db.flush()

        if indicadores:
            db.query(IndicadorHito).filter(IndicadorHito.hito_id == hito.id).delete(synchronize_session=False)
            for ind in indicadores:
                db.add(IndicadorHito(hito_id=hito.id, **ind))
            total_indicadores += len(indicadores)
            avances = [ind["porcentaje_avance_fisico"] for ind in indicadores if ind.get("porcentaje_avance_fisico") is not None]
            if avances:
                hito.porcentaje_avance_fisico = round(sum(avances) / len(avances), 1)
    return creados, actualizados, total_indicadores


def _ya_existe(mensaje: str):
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"{mensaje}. Vuelva a importar con 'reemplazar' activado para sustituirlos.",
    )


@router.post("/plan-operativo/{proyecto_id}")
def import_plan_operativo(
    proyecto_id: int,
    file: UploadFile = File(...),
    reemplazar: bool = Query(False, description="Borrar actividades y programación financiera existentes"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Importar Plan Operativo: datos generales (5.1), actividades (5.2), hitos (5.3) y programación financiera (5.4).

    Los hitos se crean o actualizan por número; actividades y programación financiera requieren
    `reemplazar` si ya existen.
    """
    proyecto = check_project_access(proyecto_id, current_user, db)
    data = _parse(file, ExcelImporter.import_plan_operativo)
    _sin_datos(data, "actividades", "programacion_financiera", "hitos")

    existentes = proyecto.actividades or proyecto.programacion_financiera
    if existentes and not reemplazar:
        _ya_existe("El proyecto ya tiene actividades o programación financiera")
    if reemplazar:
        db.query(ActividadMes).filter(
            ActividadMes.actividad_id.in_(db.query(Actividad.id).filter(Actividad.proyecto_id == proyecto_id))
        ).delete(synchronize_session=False)
        db.query(Actividad).filter(Actividad.proyecto_id == proyecto_id).delete(synchronize_session=False)
        db.query(ProgramacionFinanciera).filter(ProgramacionFinanciera.proyecto_id == proyecto_id).delete(synchronize_session=False)

    for key, value in data["datos_generales"].items():
        if value:
            setattr(proyecto, key, value)

    for act_data in data["actividades"]:
        meses = act_data.pop("meses", [])
        actividad = Actividad(proyecto_id=proyecto_id, **act_data)
        db.add(actividad)
        db.flush()
        for mes in meses:
            db.add(ActividadMes(actividad_id=actividad.id, **mes))

    prog_creadas = 0
    for prog in data["programacion_financiera"]:
        for mes in prog["presupuesto_mensual"]:
            db.add(ProgramacionFinanciera(
                proyecto_id=proyecto_id,
                rubro=prog["rubro"],
                clasificador=prog["clasificador"],
                codigo=prog["codigo"],
                denominacion_gasto=prog["denominacion_gasto"],
                mes=mes["mes"],
                monto_programado=mes["monto"],
            ))
            prog_creadas += 1

    hitos_creados, hitos_actualizados, indicadores = _upsert_hitos(db, proyecto, data["hitos"])
    db.commit()
    return {
        "success": True,
        "message": "Plan operativo importado",
        "actividades_creadas": len(data["actividades"]),
        "hitos_creados": hitos_creados,
        "hitos_actualizados": hitos_actualizados,
        "indicadores_creados": indicadores,
        "partidas_presupuestales": len(data["programacion_financiera"]),
        "presupuesto_programado": round(sum(m["monto"] for p in data["programacion_financiera"] for m in p["presupuesto_mensual"]), 2),
        "errores": data["errores"],
    }


@router.post("/matriz-hitos/{proyecto_id}")
def import_matriz_hitos(
    proyecto_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Importar Matriz de Hitos (hoja 3.1).

    Si un hito con el mismo número ya existe, se actualizan sus datos y se reemplazan sus
    indicadores; sus informes y riesgos se conservan.
    """
    proyecto = check_project_access(proyecto_id, current_user, db)
    data = _parse(file, ExcelImporter.import_matriz_hitos)
    _sin_datos(data, "hitos")

    creados, actualizados, indicadores = _upsert_hitos(db, proyecto, data["hitos"])
    db.commit()
    return {
        "success": True,
        "message": "Matriz de hitos importada",
        "hitos_creados": creados,
        "hitos_actualizados": actualizados,
        "indicadores_creados": indicadores,
        "errores": data["errores"],
    }


@router.post("/informe-trimestral/{proyecto_id}")
def import_informe_trimestral(
    proyecto_id: int,
    trimestre: int = Query(..., ge=1, le=40),
    file: UploadFile = File(...),
    reemplazar: bool = Query(False, description="Borrar avances y gastos ya registrados para este trimestre"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Importar Informe Trimestral (hojas TRIM y FINANCIERO TRI)"""
    check_project_access(proyecto_id, current_user, db)
    data = _parse(file, ExcelImporter.import_informe_trimestral)
    _sin_datos(data, "avances_tecnicos", "gastos_trimestrales")

    avances_q = db.query(AvanceTrimestralTecnico).filter(
        AvanceTrimestralTecnico.proyecto_id == proyecto_id, AvanceTrimestralTecnico.trimestre == trimestre)
    gastos_q = db.query(Gasto).filter(
        Gasto.proyecto_id == proyecto_id, Gasto.trimestre == trimestre, Gasto.tipo_periodo == "trimestral")
    if (avances_q.first() or gastos_q.first()) and not reemplazar:
        _ya_existe(f"El trimestre {trimestre} ya tiene datos importados")
    if reemplazar:
        avances_q.delete(synchronize_session=False)
        gastos_q.delete(synchronize_session=False)

    for avance in data["avances_tecnicos"]:
        db.add(AvanceTrimestralTecnico(proyecto_id=proyecto_id, trimestre=trimestre, **avance))
    for gasto in data["gastos_trimestrales"]:
        db.add(Gasto(proyecto_id=proyecto_id, trimestre=trimestre, tipo_periodo="trimestral", **gasto))

    db.commit()
    return {
        "success": True,
        "message": f"Informe del trimestre {trimestre} importado",
        "avances_creados": len(data["avances_tecnicos"]),
        "gastos_creados": len(data["gastos_trimestrales"]),
        "errores": data["errores"],
    }


@router.post("/detectar-tipo")
def detectar_tipo_archivo(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    """Detectar el tipo de formato UNJBG según las hojas del Excel"""
    return {
        "tipo_detectado": _parse(file, ExcelImporter.detect_file_type),
        "nombre_archivo": file.filename,
    }
