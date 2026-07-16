import os
from celery import shared_task
from datetime import datetime

from backend.app.database.database import SessionLocal
from backend.app.models.models import Dataset, AnalysisHistory, Report, Notification, ActivityLog
from backend.app.utils.file_reader import read_file
from backend.app.services.data_cleaner import clean_data
from backend.app.services.data_analyzer import analyze_data
from backend.app.services.insight_service import generate_insights
from backend.app.reports.pdf_generator import generate_pdf
from backend.app.services.excel_exporter import export_dataset_to_excel

@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def clean_and_profile_dataset_task(self, dataset_id: int):
    """
    Background Celery task that reads the uploaded raw dataset, cleans it,
    saves the clean version, profiles it for statistics/outliers,
    saves the analysis history, and alerts the user with notifications.
    """
    db = SessionLocal()
    try:
        # Fetch dataset
        dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            return {"status": "error", "message": "Dataset not found"}

        # Log action start
        log = ActivityLog(user_id=dataset.owner_id, action=f"TASK_START: Clean and profile dataset {dataset.filename}")
        db.add(log)
        db.commit()

        # Read dataset
        df = read_file(dataset.raw_file_path)

        # 1. Clean data
        cleaned_df, cleaning_report = clean_data(df)
        
        # Save cleaned file
        cleaned_folder = "backend/app/uploads/cleaned"
        os.makedirs(cleaned_folder, exist_ok=True)
        cleaned_path = os.path.join(cleaned_folder, f"cleaned_{dataset.id}_{dataset.filename}")
        cleaned_df.to_csv(cleaned_path, index=False)

        # Update dataset status in DB
        dataset.cleaned_file_path = cleaned_path
        dataset.is_cleaned = True
        dataset.updated_at = datetime.utcnow()
        db.add(dataset)
        db.commit()

        # 2. Analyze data
        summary = analyze_data(cleaned_df)
        insights = generate_insights(cleaned_df)

        # Save to AnalysisHistory
        total_missing = sum(summary["missing_values"].values())
        analysis = AnalysisHistory(
            dataset_id=dataset.id,
            owner_id=dataset.owner_id,
            rows=summary["rows"],
            columns=summary["columns"],
            missing_values=total_missing,
            duplicate_rows=summary["duplicate_rows"],
            quality_score=summary["quality_score"],
            risk_score=summary["risk_score"],
            summary_stats=summary["summary_stats"],
            outliers=summary["outliers"],
            correlation_matrix=summary["correlation_matrix"],
            insights=insights,
            recommendations=summary["recommendations"]
        )
        db.add(analysis)

        # Add Notification
        notification = Notification(
            user_id=dataset.owner_id,
            title="Analysis Completed",
            message=f"Dataset {dataset.filename} has been cleaned and profiled successfully. Quality Score: {summary['quality_score']}%",
            notification_type="Success"
        )
        db.add(notification)

        # Log success activity
        success_log = ActivityLog(
            user_id=dataset.owner_id,
            action=f"TASK_SUCCESS: Finished processing dataset {dataset.filename}"
        )
        db.add(success_log)
        db.commit()

        return {"status": "success", "dataset_id": dataset.id}

    except Exception as exc:
        db.rollback()
        # Log failure
        try:
            self.retry(exc=exc)
        except Exception:
            # Maximum retries exceeded
            db_err = SessionLocal()
            try:
                # Log final failure
                dataset = db_err.query(Dataset).filter(Dataset.id == dataset_id).first()
                if dataset:
                    err_notification = Notification(
                        user_id=dataset.owner_id,
                        title="Analysis Failed",
                        message=f"Processing for dataset {dataset.filename} failed after retries.",
                        notification_type="Error"
                    )
                    db_err.add(err_notification)
                    db_err.commit()
            finally:
                db_err.close()
            return {"status": "failed", "error": str(exc)}
    finally:
        db.close()


@shared_task
def generate_async_report_task(report_id: int):
    """
    Background Celery task that compiles business HTML/PDF/Excel reports
    asynchronously and sets the final status in the database.
    """
    db = SessionLocal()
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        if not report:
            return {"status": "error", "message": "Report record not found"}

        # Fetch latest analysis
        analysis = db.query(AnalysisHistory).filter(
            AnalysisHistory.dataset_id == report.dataset_id
        ).order_by(AnalysisHistory.created_at.desc()).first()

        if not analysis:
            report.status = "Failed"
            db.add(report)
            db.commit()
            return {"status": "error", "message": "No analysis stats found for report"}

        dataset = db.query(Dataset).filter(Dataset.id == report.dataset_id).first()
        
        # Compile report
        report_type_upper = report.report_type.upper()
        if report_type_upper == "PDF":
            summary = {
                "rows": analysis.rows,
                "columns": analysis.columns,
                "duplicate_rows": analysis.duplicate_rows,
                "quality_score": analysis.quality_score,
                "risk_score": analysis.risk_score
            }
            generate_pdf(
                summary=summary,
                insights=analysis.insights or [],
                recommendations=analysis.recommendations or [],
                output_filename=os.path.basename(report.file_path)
            )

        elif report_type_upper == "EXCEL":
            df = read_file(dataset.cleaned_file_path or dataset.raw_file_path)
            excel_stream = export_dataset_to_excel(df, analysis.summary_stats or {})
            with open(report.file_path, "wb") as f:
                f.write(excel_stream.getbuffer())

        # Update status
        report.status = "Completed"
        db.add(report)

        # Notify user
        notification = Notification(
            user_id=report.owner_id,
            title="Report Generated",
            message=f"{report.report_type} report for {dataset.filename} is ready for download.",
            notification_type="Success"
        )
        db.add(notification)
        db.commit()

        return {"status": "success", "report_id": report.id}

    except Exception as e:
        db.rollback()
        report = db.query(Report).filter(Report.id == report_id).first()
        if report:
            report.status = "Failed"
            db.add(report)
            db.commit()
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()
