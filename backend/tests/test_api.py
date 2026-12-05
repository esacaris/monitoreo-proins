import io
import os

import openpyxl

from tests.conftest import API


def test_registro_requiere_monitor(client, investigador):
    nuevo = {"email": "x@unjbg.edu.pe", "username": "intruso", "password": "contraseña1", "role": "monitor"}
    assert client.post(f"{API}/auth/register", json=nuevo).status_code == 401
    assert client.post(f"{API}/auth/register", json=nuevo, headers=investigador).status_code == 403


def test_monitor_crea_usuario_con_rol_valido(client, admin):
    r = client.post(f"{API}/auth/register", headers=admin, json={
        "email": "co@unjbg.edu.pe", "username": "coinvestigador", "password": "corta", "role": "usuario"})
    assert r.status_code == 422
    r = client.post(f"{API}/auth/register", headers=admin, json={
        "email": "co@unjbg.edu.pe", "username": "coinvestigador", "password": "suficiente1", "role": "jefe"})
    assert r.status_code == 422
    r = client.post(f"{API}/auth/register", headers=admin, json={
        "email": "co@unjbg.edu.pe", "username": "coinvestigador", "password": "suficiente1", "role": "usuario"})
    assert r.status_code == 201


def test_investigador_ve_el_proyecto_que_crea(client, investigador, proyecto):
    assert client.get(f"{API}/proyectos/{proyecto['id']}", headers=investigador).status_code == 200
    ids = [p["id"] for p in client.get(f"{API}/proyectos/", headers=investigador).json()]
    assert proyecto["id"] in ids
    assert proyecto["equipo"][0]["rol"] == "investigador_principal"


def test_investigador_no_puede_borrar_proyectos(client, investigador, proyecto):
    assert client.delete(f"{API}/proyectos/{proyecto['id']}", headers=investigador).status_code == 403


def test_resumen_calcula_ejecucion(client, investigador, proyecto):
    pid = proyecto["id"]
    client.post(f"{API}/gastos/programacion", headers=investigador, json={
        "proyecto_id": pid, "denominacion_gasto": "Reactivos", "mes": 1, "monto_programado": 1000})
    client.post(f"{API}/gastos/", headers=investigador, json={
        "proyecto_id": pid, "descripcion_gasto": "Compra reactivos", "importe_total": 250})
    r = client.get(f"{API}/proyectos/{pid}/resumen", headers=investigador).json()
    assert r["presupuesto_programado"] == 1000
    assert r["monto_ejecutado"] == 250
    assert r["porcentaje_ejecucion"] == 25.0


def _nueva_compra(client, headers, pid, tipo="bien"):
    r = client.post(f"{API}/compras/", headers=headers, json={
        "proyecto_id": pid, "tipo": tipo, "descripcion": "Espectrómetro", "fecha_solicitud": "2024-03-01"})
    assert r.status_code == 201, r.text
    return r.json()


def test_compras_respetan_el_orden_de_etapas(client, investigador, proyecto):
    sol = _nueva_compra(client, investigador, proyecto["id"])
    assert len(sol["seguimientos"]) == 11
    assert sol["etapa_actual"] == "emision_oficio"

    r = client.put(f"{API}/compras/{sol['id']}/etapa/conformidad", headers=investigador, json={"estado": "aprobado"})
    assert r.status_code == 400

    r = client.put(f"{API}/compras/{sol['id']}/etapa/igi", headers=investigador, json={"estado": "cualquier_cosa"})
    assert r.status_code == 422

    r = client.put(f"{API}/compras/{sol['id']}/etapa/emision_oficio", headers=investigador,
                   json={"estado": "aprobado", "fecha": "2024-03-05"})
    assert r.status_code == 200
    data = r.json()
    assert data["etapa_actual"] == "igi"
    assert data["seguimientos"][0]["dias_transcurridos"] == 4
    assert data["seguimientos"][1]["estado"] == "en_revision"

    assert client.get(f"{API}/compras/proyecto/{proyecto['id']}", headers=investigador).status_code == 200


def test_compra_rechazada_y_reabierta(client, investigador, proyecto):
    sol = _nueva_compra(client, investigador, proyecto["id"], tipo="servicio")
    url = f"{API}/compras/{sol['id']}/etapa/emision_oficio"
    assert client.put(url, headers=investigador, json={"estado": "rechazado", "observaciones": "Falta firma"}).json()["estado"] == "rechazada"
    assert client.put(url, headers=investigador, json={"estado": "en_revision"}).json()["estado"] == "en_tramite"


