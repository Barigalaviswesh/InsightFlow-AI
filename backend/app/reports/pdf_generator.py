import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf(summary: dict, insights: list, recommendations: list, output_filename: str = "report.pdf") -> str:
    """
    Builds a PDF report with reportlab. Includes a summary table, insights, and recommendations.
    Saves to backend/app/reports/generated/ and returns the relative path.
    """
    os.makedirs("backend/app/reports/generated", exist_ok=True)
    pdf_path = os.path.join("backend/app/reports/generated", output_filename)
    
    # Initialize Document
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )
    
    # Styling definitions
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#1E3A8A'),
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'ReportSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        textColor=colors.HexColor('#4B5563'),
        spaceAfter=25
    )
    
    h2_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor('#1E3A8A'),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10.5,
        textColor=colors.HexColor('#374151'),
        leading=14,
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=6
    )

    elements = []
    
    # --- TITLE & SUBTITLE ---
    elements.append(Paragraph("InsightFlow AI – Business Intelligence Report", title_style))
    elements.append(Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Target: Dataset Analysis Summary", subtitle_style))
    elements.append(Spacer(1, 10))
    
    # --- EXECUTIVE SUMMARY TABLE ---
    elements.append(Paragraph("Executive Summary", h2_style))
    
    summary_data = [
        [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Value</b>", body_style)],
        [Paragraph("Total Rows Processed", body_style), Paragraph(str(summary.get("rows", 0)), body_style)],
        [Paragraph("Total Columns Identified", body_style), Paragraph(str(summary.get("columns", 0)), body_style)],
        [Paragraph("Duplicate Records Removed", body_style), Paragraph(str(summary.get("duplicate_rows", 0)), body_style)],
        [Paragraph("Data Quality Score", body_style), Paragraph(f"{summary.get('quality_score', 100.0)}%", body_style)],
        [Paragraph("Security/Risk Index Score", body_style), Paragraph(f"{summary.get('risk_score', 0.0)}%", body_style)]
    ]
    
    summary_table = Table(summary_data, colWidths=[200, 200])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EFF6FF')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E5E7EB')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 20))
    
    # --- INSIGHTS ---
    elements.append(Paragraph("Data Insights", h2_style))
    if insights:
        for insight in insights:
            elements.append(Paragraph(f"• {insight}", bullet_style))
    else:
        elements.append(Paragraph("No automated insights could be derived.", body_style))
    
    elements.append(Spacer(1, 20))
    
    # --- AUTO-RECOMMENDATIONS ---
    elements.append(Paragraph("Business Recommendations", h2_style))
    if recommendations:
        for rec in recommendations:
            elements.append(Paragraph(f"• {rec}", bullet_style))
    else:
        elements.append(Paragraph("No immediate business actions are required based on dataset profile.", body_style))
        
    doc.build(elements)
    
    return f"/reports/{output_filename}"