"""
Servicio de importación de archivos Excel
"""
import pandas as pd
import openpyxl
from typing import Dict, List, Any, Optional
from datetime import date, datetime


class ExcelImporter:
    """Importador de archivos Excel de UNJBG"""

    @staticmethod
    def detect_file_type(file_path: str) -> str:
        """Detectar el tipo de archivo Excel basándose en las hojas"""
        wb = openpyxl.load_workbook(file_path, read_only=True)
        sheet_names = [s.lower() for s in wb.sheetnames]

        if "anexo 5.1" in sheet_names or "5.2" in sheet_names:
            return "plan_operativo"
        elif "3.1" in sheet_names or "programacion de cumplimiento" in str(sheet_names).lower():
            return "matriz_hitos"
        elif "trim (1)" in sheet_names or "trim (2)" in sheet_names:
            return "informe_trimestral"
        else:
            return "unknown"

    @staticmethod
    def import_plan_operativo(file_path: str) -> Dict[str, Any]:
        """
        Importar Plan Operativo
        Hojas: anexo 5.1, 5.2, 5.3, 5.4
        """
        result = {
            "datos_generales": {},
            "actividades": [],
            "programacion_financiera": [],
            "errores": []
        }

        try:
            # Leer datos generales (hoja 5.1)
            try:
                df_general = pd.read_excel(file_path, sheet_name="anexo 5.1", header=None)
                # Extraer información clave (esto es un ejemplo, ajustar según estructura real)
                result["datos_generales"] = {
                    "objetivo_general": ExcelImporter._extract_value(df_general, "objetivo general"),
                    "linea_investigacion": ExcelImporter._extract_value(df_general, "línea de investigación"),
                    "laboratorio": ExcelImporter._extract_value(df_general, "laboratorio"),
                    "facultad": ExcelImporter._extract_value(df_general, "facultad"),
                }
            except Exception as e:
                result["errores"].append(f"Error en hoja 5.1: {str(e)}")

            # Leer programación técnica por actividades (hoja 5.2)
            try:
                df_actividades = pd.read_excel(file_path, sheet_name="5.2")
                # Procesar actividades
                for idx, row in df_actividades.iterrows():
                    if pd.notna(row.get("Actividad")):
                        actividad = {
                            "componente": row.get("Componente"),
                            "descripcion": str(row.get("Actividad")),
                            "unidad_medida": row.get("Unidad de medida"),
                            "cantidad_meta": int(row.get("Cantidad")) if pd.notna(row.get("Cantidad")) else None,
                            "medio_verificacion": row.get("Medio de verificación"),
                            "meses": []
                        }

                        # Extraer programación mensual
                        for mes in range(1, 25):
                            col_mes = f"Mes {mes}"
                            if col_mes in df_actividades.columns:
                                programado = pd.notna(row.get(col_mes)) and row.get(col_mes) != ""
                                if programado:
                                    actividad["meses"].append({
                                        "mes": mes,
                                        "programado": True
                                    })

                        result["actividades"].append(actividad)

            except Exception as e:
                result["errores"].append(f"Error en hoja 5.2: {str(e)}")

            # Leer programación financiera (hojas 5.3 y 5.4)
            for sheet in ["5.3", "5.4"]:
                try:
                    df_financiera = pd.read_excel(file_path, sheet_name=sheet)
                    for idx, row in df_financiera.iterrows():
                        if pd.notna(row.get("Denominación del gasto")):
                            item = {
                                "clasificador": row.get("Clasificador"),
                                "codigo": row.get("Código"),
                                "denominacion_gasto": str(row.get("Denominación del gasto")),
                                "presupuesto_mensual": []
                            }

                            # Extraer montos mensuales
                            for mes in range(1, 25):
                                col_mes = f"MES {mes}"
                                if col_mes in df_financiera.columns:
                                    monto = row.get(col_mes)
                                    if pd.notna(monto) and monto > 0:
                                        item["presupuesto_mensual"].append({
                                            "mes": mes,
                                            "monto": float(monto)
                                        })

                            result["programacion_financiera"].append(item)

                except Exception as e:
                    result["errores"].append(f"Error en hoja {sheet}: {str(e)}")

        except Exception as e:
            result["errores"].append(f"Error general: {str(e)}")

        return result

    @staticmethod
    def import_matriz_hitos(file_path: str) -> Dict[str, Any]:
        """
        Importar Matriz de Hitos
        Hoja 3.1: Programación de cumplimiento de indicadores de hitos
        """
        result = {
            "hitos": [],
            "errores": []
        }

        try:
            df_hitos = pd.read_excel(file_path, sheet_name="3.1")

            hito_actual = None
            for idx, row in df_hitos.iterrows():
                # Detectar nuevo hito
                if pd.notna(row.get("Hito")):
                    if hito_actual:
                        result["hitos"].append(hito_actual)

                    hito_actual = {
                        "numero_hito": int(row.get("Hito")),
                        "duracion_meses": int(row.get("Duración (meses)")) if pd.notna(row.get("Duración (meses)")) else None,
                        "fecha_inicio": ExcelImporter._parse_date(row.get("Fecha inicio")),
                        "fecha_fin": ExcelImporter._parse_date(row.get("Fecha fin")),
                        "indicadores": []
                    }

                # Agregar indicador al hito actual
                if hito_actual and pd.notna(row.get("Indicador y resultados al hito")):
                    indicador = {
                        "n_indicador": str(row.get("N° de indicador")) if pd.notna(row.get("N° de indicador")) else None,
                        "descripcion_indicador": str(row.get("Indicador y resultados al hito")),
                        "cantidad_a_presentar": int(row.get("Cantidad a presentar")) if pd.notna(row.get("Cantidad a presentar")) else None,
                        "medio_verificacion": row.get("Medios de verificación"),
                        "porcentaje_avance_fisico": float(row.get("% avance físico")) if pd.notna(row.get("% avance físico")) else 0.0,
                        "presupuesto_total": float(row.get("Total S/")) if pd.notna(row.get("Total S/")) else 0.0,
                    }
                    hito_actual["indicadores"].append(indicador)

            # Agregar último hito
            if hito_actual:
                result["hitos"].append(hito_actual)

        except Exception as e:
            result["errores"].append(f"Error: {str(e)}")

        return result

    @staticmethod
    def import_informe_trimestral(file_path: str) -> Dict[str, Any]:
        """
        Importar Informe Trimestral
        Hojas: TRIM (1), TRIM (2), FINANCIERO TRI
        """
        result = {
            "avances_tecnicos": [],
            "gastos_trimestrales": [],
            "errores": []
        }

        try:
            # Leer avances técnicos
            for sheet in ["TRIM (1)", "TRIM (2)"]:
                try:
                    df_trim = pd.read_excel(file_path, sheet_name=sheet)

                    for idx, row in df_trim.iterrows():
                        if pd.notna(row.get("Actividad")):
                            avance = {
                                "nivel": row.get("Nivel"),
                                "indicador": row.get("Indicador"),
                                "actividad": str(row.get("Actividad")),
                                "unidad_medida": row.get("Unidad de medida"),
                                "meta_proyecto": int(row.get("Meta del proyecto")) if pd.notna(row.get("Meta del proyecto")) else None,
                                "meta_trimestre": int(row.get("Meta del trimestre")) if pd.notna(row.get("Meta del trimestre")) else None,
                                "valor_alcanzado": int(row.get("Valor alcanzado")) if pd.notna(row.get("Valor alcanzado")) else None,
                                "porcentaje_avance": int(row.get("% de avance")) if pd.notna(row.get("% de avance")) else 0,
                                "observaciones": row.get("Observaciones")
                            }
                            result["avances_tecnicos"].append(avance)
                except Exception as e:
                    result["errores"].append(f"Error en {sheet}: {str(e)}")

            # Leer gastos financieros trimestrales
            for sheet_name in ["FINANCIERO TRI", "FINANCIERO TRI (2)", "FINANCIERO TRI (3)", "FINANCIERO TRI (4)"]:
                try:
                    df_gastos = pd.read_excel(file_path, sheet_name=sheet_name)

                    for idx, row in df_gastos.iterrows():
                        if pd.notna(row.get("Descripción y/o objeto del gasto")):
                            gasto = {
                                "partida_presupuestal": row.get("Partida presupuestal"),
                                "descripcion_gasto": str(row.get("Descripción y/o objeto del gasto")),
                                "num_os_oc": row.get("N° O/S – O/C"),
                                "fecha_os_oc": ExcelImporter._parse_date(row.get("Fecha de O/S – O/C")),
                                "registro_siaf": row.get("Registro SIAF"),
                                "fase": row.get("Fase"),
                                "importe_total": float(row.get("Importe total")) if pd.notna(row.get("Importe total")) else 0.0
                            }
                            result["gastos_trimestrales"].append(gasto)

                except:
                    pass  # Puede que no existan todas las hojas

        except Exception as e:
            result["errores"].append(f"Error general: {str(e)}")

        return result

    @staticmethod
    def _extract_value(df: pd.DataFrame, search_term: str) -> Optional[str]:
        """Buscar un valor en un DataFrame no estructurado"""
        search_term = search_term.lower()
        for idx, row in df.iterrows():
            for col in df.columns:
                cell_value = str(row[col]).lower()
                if search_term in cell_value:
                    # Intentar obtener el valor de la celda siguiente
                    next_col_idx = df.columns.get_loc(col) + 1
                    if next_col_idx < len(df.columns):
                        value = row[df.columns[next_col_idx]]
                        if pd.notna(value):
                            return str(value)
        return None

    @staticmethod
    def _parse_date(value) -> Optional[date]:
        """Parsear fecha desde Excel"""
        if pd.isna(value):
            return None

        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        if isinstance(value, str):
            try:
                return datetime.strptime(value, "%Y-%m-%d").date()
            except:
                try:
                    return datetime.strptime(value, "%d/%m/%Y").date()
                except:
                    return None

        return None
