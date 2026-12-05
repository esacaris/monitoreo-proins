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
        """Hojas: anexo 5.1 (datos generales), 5.2 (actividades), 5.3/5.4 (programación financiera)"""
        result = {"datos_generales": {}, "actividades": [], "programacion_financiera": [], "errores": []}

        sheet = ExcelImporter.find_sheet(file_path, "anexo 5.1", "5.1")
        if sheet:
            raw = pd.read_excel(file_path, sheet_name=sheet, header=None)
            result["datos_generales"] = {
                "objetivo_general": ExcelImporter._extract_value(raw, "objetivo general"),
                "linea_investigacion": ExcelImporter._extract_value(raw, "linea de investigacion"),
                "laboratorio": ExcelImporter._extract_value(raw, "laboratorio"),
                "facultad": ExcelImporter._extract_value(raw, "facultad"),
            }
        else:
            result["errores"].append("No se encontró la hoja 'anexo 5.1' (datos generales)")

        sheet = ExcelImporter.find_sheet(file_path, "5.2")
        if not sheet:
            result["errores"].append("No se encontró la hoja '5.2' (actividades)")
        else:
            try:
                for row in ExcelImporter.read_table(file_path, sheet, "Actividad").rows():
                    descripcion = row.text("Actividad")
                    if not descripcion:
                        continue
                    meses = [
                        {"mes": m, "programado": True}
                        for m in range(1, 37)
                        if row.get(f"Mes {m}", f"M{m}", str(m)) is not None
                    ]
                    result["actividades"].append({
                        "componente": row.integer("Componente"),
                        "descripcion": descripcion,
                        "unidad_medida": row.text("Unidad de medida"),
                        "cantidad_meta": row.integer("Cantidad", "Meta"),
                        "medio_verificacion": row.text("Medio de verificación"),
                        "meses": meses,
                    })
            except Exception as e:
                result["errores"].append(f"Hoja {sheet}: {e}")

        for nombre in ("5.3", "5.4"):
            sheet = ExcelImporter.find_sheet(file_path, nombre)
            if not sheet:
                continue
            try:
                for row in ExcelImporter.read_table(file_path, sheet, "Denominación del gasto").rows():
                    denominacion = row.text("Denominación del gasto")
                    if not denominacion:
                        continue
                    mensual = []
                    for m in range(1, 37):
                        monto = row.number(f"Mes {m}", f"M{m}")
                        if monto and monto > 0:
                            mensual.append({"mes": m, "monto": monto})
                    result["programacion_financiera"].append({
                        "clasificador": row.text("Clasificador"),
                        "codigo": row.text("Código"),
                        "denominacion_gasto": denominacion,
                        "presupuesto_mensual": mensual,
                    })
            except Exception as e:
                result["errores"].append(f"Hoja {sheet}: {e}")

        return result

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
