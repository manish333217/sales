from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from app.database import get_db
from app.models import Sale, Salesperson
from datetime import date, datetime, time, timedelta
from typing import Optional

router = APIRouter(
    prefix="/api/reports",
    tags=["Report Generation"],
)


# GET SALES REPORT DATA
def get_sales_report_data(db: Session, start_date: Optional[date] = None, end_date: Optional[date] = None):
    query = db.query(Sale, Salesperson.name).outerjoin(
        Salesperson, Sale.salesperson_id == Salesperson.id
    )
    if start_date and end_date and start_date > end_date:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="start_date must be on or before end_date.")
    if start_date:
        query = query.filter(Sale.sale_date >= datetime.combine(start_date, time.min))
    if end_date:
        query = query.filter(Sale.sale_date < datetime.combine(end_date + timedelta(days=1), time.min))
    return query.order_by(Sale.sale_date.desc()).all()


# EXPORT SALES REPORT TO EXCEL
@router.get("/excel")
def export_excel(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):

    sales_data = get_sales_report_data(db, start_date, end_date)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Sales Report"

    headers = [
        "Sale ID",
        "Date",
        "Product",
        "Category",
        "Quantity",
        "Price",
        "Total Amount",
        "Salesperson",
        "Region",
        "Payment Method",
    ]

    worksheet.append(headers)

    for sale, salesperson_name in sales_data:
        worksheet.append([
            sale.id,
            str(sale.sale_date) if sale.sale_date else "",
            sale.product_name,
            sale.category,
            sale.quantity,
            sale.price,
            sale.total_amount,
            salesperson_name or "Unassigned",
            sale.region or "",
            sale.payment_method or "",
        ])

    # Format header row
    for cell in worksheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid",
        )
        cell.alignment = Alignment(horizontal="center")

    # Adjust column widths
    for column in worksheet.columns:
        max_length = max(
            len(str(cell.value or ""))
            for cell in column
        )
        worksheet.column_dimensions[
            column[0].column_letter
        ].width = min(max_length + 3, 35)

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition":
                'attachment; filename="sales_report.xlsx"'
        },
    )
# EXPORT SALES REPORT TO PDF
@router.get("/pdf")
def export_pdf(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    sales_data = get_sales_report_data(db, start_date, end_date)

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1F4E78"),
        fontSize=18,
        spaceAfter=10,
    )

    story = []

    story.append(
        Paragraph("SALES ANALYTICS REPORT", title_style)
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 12))

    table_data = [
        [
            "ID", "Date", "Product", "Category",
            "Qty", "Price", "Revenue",
            "Salesperson", "Region", "Payment"
        ]
    ]

    for sale, salesperson_name in sales_data:
        table_data.append([
            str(sale.id),
            sale.sale_date.strftime("%d-%m-%Y")
            if sale.sale_date else "",
            sale.product_name,
            sale.category,
            str(sale.quantity),
            f"{sale.price:.2f}",
            f"{sale.total_amount:.2f}",
            salesperson_name or "Unassigned",
            sale.region or "",
            sale.payment_method or "",
        ])

    if len(table_data) == 1:
        table_data.append(["No sales records available"] + [""] * 9)

    report_table = Table(
        table_data,
        repeatRows=1,
    )

    report_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1F4E78")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#EAF2F8")]),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )

    story.append(report_table)

    document.build(story)

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                'attachment; filename="sales_report.pdf"'
        },
    )