def test_compra_completa_las_11_etapas(client, investigador, proyecto):
    sol = _nueva_compra(client, investigador, proyecto["id"])
    for seg in sol["seguimientos"]:
        r = client.put(f"{API}/compras/{sol['id']}/etapa/{seg['oficina']}", headers=investigador, json={"estado": "aprobado"})
        assert r.status_code == 200, r.text
    final = r.json()
    assert final["estado"] == "completada"
    assert final["etapa_actual"] is None
    assert final["fecha_recepcion_almacen"] is not None


def test_documentos_requieren_sesion_y_nombre_seguro(client, investigador, proyecto):
    r = client.post(f"{API}/documentos/upload", headers=investigador,
                    data={"proyecto_id": proyecto["id"], "tipo": "oficio", "titulo": "Oficio 1"},
                    files={"file": ("../../evil.txt", b"contenido", "text/plain")})
    assert r.status_code == 201, r.text
    doc = r.json()
    assert doc["archivo_nombre"] == "evil.txt"
    assert ".." not in doc["archivo_url"]
    assert os.path.dirname(os.path.realpath(doc["archivo_url"])) == os.path.realpath(
        os.path.join(os.environ["UPLOAD_DIR"], proyecto["codigo"], "Oficios"))

    assert client.get(f"/uploads/{proyecto['id']}/x").status_code == 404
    assert client.get(f"{API}/documentos/{doc['id']}/descargar").status_code == 401
    r = client.get(f"{API}/documentos/{doc['id']}/descargar", headers=investigador)
    assert r.status_code == 200 and r.content == b"contenido"


def test_documento_de_otro_proyecto_no_accesible(client, admin, investigador):
    r = client.post(f"{API}/proyectos/", headers=admin, json={
        "codigo": "AJENO-1", "titulo": "Ajeno", "fecha_inicio": "2024-01-01", "fecha_fin": "2024-12-31"})
    pid = r.json()["id"]
    r = client.post(f"{API}/documentos/upload", headers=admin,
                    data={"proyecto_id": pid, "tipo": "otro", "titulo": "Privado"},
                    files={"file": ("p.pdf", b"%PDF", "application/pdf")})
    assert client.get(f"{API}/documentos/{r.json()['id']}/descargar", headers=investigador).status_code == 403


