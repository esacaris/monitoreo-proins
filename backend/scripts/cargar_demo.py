"""
Carga datos de demostración (inventados): 3 usuarios, 3 proyectos, Plan Operativo, compras en
distintas etapas, gastos, inventario y documentos.

    python -m scripts.cargar_demo

Las contraseñas de los usuarios de demostración se muestran al final. Si ya existe el proyecto
DEMO-2025-001 no se carga nada.
"""
import datetime as dt
import io
import secrets
import sys

import openpyxl
from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.db.session import SessionLocal
from app.main import app
from app.models.proyecto import Proyecto
from app.models.user import User

API = "/api/v1"


def plan_operativo_demo() -> bytes:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    mes = [f"mes {m:02d}" for m in range(1, 25)]
    MES = [f"MES {m:02d}" for m in range(1, 25)]

    ws = wb.create_sheet("anexo 5.1")
    for fila in [
        ["FORMATO DE PLAN OPERATIVO DEL PROYECTO"], [],
        ["Objetivo General del Proyecto de Investigacion:", None, None, "Evaluar la calidad del agua superficial mediante indicadores fisicoquímicos y biológicos"],
        ["Linea de investigación:", None, None, "Recursos hídricos y medio ambiente"],
        ["Laboratorio y/o Local de investigación:", None, None, "Laboratorio de Química Ambiental"],
        ["Facultad, Centro de investigacion y/o Instituto de investigación:", None, None, "Facultad de Ciencias"],
        ["Presupuesto del Proyecto:", None, "Nombre de la fuente", None, None, None, "Monto S/. "],
        [None, None, "FUENTE DE EJEMPLO", None, None, None, 258000],
    ]:
        ws.append(fila)

    ws = wb.create_sheet("5.2")
    ws.append([None, "PROGRAMACIÓN TÉCNICA POR ACTIVIDADES"])
    componentes = [
        ("ADECUACIÓN Y ADQUISICIONES", [("Adecuación del laboratorio", "Acta", [1, 2]), ("Adquisición de equipos", "Inventario", [4, 8]), ("Adquisición de reactivos", "Inventario", [4, 10, 16])]),
        ("MUESTREO Y ANÁLISIS", [("Muestreo en estaciones de control", "Informe", [3, 6, 9, 12, 15, 18]), ("Análisis fisicoquímico", "Informe", [4, 7, 10, 13, 16, 19]), ("Análisis de macroinvertebrados", "Informe", [5, 11, 17])]),
        ("MODELAMIENTO", [("Construcción del índice de calidad", "Informe", [14, 15, 16]), ("Validación del modelo", "Informe", [19, 20])]),
        ("DIFUSIÓN Y CIERRE", [("Informes trimestrales", "Informe", [3, 6, 9, 12, 15, 18, 21, 24]), ("Publicación de artículo", "Artículo", [22, 24]), ("Informe final", "Informe", [24])]),
    ]
    for i, (nombre, actividades) in enumerate(componentes, 1):
        ws.append([None, f"Componente {i}", nombre])
        ws.append([None, "Actividades", "Meta física", None, "Meses"])
        ws.append([None, None, "Unidad de medida", "Cantidad", *mes, "Indicadores"])
        for actividad, unidad, meses in actividades:
            ws.append([None, actividad, unidad, len(meses), *["X" if m in meses else None for m in range(1, 25)], f"{unidad} de {actividad.lower()}"])
        ws.append([])

    ws = wb.create_sheet("5.3")
    ws.append(["PROGRAMACION TÉCNICA POR HITOS"])
    ws.append([])
    ws.append(["Hitos", "Duración (meses)", "Fechas", None, None, None, None, "Indicadores y Resultados al Hito", None, "% Avance Fisico", "% Avance Financiero", "Total S/."])
    ws.append([None, None, "Inicio", "Fin", "Año", "Mes", "Día"])
    indicadores = [
        ["Acta de adecuación", "Inventario de equipos", "Primer informe de muestreo"],
        ["Informes de muestreo", "Resultados fisicoquímicos", "Informe trimestral"],
        ["Índice de calidad preliminar", "Informe de macroinvertebrados", "Informe trimestral"],
        ["Modelo validado", "Artículo publicado", "Informe final"],
    ]
    for h, lista in enumerate(indicadores):
        for j, texto in enumerate(lista):
            primero = j == 0
            ws.append([
                f"Hito {h + 1}" if primero else None, 6 if primero else None,
                f"MES {h * 6 + 1}" if primero else None, f"MES {h * 6 + 6}" if primero else None,
                None, None, None, j + 1, texto,
                [25, 30, 30, 15][h] if primero else None, [50, 20, 18, 12][h] if primero else None,
                [129000, 51600, 46440, 30960][h] if primero else None,
            ])
    ws.append(["TOTAL MESES", 24])

    ws = wb.create_sheet("5.4")
    ws.append([None, None, "PROGRAMACIÓN FINANCIERA POR RUBRO DE GASTO"])
    rubros = [
        ("SERVICIOS GENERALES", [("2.3. 2 4. 7 1", "MANTENIMIENTO DE EQUIPOS", {1: 5000, 12: 5000}), ("2.3. 2 2. 4 1", "PUBLICACIÓN DE ARTÍCULO", {22: 10000})]),
        ("EQUIPOS Y BIENES DURADEROS", [("2.6. 3 2. 2 1", "ESPECTROFOTÓMETRO UV-VIS", {4: 60000}), ("2.6. 3 2. 2 1", "MULTIPARÁMETRO DE CAMPO", {4: 25000}), ("2.6. 3 2. 2 1", "GPS DE PRECISIÓN", {8: 6000})]),
        ("MATERIALES E INSUMOS", [("2.3. 1 8. 2 1", "REACTIVOS PARA ANÁLISIS", {4: 20000, 10: 15000, 16: 15000}), ("2.3. 1 8. 2 1", "MATERIAL DE VIDRIO", {4: 8000})]),
        ("PASAJES Y VIATICOS", [("2.3. 2 1. 2 1", "VIÁTICOS PARA MUESTREO", {m: 2000 for m in (3, 6, 9, 12, 15, 18)})]),
        ("GASTOS DE GESTION", [("2.3. 2 9. 1 1", "ASISTENTE DE INVESTIGACIÓN", {m: 3500 for m in range(2, 24)})]),
    ]
    for i, (rubro, partidas) in enumerate(rubros, 1):
        ws.append([f"RUBRO DE GASTO Nº 0{i}: {rubro}"])
        ws.append(["CLASIFICADOR", "CODIGO", "DESCRIPCION", "UM", "CANT", "P.U", *MES, "PRESUPUESTO TOTAL"])
        for clasificador, descripcion, montos in partidas:
            ws.append([clasificador, "00.00.0000", descripcion, "und", 1, None, *[montos.get(m) for m in range(1, 25)], sum(montos.values())])
        ws.append([None, None, "TOTAL"])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def main() -> None:
    db = SessionLocal()
    try:
        if db.query(Proyecto).filter(Proyecto.codigo == "DEMO-2025-001").first():
            print("Los datos de demostración ya están cargados.")
            return
        admin = db.query(User).filter(User.is_superuser.is_(True)).first()
        if not admin:
            sys.exit("No hay administrador. Ejecute primero: python init_db.py")
        admin_id = admin.id
    finally:
        db.close()

    c = TestClient(app)

    def auth(user_id: int) -> dict:
        return {"Authorization": "Bearer " + create_access_token({"sub": str(user_id)})}

    def ok(r):
        if r.status_code >= 300:
            sys.exit(f"Error cargando la demostración ({r.request.method} {r.request.url.path}): {r.text}")
        return r.json() if r.content else None

    H = auth(admin_id)
    claves = {}

    def usuario(username, nombre, rol):
        claves[username] = secrets.token_urlsafe(8)
        return ok(c.post(f"{API}/auth/register", headers=H, json={
            "email": f"{username}@demo.unjbg.edu.pe", "username": username, "full_name": nombre,
            "password": claves[username], "role": rol}))

    u1 = usuario("demo_aflores", "Dra. Ana Flores (demo)", "usuario")
    u2 = usuario("demo_lmamani", "Dr. Luis Mamani (demo)", "usuario")
    usuario("demo_monitor", "Mg. Rosa Vargas (demo)", "monitor")

    def proyecto(codigo, titulo, facultad, inicio, fin, u):
        return ok(c.post(f"{API}/proyectos/", headers=H, json={
            "codigo": codigo, "titulo": titulo, "facultad": facultad, "fecha_inicio": inicio, "fecha_fin": fin,
            "equipo": [{"usuario_id": u["id"], "nombre": u["full_name"], "rol": "investigador_principal"}]}))

    p1 = proyecto("DEMO-2025-001", "Calidad del agua superficial mediante indicadores fisicoquímicos y biológicos", "Facultad de Ciencias", "2025-01-01", "2026-12-31", u1)
    p2 = proyecto("DEMO-2025-002", "Aprovechamiento de residuos agroindustriales para biofertilizantes", "Facultad de Ciencias Agropecuarias", "2025-04-01", "2027-03-31", u2)
    p3 = proyecto("DEMO-2024-007", "Sistema de monitoreo sísmico de bajo costo", "Facultad de Ingeniería", "2024-02-01", "2025-07-31", u2)
    ok(c.post(f"{API}/proyectos/{p1['id']}/equipo", headers=H, json={"usuario_id": u2["id"], "nombre": u2["full_name"], "rol": "co_investigador"}))
    ok(c.put(f"{API}/proyectos/{p3['id']}", headers=H, json={"estado": "finalizado"}))

    HA, HL = auth(u1["id"]), auth(u2["id"])
    ok(c.post(f"{API}/importacion/plan-operativo/{p1['id']}", headers=HA, files={"file": ("plan_operativo_demo.xlsx", plan_operativo_demo())}))
    hitos = ok(c.get(f"{API}/hitos/proyecto/{p1['id']}", headers=HA))
    for hito, avance in zip(hitos, [100, 65, 20, 0]):
        ok(c.put(f"{API}/hitos/{hito['id']}", headers=HA, json={"porcentaje_avance_fisico": avance, "estado": "cerrado" if avance == 100 else "en_curso"}))

    def compra(pid, tipo, descripcion, costo, fecha, etapas_aprobadas, headers, rechazo=None):
        sol = ok(c.post(f"{API}/compras/", headers=headers, json={"proyecto_id": pid, "tipo": tipo, "descripcion": descripcion, "costo_total": costo, "fecha_solicitud": fecha}))
        dia = dt.date.fromisoformat(fecha)
        for etapa in sol["seguimientos"][:etapas_aprobadas]:
            dia += dt.timedelta(days=[3, 6, 4, 8, 5][etapa["orden"] % 5])
            ok(c.put(f"{API}/compras/{sol['id']}/etapa/{etapa['oficina']}", headers=headers, json={"estado": "aprobado", "fecha": dia.isoformat()}))
        if rechazo:
            oficina = sol["seguimientos"][etapas_aprobadas]["oficina"]
            ok(c.put(f"{API}/compras/{sol['id']}/etapa/{oficina}", headers=headers, json={"estado": "rechazado", "observaciones": rechazo}))

    compra(p1["id"], "bien", "Espectrofotómetro UV-VIS", 60000, "2025-03-03", 11, HA)
    compra(p1["id"], "bien", "Multiparámetro de campo", 25000, "2025-03-10", 6, HA)
    compra(p1["id"], "bien", "Reactivos para análisis (lote 2)", 15000, "2025-09-15", 1, HA, rechazo="Falta la cotización de tres proveedores")
    compra(p1["id"], "servicio", "Mantenimiento preventivo de equipos", 5000, "2025-10-01", 3, HA)
    compra(p2["id"], "bien", "Biorreactor de 20 L", 38000, "2025-06-02", 4, HL)

    for partida, descripcion, orden, fecha, importe, trimestre, fase in [
        ("2.6.3.2.2.1", "Espectrofotómetro UV-VIS", "OC-0142", "2025-05-20", 59800, 1, "pagado"),
        ("2.3.1.8.2.1", "Reactivos para análisis (lote 1)", "OC-0108", "2025-04-12", 19650, 1, "pagado"),
        ("2.3.1.8.2.1", "Material de vidrio", "OC-0110", "2025-04-15", 7820, 1, "pagado"),
        ("2.3.2.1.2.1", "Viáticos de muestreo — campaña 1", "OS-0201", "2025-03-28", 2000, 1, "pagado"),
        ("2.3.2.9.1.1", "Asistente de investigación (feb–jun)", "OS-0150", "2025-06-30", 17500, 2, "devengado"),
    ]:
        ok(c.post(f"{API}/gastos/", headers=HA, json={
            "proyecto_id": p1["id"], "partida_presupuestal": partida, "descripcion_gasto": descripcion, "num_os_oc": orden,
            "fecha_os_oc": fecha, "importe_total": importe, "trimestre": trimestre, "fase": fase, "tipo_periodo": "trimestral"}))

    ok(c.post(f"{API}/inventarios/materiales", headers=HA, json={"proyecto_id": p1["id"], "fecha_ingreso": "2025-06-02", "descripcion": "Espectrofotómetro UV-VIS", "cantidad": 1, "evaluacion": "C", "responsable": u1["full_name"]}))
    ok(c.post(f"{API}/inventarios/insumos", headers=HA, json={"proyecto_id": p1["id"], "fecha_ingreso": "2025-04-18", "descripcion": "Ácido nítrico p.a. 2.5 L", "cantidad": 4, "evaluacion": "C", "responsable": u1["full_name"]}))
    for tipo, titulo, numero in [("oficio", "Solicitud de adquisición de espectrofotómetro", "OF-012-2025"), ("informe_tecnico", "Informe técnico del hito 1", "IT-01")]:
        ok(c.post(f"{API}/documentos/upload", headers=HA, data={"proyecto_id": p1["id"], "tipo": tipo, "titulo": titulo, "numero_documento": numero},
                  files={"file": (f"{numero}.pdf", b"%PDF-1.4 documento de demostracion", "application/pdf")}))

    print("Datos de demostración cargados. Usuarios de prueba:")
    for username, clave in claves.items():
        print(f"  {username:14} contraseña: {clave}")


if __name__ == "__main__":
    main()
