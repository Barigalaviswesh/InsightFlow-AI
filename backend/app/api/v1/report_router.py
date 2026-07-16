import os
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session

from backend.app.api.deps import get_db, get_current_active_user
from backend.app.models.models import User, Dataset, Report, AnalysisHistory
from backend.app.schemas.schemas import ReportResponse
from backend.app.reports.pdf_generator import generate_pdf
from backend.app.services.excel_exporter import export_dataset_to_excel
from backend.app.utils.file_reader import read_file

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def trigger_report_generation(
    dataset_id: int,
    report_type: str = Query("PDF", description="Format options: PDF, Excel, HTML"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Fetch dataset
    dataset = db.query(Dataset).filter(
        Dataset.id == dataset_id,
        Dataset.owner_id == current_user.id,
        Dataset.deleted_at.is_(None)
    ).first()

    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found or deleted"
        )

    # Fetch latest analysis history for statistics
    analysis = db.query(AnalysisHistory).filter(
        AnalysisHistory.dataset_id == dataset.id,
        AnalysisHistory.owner_id == current_user.id
    ).order_by(AnalysisHistory.created_at.desc()).first()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Perform data analysis profiling before generating reports"
        )

    # Output details
    report_type_upper = report_type.upper()
    filename = f"report_{dataset.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    if report_type_upper == "PDF":
        filename += ".pdf"
        # Compile PDF
        summary = {
            "rows": analysis.rows,
            "columns": analysis.columns,
            "duplicate_rows": analysis.duplicate_rows,
            "quality_score": analysis.quality_score,
            "risk_score": analysis.risk_score
        }
        pdf_path = generate_pdf(
            summary=summary,
            insights=analysis.insights or [],
            recommendations=analysis.recommendations or [],
            output_filename=filename
        )
        file_path = f"backend/app/reports/generated/{filename}"

    elif report_type_upper == "EXCEL":
        filename += ".xlsx"
        file_path = f"backend/app/reports/generated/{filename}"
        os.makedirs("backend/app/reports/generated", exist_ok=True)
        # Read dataset
        df = read_file(dataset.cleaned_file_path or dataset.raw_file_path)
        excel_stream = export_dataset_to_excel(df, analysis.summary_stats or {})
        with open(file_path, "wb") as f:
            f.write(excel_stream.getbuffer())
        pdf_path = f"/reports/{filename}"

    elif report_type_upper == "HTML":
        filename += ".html"
        file_path = f"backend/app/reports/generated/{filename}"
        os.makedirs("backend/app/reports/generated", exist_ok=True)
        # HTML template
        html_content = f"""
        <html>
        <head><title>InsightFlow Report - {dataset.filename}</title></head>
        <body style="font-family: Arial, sans-serif; margin: 40px; color: #333;">
            <h1 style="color: #1F497D;">InsightFlow AI Analytics Report</h1>
            <p>Dataset: {dataset.filename}</p>
            <p>Quality Score: {analysis.quality_score}%</p>
            <h2>Summary stats:</h2>
            <ul>
                <li>Rows: {analysis.rows}</li>
                <li>Columns: {analysis.columns}</li>
                <li>Duplicates: {analysis.duplicate_rows}</li>
            </ul>
        </body>
        </html>
        """
        with open(file_path, "w") as f:
            f.write(html_content)
        pdf_path = f"/reports/{filename}"

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported report type. Choose PDF, EXCEL, or HTML."
        )

    # Save report metadata to db
    report = Report(
        dataset_id=dataset.id,
        owner_id=current_user.id,
        report_type=report_type_upper,
        file_path=file_path,
        status="Completed"
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report


@router.get("/{report_id}/download")
def download_report_file(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.owner_id == current_user.id
    ).first()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report record not found"
        )

    if not os.path.exists(report.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report file missing on server disk"
        )

    return FileResponse(
        path=report.file_path,
        filename=os.path.basename(report.file_path),
        media_type="application/octet-stream"
    )