def _excel_matriz_hitos() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "3.1"
    ws.append(["PROGRAMACIÓN DE CUMPLIMIENTO DE INDICADORES"])
    ws.append([])
    ws.append(["HITO", "Duración (meses)", "Fecha inicio", "Fecha fin", "N° de indicador",
               "Indicador y resultados al hito", "Cantidad a presentar", "Total S/"])
    ws.append([1, 6, "01/01/2024", "30/06/2024", "1.1", "Revisión bibliográfica", 1, 5000])
    ws.append([None, None, None, None, "1.2", "Diseño experimental", 1, 3000])
    ws.append(["Hito 2", 6, "01/07/2024", "31/12/2024", "2.1", "Trabajo de campo", 2, 12000])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_importar_matriz_hitos_no_duplica(client, investigador, proyecto):
    url = f"{API}/importacion/matriz-hitos/{proyecto['id']}"
    archivo = {"file": ("matriz.xlsx", _excel_matriz_hitos(),
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
    r = client.post(url, headers=investigador, files=archivo)
    assert r.status_code == 200, r.text
    assert r.json()["hitos_creados"] == 2 and r.json()["indicadores_creados"] == 3

    r = client.post(url, headers=investigador, files=archivo)
    assert r.json()["hitos_creados"] == 0 and r.json()["hitos_actualizados"] == 2
    hitos = client.get(f"{API}/hitos/proyecto/{proyecto['id']}", headers=investigador).json()
    assert len(hitos) == 2
    assert hitos[0]["fecha_inicio"] == "2024-01-01"


def test_importar_rechaza_archivos_que_no_son_excel(client, investigador, proyecto):
    r = client.post(f"{API}/importacion/matriz-hitos/{proyecto['id']}", headers=investigador,
                    files={"file": ("malo.exe", b"MZ", "application/octet-stream")})
    assert r.status_code == 400


XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _xlsx(hojas: dict) -> bytes:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for nombre, filas in hojas.items():
        ws = wb.create_sheet(nombre)
        for fila in filas:
            ws.append(fila)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _plan_operativo_unjbg() -> bytes:
    """Réplica reducida del formato oficial: títulos, bloques por componente, meses «mes 01» y rubros."""
    meses = [f"mes {m:02d}" for m in range(1, 7)]
    MESES = [f"MES {m:02d}" for m in range(1, 7)]
    return _xlsx({
        "anexo 5.1": [
            ["FORMATO DE PLAN OPERATIVO DEL PROYECTO"], [],
            ["Objetivo General del Proyecto de Investigacion:", None, None, "Objetivo general de ejemplo"],
            ["Facultad, Centro de investigacion y/o Instituto de investigación:", None, None, "Facultad de Ejemplo"],
            ["Presupuesto del Proyecto:", None, "Nombre de la fuente", None, None, None, "Monto S/. "],
            [None, None, "FUENTE DE EJEMPLO", None, None, None, 4000],
        ],
        "5.2": [
            [None, "PROGRAMACIÓN TÉCNICA POR ACTIVIDADES"],
            [None, "Componente 1", "COMPONENTE DE EJEMPLO"],
            [None, "Actividades", "Meta física", None, "Meses"],
            [None, None, "Unidad de medida", "Cantidad", *meses, "Indicadores"],
            [None, "Actividad A", "Acta", 1, "X", None, None, None, None, None, "Verificación A"],
            [None, "Actividad B", "Inventario", 2, None, None, None, None, None, "X", "Verificación B"],
            [], [None, None, "Firma"],
            [None, "Componente 1", "CIERRE DE EJEMPLO"],
            [None, "Actividades", "Meta física", None, "Meses"],
            [None, None, "Unidad de medida", "Cantidad", *meses],
            [None, "Actividad C", "Informe", 1, None, None, None, None, None, "x"],
        ],
        "5.3": [
            ["PROGRAMACION TÉCNICA POR HITOS"], [],
            ["Hitos", "Duración (meses)", "Fechas", None, None, None, None, "Indicadores y Resultados al Hito", None, "% Avance Fisico", "% \nAvance Financiero", "Total S/."],
            [None, None, "Inicio", "Fin", "Año", "Mes", "Día"],
            ["Hito 1", 3, "MES 1", "MES 3", None, None, None, 1, "Indicador 1", 40, 75, 3000],
            [None, None, None, None, None, None, None, 2, "Indicador 2"],
            ["Hito 2", 3, "MES 4", "MES 6", None, None, None, 1, "Indicador 3", 60, 25, 1000],
            ["TOTAL MESES", 6],
        ],
        "5.4": [
            [None, None, "PROGRAMACIÓN FINANCIERA POR RUBRO DE GASTO"],
            ["RUBRO DE GASTO Nº 01: SERVICIOS GENERALES"],
            ["CLASIFICADOR", "CODIGO", "DESCRIPCION", "UM", "CANT", "P.U", *MESES, "PRESUPUESTO TOTAL"],
            ["2.3. 9 9. 9 1\t", "00.00.0001", "SERVICIO DE EJEMPLO", "servicio", 2, 500, 500, None, None, None, None, 500, 1000],
            [None, None, "TOTAL", None, None, None, 500, 0, 0, 0, 0, 500, 1000],
            [None, None, "RUBRO DE GASTO Nº 02: EQUIPOS Y BIENES DURADEROS"],
            ["CLASIFICADOR", "CODIGO", "DESCRIPCION", "UM", "CANT", "P.U", *MESES, "PRESUPUESTO TOTAL"],
            ["2.6. 9 9. 9 1", "00.00.0002", "EQUIPO DE EJEMPLO", "Und", 1, 2500, 2500, None, None, None, None, None, 2500],
            [None, None, None, None, None, None, None, None, None, None, None, None, "Firma"],
            ["2.6. 9 9. 9 2", "00.00.0003", "MUEBLE DE EJEMPLO", "Und", 1, 500, None, 500, None, None, None, None, 500],
            [None, None, "TOTAL", None, None, None, 2500, 500, 0, 0, 0, 0, 3000],
            [None, None, "RESUMEN", None, None, None, *MESES],
            [None, None, "TOTAL POR MES", None, None, None, 3000, 500, 0, 0, 0, 500],
        ],
    })


def test_importar_plan_operativo_formato_unjbg(client, investigador, proyecto):
    pid = proyecto["id"]
    url = f"{API}/importacion/plan-operativo/{pid}"
    archivo = {"file": ("plan.xlsx", _plan_operativo_unjbg(), XLSX)}
    r = client.post(url, headers=investigador, files=archivo)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["errores"] == []
    assert data["actividades_creadas"] == 3
    assert data["hitos_creados"] == 2 and data["indicadores_creados"] == 3
    assert data["partidas_presupuestales"] == 3
    assert data["presupuesto_programado"] == 4000

    actividades = client.get(f"{API}/actividades/proyecto/{pid}", headers=investigador).json()
    por_nombre = {a["descripcion"]: a for a in actividades}
    assert [m["mes"] for m in por_nombre["Actividad B"]["meses"]] == [6]
    assert por_nombre["Actividad A"]["medio_verificacion"] == "Verificación A"
    assert por_nombre["Actividad C"]["componente"] == 2

    hitos = client.get(f"{API}/hitos/proyecto/{pid}", headers=investigador).json()
    assert [(h["mes_inicio"], h["mes_fin"]) for h in hitos] == [(1, 3), (4, 6)]
    assert hitos[0]["fecha_inicio"] == "2024-01-01" and hitos[0]["fecha_fin"] == "2024-03-31"
    assert hitos[1]["peso_fisico"] == 60 and hitos[1]["presupuesto"] == 1000
    assert hitos[0]["porcentaje_avance_fisico"] == 0

    prog = client.get(f"{API}/gastos/programacion/{pid}", headers=investigador).json()
    assert {p["rubro"] for p in prog} == {"SERVICIOS GENERALES", "EQUIPOS Y BIENES DURADEROS"}
    assert client.get(f"{API}/proyectos/{pid}", headers=investigador).json()["facultad"] == "Facultad de Ejemplo"

    assert client.post(url, headers=investigador, files=archivo).status_code == 409
    r = client.post(url, headers=investigador, params={"reemplazar": "true"}, files=archivo)
    assert r.status_code == 200 and r.json()["hitos_actualizados"] == 2
    assert len(client.get(f"{API}/actividades/proyecto/{pid}", headers=investigador).json()) == 3


def test_plan_operativo_avisa_si_no_cuadra_el_presupuesto():
    import tempfile
    from app.services.excel_importer import ExcelImporter
    contenido = _plan_operativo_unjbg()
    with tempfile.NamedTemporaryFile(suffix=".xlsx") as f:
        wb = openpyxl.load_workbook(io.BytesIO(contenido))
        wb["anexo 5.1"]["G6"] = 5000
        wb.save(f.name)
        r = ExcelImporter.import_plan_operativo(f.name)
    assert any("suma S/ 4,000.00" in e for e in r["errores"])


def test_importar_informe_trimestral(client, investigador, proyecto):
    archivo = _xlsx({
        "TRIM (1)": [["Nivel", "Indicador", "Actividad", "Meta del trimestre", "Valor alcanzado", "% de avance"],
                     ["actividad", "Informes", "Muestreo", 2, 1, "50%"]],
        "FINANCIERO TRI": [["Partida presupuestal", "Descripción y/o objeto del gasto", "N° O/S – O/C", "Importe total"],
                           ["2.3.1", "Compra de reactivos", "OC-12", "S/ 1,250.50"]],
    })
    r = client.post(f"{API}/importacion/informe-trimestral/{proyecto['id']}", headers=investigador,
                    params={"trimestre": 1}, files={"file": ("trim.xlsx", archivo, XLSX)})
    assert r.status_code == 200, r.text
    assert r.json()["avances_creados"] == 1 and r.json()["gastos_creados"] == 1
    gastos = client.get(f"{API}/gastos/proyecto/{proyecto['id']}", headers=investigador).json()
    assert gastos[0]["importe_total"] == 1250.5 and gastos[0]["trimestre"] == 1
    avances = client.get(f"{API}/informes/trimestral/{proyecto['id']}", headers=investigador).json()
    assert avances[0]["porcentaje_avance"] == 50


def test_cargar_demo(client, admin):
    from scripts import cargar_demo
    cargar_demo.main()
    proyectos = client.get(f"{API}/proyectos/estadisticas", headers=admin).json()["proyectos"]
    demo = next(p for p in proyectos if p["codigo"] == "DEMO-2025-001")
    assert demo["total_hitos"] == 4 and demo["compras_en_tramite"] == 2 and demo["presupuesto_programado"] == 258000
    cargar_demo.main()
    assert sum(p["codigo"] == "DEMO-2025-001" for p in client.get(f"{API}/proyectos/", headers=admin).json()) == 1
