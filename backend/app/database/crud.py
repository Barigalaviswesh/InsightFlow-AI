from backend.app.database.database import SessionLocal
from backend.app.database.models import AnalysisHistory


def save_analysis(summary, filename, insights):
    db = SessionLocal()

    try:
        total_missing = sum(summary["missing_values"].values())

        record = AnalysisHistory(
            filename=filename,
            rows=summary["rows"],
            columns=summary["columns"],
            missing_values=total_missing,
            duplicate_rows=summary["duplicate_rows"],
            insights="\n".join(insights)
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record

    finally:
        db.close()


def get_all_analysis():
    db = SessionLocal()

    try:
        return (
            db.query(AnalysisHistory)
            .order_by(AnalysisHistory.created_at.desc())
            .all()
        )
    finally:
        db.close()


def get_analysis_by_id(analysis_id):
    db = SessionLocal()

    try:
        return (
            db.query(AnalysisHistory)
            .filter(AnalysisHistory.id == analysis_id)
            .first()
        )
    finally:
        db.close()


def delete_analysis(analysis_id):
    db = SessionLocal()

    try:
        analysis = (
            db.query(AnalysisHistory)
            .filter(AnalysisHistory.id == analysis_id)
            .first()
        )

        if analysis:
            db.delete(analysis)
            db.commit()
            return True

        return False

    finally:
        db.close()