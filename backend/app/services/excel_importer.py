"""
Servicio de importación de archivos Excel de la UNJBG.

Los formatos reales suelen tener títulos y celdas combinadas antes de la tabla, por eso
cada hoja se lee sin encabezado y se busca la fila que contiene la columna clave.
Los nombres de hojas y columnas se comparan normalizados (sin tildes, mayúsculas ni
espacios extra), de modo que "Duración (meses)" y "DURACION (MESES)" coinciden.
"""
import re
import unicodedata
from datetime import date, datetime
from typing import Any, Dict, List, Optional

import openpyxl
import pandas as pd

HEADER_SEARCH_ROWS = 30


def normalize(text: Any) -> str:
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9%/()]+", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


class SheetTable:
    """Filas de una tabla Excel con acceso por nombre de columna normalizado."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def rows(self):
        for _, row in self.df.iterrows():
            yield Row(row)


class Row:
    def __init__(self, row: pd.Series):
        self.row = row

    def get(self, *names: str) -> Any:
        for name in names:
            key = normalize(name)
            if key in self.row.index:
                value = self.row[key]
                if isinstance(value, pd.Series):
                    value = value.iloc[0]
                if pd.notna(value) and str(value).strip() != "":
                    return value
        return None

    def text(self, *names: str) -> Optional[str]:
        value = self.get(*names)
        return str(value).strip() if value is not None else None

    def number(self, *names: str) -> Optional[float]:
        value = self.get(*names)
        if value is None:
            return None
        if isinstance(value, str):
            value = value.replace("S/", "").replace(",", "").replace("%", "").strip()
        try:
            return float(value)
        except (TypeError, ValueError):
            match = re.search(r"-?\d+(\.\d+)?", str(value))
            return float(match.group()) if match else None

    def integer(self, *names: str) -> Optional[int]:
        value = self.number(*names)
        return int(round(value)) if value is not None else None


class ExcelImporter:
    """Importador de archivos Excel de UNJBG"""

    @staticmethod
    def sheet_names(file_path: str) -> List[str]:
        wb = openpyxl.load_workbook(file_path, read_only=True)
        try:
            return list(wb.sheetnames)
        finally:
            wb.close()

    @staticmethod
    def find_sheet(file_path: str, *candidates: str) -> Optional[str]:
        names = ExcelImporter.sheet_names(file_path)
        by_norm = {normalize(n): n for n in names}
        for cand in candidates:
            if normalize(cand) in by_norm:
                return by_norm[normalize(cand)]
        for cand in candidates:
            for norm, real in by_norm.items():
                if normalize(cand) in norm:
                    return real
        return None

    @staticmethod
    def read_table(file_path: str, sheet: str, key_column: str) -> SheetTable:
        """Lee la hoja usando como encabezado la primera fila que contiene `key_column`."""
        raw = pd.read_excel(file_path, sheet_name=sheet, header=None)
        key = normalize(key_column)
        for idx in range(min(HEADER_SEARCH_ROWS, len(raw))):
            cells = [normalize(v) if pd.notna(v) else "" for v in raw.iloc[idx]]
            if key in cells:
                df = raw.iloc[idx + 1:].copy()
                df.columns = [c or f"col_{i}" for i, c in enumerate(cells)]
                return SheetTable(df.dropna(how="all"))
        raise ValueError(f"No se encontró la columna '{key_column}' en la hoja '{sheet}'")

    @staticmethod
    def detect_file_type(file_path: str) -> str:
        names = [normalize(s) for s in ExcelImporter.sheet_names(file_path)]
        if any(n in ("anexo 5 1", "5 2", "5 3") for n in names):
            return "plan_operativo"
        if "3 1" in names or any("programacion de cumplimiento" in n for n in names):
            return "matriz_hitos"
        if any(n.startswith("trim") or n.startswith("financiero tri") for n in names):
            return "informe_trimestral"
        return "desconocido"

    @staticmethod
    def import_plan_operativo(file_path: str) -> Dict[str, Any]:
        """Formato de Plan Operativo de la UNJBG.

        - anexo 5.1: información general del proyecto (etiqueta a la izquierda, valor a la derecha).
        - 5.2: programación técnica por actividades, en bloques «Componente N» con columnas «mes 01…».
        - 5.3: programación técnica por hitos (meses de inicio/fin, pesos, monto e indicadores).
        - 5.4: programación financiera por rubro de gasto, con montos por mes.
        """
        result = {
            "datos_generales": {}, "actividades": [], "hitos": [],
            "programacion_financiera": [], "presupuesto_declarado": None, "errores": [],
        }
        wb = openpyxl.load_workbook(file_path, data_only=True, read_only=True)
        try:
            hojas = {normalize(ws.title): ws for ws in wb.worksheets}

            def hoja(*nombres: str):
                for n in nombres:
                    if normalize(n) in hojas:
                        return hojas[normalize(n)]
                return None

            partes = [
                (("anexo 5.1", "5.1"), "información general", ExcelImporter._plan_datos_generales),
                (("5.2",), "actividades", ExcelImporter._plan_actividades),
                (("5.3",), "hitos", ExcelImporter._plan_hitos),
                (("5.4",), "programación financiera", ExcelImporter._plan_financiera),
            ]
            for nombres, descripcion, parser in partes:
                ws = hoja(*nombres)
                if ws is None:
                    result["errores"].append(f"No se encontró la hoja '{nombres[0]}' ({descripcion})")
                    continue
                try:
                    parser(_rows(ws), result)
                except Exception as e:
                    result["errores"].append(f"Hoja {ws.title}: {e}")
        finally:
            wb.close()

        total = sum(m["monto"] for p in result["programacion_financiera"] for m in p["presupuesto_mensual"])
        declarado = result["presupuesto_declarado"]
        if declarado and result["programacion_financiera"] and abs(total - declarado) > 1:
            result["errores"].append(
                f"La programación financiera suma S/ {total:,.2f} pero el presupuesto declarado es S/ {declarado:,.2f}"
            )
        return result

    @staticmethod
    def _plan_datos_generales(rows: List[list], result: Dict[str, Any]) -> None:
        etiquetas = {
            "objetivo_general": "objetivo general",
            "linea_investigacion": "linea de investigacion",
            "laboratorio": "laboratorio",
            "facultad": "facultad",
        }
        datos = {}
        for campo, etiqueta in etiquetas.items():
            for row in rows:
                idx = next((i for i, v in enumerate(row) if v is not None and normalize(v).startswith(etiqueta)), None)
                if idx is not None:
                    datos[campo] = next((_text(v) for v in row[idx + 1:] if _text(v)), None)
                    break
        result["datos_generales"] = datos

        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                if v is not None and normalize(v).startswith("monto s/"):
                    for siguiente in rows[r + 1:r + 6]:
                        monto = _number(siguiente[c]) if c < len(siguiente) else None
                        if monto:
                            result["presupuesto_declarado"] = monto
                            return

    @staticmethod
    def _plan_actividades(rows: List[list], result: Dict[str, Any]) -> None:
        componente = 0
        col_actividad = None
        cols = None
        for row in rows:
            norm = [normalize(v) if v is not None else "" for v in row]
            if any(re.match(r"^componente\s*\d+", c) for c in norm):
                componente += 1
                cols = None
                continue
            if "actividades" in norm:
                col_actividad = norm.index("actividades")
                continue
            meses = _columnas_mes(norm)
            if len(meses) >= 3:
                cols = {
                    "meses": meses,
                    "unidad": norm.index("unidad de medida") if "unidad de medida" in norm else None,
                    "cantidad": norm.index("cantidad") if "cantidad" in norm else None,
                    "verificacion": max(meses) + 1,
                }
                if col_actividad is None and cols["unidad"]:
                    col_actividad = cols["unidad"] - 1
                continue
            if cols is None or col_actividad is None:
                continue

            descripcion = _text(_cell(row, col_actividad))
            programados = [mes for idx, mes in cols["meses"].items() if _text(_cell(row, idx))]
            cantidad = _number(_cell(row, cols["cantidad"]))
            if not descripcion or (not programados and cantidad is None):
                continue
            result["actividades"].append({
                "componente": componente or None,
                "descripcion": descripcion,
                "unidad_medida": _text(_cell(row, cols["unidad"])),
                "cantidad_meta": int(cantidad) if cantidad is not None else None,
                "medio_verificacion": _text(_cell(row, cols["verificacion"])),
                "meses": [{"mes": m, "programado": True} for m in sorted(programados)],
            })

    @staticmethod
    def _plan_hitos(rows: List[list], result: Dict[str, Any]) -> None:
        cols = None
        hito = None
        for r, row in enumerate(rows):
            norm = [normalize(v) if v is not None else "" for v in row]
            if cols is None:
                if "hitos" in norm and any(c.startswith("indicadores y resultados") for c in norm):
                    sub = [normalize(v) if v is not None else "" for v in rows[r + 1]] if r + 1 < len(rows) else []
                    ind = next(i for i, c in enumerate(norm) if c.startswith("indicadores y resultados"))
                    cols = {
                        "hito": norm.index("hitos"),
                        "duracion": next((i for i, c in enumerate(norm) if c.startswith("duracion")), None),
                        "inicio": sub.index("inicio") if "inicio" in sub else None,
                        "fin": sub.index("fin") if "fin" in sub else None,
                        "ind_num": ind,
                        "ind_texto": ind + 1,
                        "fisico": next((i for i, c in enumerate(norm) if "avance fisico" in c), None),
                        "financiero": next((i for i, c in enumerate(norm) if "avance financiero" in c), None),
                        "total": next((i for i, c in enumerate(norm) if c.startswith("total")), None),
                    }
                continue

            etiqueta = norm[cols["hito"]] if cols["hito"] < len(norm) else ""
            if etiqueta.startswith("total"):
                break
            numero = re.match(r"^hito\s*(\d+)", etiqueta)
            if numero:
                hito = {
                    "numero_hito": int(numero.group(1)),
                    "duracion_meses": _int(_cell(row, cols["duracion"])),
                    "mes_inicio": _mes(_cell(row, cols["inicio"])),
                    "mes_fin": _mes(_cell(row, cols["fin"])),
                    "peso_fisico": _number(_cell(row, cols["fisico"])),
                    "peso_financiero": _number(_cell(row, cols["financiero"])),
                    "presupuesto": _number(_cell(row, cols["total"])),
                    "indicadores": [],
                }
                result["hitos"].append(hito)
            texto = _text(_cell(row, cols["ind_texto"]))
            if hito and texto:
                hito["indicadores"].append({
                    "n_indicador": _text(_cell(row, cols["ind_num"])),
                    "descripcion_indicador": texto,
                })

    @staticmethod
    def _plan_financiera(rows: List[list], result: Dict[str, Any]) -> None:
        rubro = None
        cols = None
        for row in rows:
            norm = [normalize(v) if v is not None else "" for v in row]
            titulo_rubro = next((_text(v) for v, c in zip(row, norm) if c.startswith("rubro de gasto")), None)
            if titulo_rubro:
                rubro = titulo_rubro.split(":", 1)[-1].strip() or titulo_rubro
                continue
            meses = _columnas_mes(norm)
            if "clasificador" in norm and len(meses) >= 3:
                cols = {
                    "clasificador": norm.index("clasificador"),
                    "codigo": norm.index("codigo") if "codigo" in norm else None,
                    "descripcion": norm.index("descripcion") if "descripcion" in norm else norm.index("clasificador") + 2,
                    "meses": meses,
                }
                continue
            if cols is None:
                continue
            descripcion = _text(_cell(row, cols["descripcion"]))
            if not descripcion:
                continue
            if normalize(descripcion) == "resumen":
                break
            if normalize(descripcion).startswith("total"):
                continue
            mensual = [
                {"mes": mes, "monto": monto}
                for idx, mes in sorted(cols["meses"].items(), key=lambda x: x[1])
                if (monto := _number(_cell(row, idx))) and monto > 0
            ]
            if not mensual:
                continue
            result["programacion_financiera"].append({
                "rubro": rubro,
                "clasificador": _codigo(_cell(row, cols["clasificador"])),
                "codigo": _codigo(_cell(row, cols["codigo"])),
                "denominacion_gasto": descripcion,
                "presupuesto_mensual": mensual,
            })

    @staticmethod
    def import_matriz_hitos(file_path: str) -> Dict[str, Any]:
        """Hoja 3.1: Programación de cumplimiento de indicadores de hitos"""
        result = {"hitos": [], "errores": []}
        sheet = ExcelImporter.find_sheet(file_path, "3.1", "programacion de cumplimiento")
        if not sheet:
            result["errores"].append("No se encontró la hoja '3.1' (matriz de hitos)")
            return result

        try:
            hito_actual = None
            for row in ExcelImporter.read_table(file_path, sheet, "Hito").rows():
                numero = row.integer("Hito")
                if numero is not None:
                    hito_actual = {
                        "numero_hito": numero,
                        "duracion_meses": row.integer("Duración (meses)", "Duración"),
                        "fecha_inicio": ExcelImporter._parse_date(row.get("Fecha inicio", "Fecha de inicio")),
                        "fecha_fin": ExcelImporter._parse_date(row.get("Fecha fin", "Fecha de fin")),
                        "indicadores": [],
                    }
                    result["hitos"].append(hito_actual)

                descripcion = row.text("Indicador y resultados al hito", "Indicador")
                if hito_actual and descripcion:
                    hito_actual["indicadores"].append({
                        "n_indicador": row.text("N° de indicador", "N de indicador"),
                        "descripcion_indicador": descripcion,
                        "cantidad_a_presentar": row.integer("Cantidad a presentar"),
                        "medio_verificacion": row.text("Medios de verificación"),
                        "porcentaje_avance_fisico": row.number("% avance físico") or 0.0,
                        "presupuesto_total": row.number("Total S/", "Total") or 0.0,
                    })
        except Exception as e:
            result["errores"].append(f"Hoja {sheet}: {e}")

        return result

    @staticmethod
    def import_informe_trimestral(file_path: str) -> Dict[str, Any]:
        """Hojas: TRIM (n) para avance técnico y FINANCIERO TRI (n) para gastos"""
        result = {"avances_tecnicos": [], "gastos_trimestrales": [], "errores": []}
        names = ExcelImporter.sheet_names(file_path)
        trim_sheets = [n for n in names if normalize(n).startswith("trim")]
        fin_sheets = [n for n in names if normalize(n).startswith("financiero tri")]
        if not trim_sheets and not fin_sheets:
            result["errores"].append("No se encontraron hojas 'TRIM' ni 'FINANCIERO TRI'")

        for sheet in trim_sheets:
            try:
                for row in ExcelImporter.read_table(file_path, sheet, "Actividad").rows():
                    actividad = row.text("Actividad")
                    if not actividad:
                        continue
                    result["avances_tecnicos"].append({
                        "nivel": row.text("Nivel"),
                        "indicador": row.text("Indicador"),
                        "actividad": actividad,
                        "unidad_medida": row.text("Unidad de medida"),
                        "meta_proyecto": row.integer("Meta del proyecto"),
                        "meta_trimestre": row.integer("Meta del trimestre"),
                        "valor_alcanzado": row.integer("Valor alcanzado"),
                        "porcentaje_avance": row.integer("% de avance", "% avance") or 0,
                        "observaciones": row.text("Observaciones"),
                    })
            except Exception as e:
                result["errores"].append(f"Hoja {sheet}: {e}")

        for sheet in fin_sheets:
            try:
                for row in ExcelImporter.read_table(file_path, sheet, "Descripción y/o objeto del gasto").rows():
                    descripcion = row.text("Descripción y/o objeto del gasto")
                    if not descripcion:
                        continue
                    result["gastos_trimestrales"].append({
                        "partida_presupuestal": row.text("Partida presupuestal"),
                        "descripcion_gasto": descripcion,
                        "num_os_oc": row.text("N° O/S – O/C", "N° O/S - O/C", "N O/S O/C"),
                        "fecha_os_oc": ExcelImporter._parse_date(row.get("Fecha de O/S – O/C", "Fecha de O/S - O/C")),
                        "registro_siaf": row.text("Registro SIAF"),
                        "fase": row.text("Fase"),
                        "importe_total": row.number("Importe total") or 0.0,
                    })
            except Exception as e:
                result["errores"].append(f"Hoja {sheet}: {e}")

        return result

    @staticmethod
    def _extract_value(df: pd.DataFrame, search_term: str) -> Optional[str]:
        """Devuelve la primera celda no vacía a la derecha de la etiqueta buscada"""
        term = normalize(search_term)
        for _, row in df.iterrows():
            values = list(row)
            for i, cell in enumerate(values):
                if pd.notna(cell) and term in normalize(cell):
                    for value in values[i + 1:]:
                        if pd.notna(value) and str(value).strip():
                            return str(value).strip()
        return None

    @staticmethod
    def _parse_date(value) -> Optional[date]:
        if value is None or (not isinstance(value, str) and pd.isna(value)):
            return None
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
                try:
                    return datetime.strptime(value.strip(), fmt).date()
                except ValueError:
                    continue
        return None


_MES_RE = re.compile(r"^mes\s*0*(\d{1,2})$")


def _rows(ws) -> List[list]:
    return [list(r) for r in ws.iter_rows(values_only=True)]


def _cell(row: list, idx: Optional[int]) -> Any:
    return row[idx] if idx is not None and idx < len(row) else None


def _text(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    return text or None


def _number(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).replace("S/", "").replace(",", "").replace("%", "").strip()
    try:
        return float(text)
    except ValueError:
        return None


def _int(value: Any) -> Optional[int]:
    n = _number(value)
    return int(round(n)) if n is not None else None


def _mes(value: Any) -> Optional[int]:
    """«MES 6», «mes 06» o 6 -> 6"""
    if value is None:
        return None
    match = re.search(r"\d+", str(value))
    return int(match.group()) if match else None


def _codigo(value: Any) -> Optional[str]:
    text = _text(str(value).replace("\xa0", " ")) if value is not None else None
    return text.rstrip(":") if text else None


def _columnas_mes(norm: List[str]) -> Dict[int, int]:
    """Índice de columna -> número de mes, para encabezados «mes 01», «MES 1», etc."""
    return {i: int(m.group(1)) for i, c in enumerate(norm) if (m := _MES_RE.match(c))}
