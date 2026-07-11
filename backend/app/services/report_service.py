import io
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)


BRAND_COLOR = colors.HexColor("#FF8A3D")
DARK = colors.HexColor("#1B212B")


def build_pdf_report(result, container):
    """Return a BytesIO containing a PDF summary of an optimization result."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "OptiLoadTitle", parent=styles["Title"], textColor=DARK, fontSize=20
    )
    heading_style = ParagraphStyle(
        "OptiLoadHeading", parent=styles["Heading2"], textColor=DARK, spaceBefore=14
    )

    elements = [
        Paragraph("OptiLoad – Load Optimization Report", title_style),
        Spacer(1, 6),
        Paragraph(
            f"Generated {datetime.utcnow().strftime('%d %b %Y, %H:%M UTC')}",
            styles["Normal"],
        ),
        Spacer(1, 16),
        Paragraph("Container", heading_style),
    ]

    container_table = Table(
        [
            ["Name", container.name],
            ["Dimensions (L x W x H, cm)", f"{container.length_cm} x {container.width_cm} x {container.height_cm}"],
            ["Max weight (kg)", str(container.max_weight_kg)],
            ["Container volume (cm^3)", f"{container.volume_cm3:,.0f}"],
        ],
        colWidths=[7 * cm, 9 * cm],
    )
    container_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F3F5")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DADFE3")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(container_table)

    elements.append(Paragraph("Optimization Summary", heading_style))
    summary_table = Table(
        [
            ["Metric", "Value"],
            ["Space utilization", f"{result.utilization_percent}%"],
            ["Remaining volume (cm^3)", f"{result.remaining_volume_cm3:,.0f}"],
            ["Efficiency score", f"{result.efficiency_score}"],
            ["Cartons placed", str(result.total_cartons_placed)],
            ["Cartons unplaced", str(result.total_cartons_unplaced)],
            ["Total weight loaded (kg)", str(result.total_weight_kg)],
            ["Algorithm", result.algorithm],
        ],
        colWidths=[7 * cm, 9 * cm],
    )
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BRAND_COLOR),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DADFE3")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(summary_table)

    elements.append(Paragraph("Carton Placement Detail", heading_style))
    rows = [["Label", "Dimensions (cm)", "Position (x, y, z)", "Status"]]
    for item in result.items:
        pos = (
            f"({item.position_x}, {item.position_y}, {item.position_z})"
            if item.placed
            else "-"
        )
        rows.append([
            item.label,
            f"{item.length_cm} x {item.width_cm} x {item.height_cm}",
            pos,
            "Placed" if item.placed else "Unplaced",
        ])

    detail_table = Table(rows, colWidths=[4.5 * cm, 4.5 * cm, 5 * cm, 2.5 * cm], repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DADFE3")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i, item in enumerate(result.items, start=1):
        if not item.placed:
            style_cmds.append(("TEXTCOLOR", (3, i), (3, i), colors.red))
    detail_table.setStyle(TableStyle(style_cmds))
    elements.append(detail_table)

    doc.build(elements)
    buffer.seek(0)
    return buffer


def build_excel_report(result, container):
    """Return a BytesIO containing an .xlsx workbook of an optimization result."""
    wb = Workbook()

    ws_summary = wb.active
    ws_summary.title = "Summary"
    header_fill = PatternFill(start_color="FF8A3D", end_color="FF8A3D", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws_summary.append(["OptiLoad – Load Optimization Report"])
    ws_summary["A1"].font = Font(bold=True, size=14)
    ws_summary.append([f"Generated: {datetime.utcnow().strftime('%d %b %Y, %H:%M UTC')}"])
    ws_summary.append([])

    ws_summary.append(["Container", container.name])
    ws_summary.append(["Dimensions (L x W x H, cm)", f"{container.length_cm} x {container.width_cm} x {container.height_cm}"])
    ws_summary.append(["Max weight (kg)", float(container.max_weight_kg)])
    ws_summary.append(["Container volume (cm^3)", container.volume_cm3])
    ws_summary.append([])

    summary_header_row = ws_summary.max_row + 1
    ws_summary.append(["Metric", "Value"])
    for cell in ws_summary[summary_header_row]:
        cell.fill = header_fill
        cell.font = header_font

    ws_summary.append(["Space utilization (%)", float(result.utilization_percent)])
    ws_summary.append(["Remaining volume (cm^3)", float(result.remaining_volume_cm3)])
    ws_summary.append(["Efficiency score", float(result.efficiency_score)])
    ws_summary.append(["Cartons placed", result.total_cartons_placed])
    ws_summary.append(["Cartons unplaced", result.total_cartons_unplaced])
    ws_summary.append(["Total weight loaded (kg)", float(result.total_weight_kg)])
    ws_summary.append(["Algorithm", result.algorithm])

    ws_summary.column_dimensions["A"].width = 30
    ws_summary.column_dimensions["B"].width = 30

    ws_detail = wb.create_sheet("Carton Placement")
    headers = ["Label", "Length (cm)", "Width (cm)", "Height (cm)", "X", "Y", "Z", "Status"]
    ws_detail.append(headers)
    for cell in ws_detail[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for item in result.items:
        ws_detail.append([
            item.label,
            float(item.length_cm),
            float(item.width_cm),
            float(item.height_cm),
            float(item.position_x) if item.placed else None,
            float(item.position_y) if item.placed else None,
            float(item.position_z) if item.placed else None,
            "Placed" if item.placed else "Unplaced",
        ])

    for col in "ABCDEFGH":
        ws_detail.column_dimensions[col].width = 14

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
