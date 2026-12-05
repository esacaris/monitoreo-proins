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
        os.path.join(os.environ["UPLOAD_DIR"], str(proyecto["id"])))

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


def test_importar_plan_operativo_y_reemplazar(client, investigador, proyecto):
    archivo = _xlsx({
        "anexo 5.1": [["Facultad", "Ingeniería"], ["Objetivo general", "Desarrollar materiales"]],
        "5.2": [["PROGRAMACIÓN TÉCNICA"], ["Componente", "Actividad", "Unidad de medida", "Cantidad", "Mes 1", "Mes 2", "Mes 3"],
                [1, "Revisión bibliográfica", "informe", 1, "x", "x", None]],
        "5.3": [["Clasificador", "Código", "Denominación del gasto", "MES 1", "MES 2"],
                ["2.3.1", "01", "Reactivos", 1000, 500]],
    })
    url = f"{API}/importacion/plan-operativo/{proyecto['id']}"
    r = client.post(url, headers=investigador, files={"file": ("plan.xlsx", archivo, XLSX)})
    assert r.status_code == 200, r.text
    assert r.json()["actividades_creadas"] == 1
    assert r.json()["programacion_financiera_creada"] == 2

    actividades = client.get(f"{API}/actividades/proyecto/{proyecto['id']}", headers=investigador).json()
    assert [m["mes"] for m in actividades[0]["meses"]] == [1, 2]
    assert client.get(f"{API}/proyectos/{proyecto['id']}", headers=investigador).json()["facultad"] == "Ingeniería"
    assert client.get(f"{API}/proyectos/{proyecto['id']}/resumen", headers=investigador).json()["presupuesto_programado"] == 1500

    assert client.post(url, headers=investigador, files={"file": ("plan.xlsx", archivo, XLSX)}).status_code == 409
    r = client.post(url, headers=investigador, params={"reemplazar": "true"}, files={"file": ("plan.xlsx", archivo, XLSX)})
    assert r.status_code == 200
    assert len(client.get(f"{API}/actividades/proyecto/{proyecto['id']}", headers=investigador).json()) == 1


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
