"""
Servicio de generación de reportes
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime


class ReportGenerator:
    """Generador de reportes en PDF y Excel"""

    @staticmethod
    def generate_informe_trimestral_pdf(proyecto: Any, trimestre: int, output_path: str):
        """Generar informe trimestral en PDF"""
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()

        # Título
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1976d2'),
            spaceAfter=30,
            alignment=1  # Centrado
        )

        title = Paragraph(f"INFORME TRIMESTRAL N° {trimestre}", title_style)
        story.append(title)

        subtitle = Paragraph(f"Proyecto: {proyecto.titulo}", styles['Heading2'])
        story.append(subtitle)
        story.append(Spacer(1, 0.3 * inch))

        # Información del proyecto
        info_data = [
            ["Código:", proyecto.codigo],
            ["Investigador Principal:", ""],  # TODO: obtener de equipo
            ["Fecha Inicio:", str(proyecto.fecha_inicio)],
            ["Fecha Fin:", str(proyecto.fecha_fin)],
            ["Trimestre:", str(trimestre)],
        ]

        info_table = Table(info_data, colWidths=[2 * inch, 4 * inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        story.append(info_table)
        story.append(Spacer(1, 0.5 * inch))

        # TODO: Agregar tablas de avance, gastos, etc.

        doc.build(story)
        return output_path

    @staticmethod
    def generate_informe_hito_excel(proyecto: Any, hito: Any, output_path: str):
        """Generar informe de hito en Excel"""
        writer = pd.ExcelWriter(output_path, engine='openpyxl')

        # Hoja 1: Información General
        info_df = pd.DataFrame({
            'Campo': ['Código', 'Título', 'Hito', 'Fecha Inicio', 'Fecha Fin'],
            'Valor': [
                proyecto.codigo,
                proyecto.titulo,
                f"Hito {hito.numero_hito}",
                str(hito.fecha_inicio) if hito.fecha_inicio else "",
                str(hito.fecha_fin) if hito.fecha_fin else ""
            ]
        })
        info_df.to_excel(writer, sheet_name='Información General', index=False)

        # Hoja 2: Indicadores
        if hito.indicadores:
            ind_data = []
            for ind in hito.indicadores:
                ind_data.append({
                    'N° Indicador': ind.n_indicador,
                    'Descripción': ind.descripcion_indicador,
                    'Cantidad': ind.cantidad_a_presentar,
                    '% Avance Físico': ind.porcentaje_avance_fisico,
                    'Presupuesto (S/)': ind.presupuesto_total
                })

            ind_df = pd.DataFrame(ind_data)
            ind_df.to_excel(writer, sheet_name='Indicadores', index=False)

        writer.close()
        return output_path

    @staticmethod
    def generate_resumen_proyecto_excel(proyecto: Any, output_path: str):
        """Generar resumen completo del proyecto en Excel"""
        writer = pd.ExcelWriter(output_path, engine='openpyxl')

        # Hoja 1: Información General
        info_df = pd.DataFrame({
            'Campo': ['Código', 'Título', 'Facultad', 'Laboratorio', 'Fecha Inicio', 'Fecha Fin', 'Estado'],
            'Valor': [
                proyecto.codigo,
                proyecto.titulo,
                proyecto.facultad or "",
                proyecto.laboratorio or "",
                str(proyecto.fecha_inicio),
                str(proyecto.fecha_fin),
                proyecto.estado
            ]
        })
        info_df.to_excel(writer, sheet_name='Información', index=False)

        # Hoja 2: Hitos
        if proyecto.hitos:
            hitos_data = []
            for hito in proyecto.hitos:
                hitos_data.append({
                    'Hito': hito.numero_hito,
                    'Descripción': hito.descripcion or "",
                    'Fecha Inicio': str(hito.fecha_inicio) if hito.fecha_inicio else "",
                    'Fecha Fin': str(hito.fecha_fin) if hito.fecha_fin else "",
                    '% Avance Físico': hito.porcentaje_avance_fisico,
                    '% Avance Financiero': hito.porcentaje_avance_financiero
                })

            hitos_df = pd.DataFrame(hitos_data)
            hitos_df.to_excel(writer, sheet_name='Hitos', index=False)

        writer.close()
        return output_path
