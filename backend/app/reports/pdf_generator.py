from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import os


def generate_pdf(summary, insights):

    os.makedirs("backend/app/reports/generated", exist_ok=True)

    pdf_path = "backend/app/reports/generated/report.pdf"

    doc = SimpleDocTemplate(pdf_path)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("<b>InsightFlow AI Report</b>", styles["Title"]))

    elements.append(Paragraph("<br/>", styles["Normal"]))

    elements.append(
        Paragraph(
            f"Rows : {summary['rows']}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"Columns : {summary['columns']}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"Duplicate Rows : {summary['duplicate_rows']}",
            styles["Normal"]
        )
    )

    elements.append(Paragraph("<br/>", styles["Normal"]))

    elements.append(
        Paragraph("<b>AI Insights</b>", styles["Heading2"])
    )

    for insight in insights:

        elements.append(
            Paragraph(
                insight,
                styles["Normal"]
            )
        )

    doc.build(elements)

    return "/reports/report.pdf"