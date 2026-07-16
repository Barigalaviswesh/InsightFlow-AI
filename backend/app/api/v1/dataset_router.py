import os
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, asc

from backend.app.api.deps import get_db, get_current_active_user
from backend.app.models.models import User, Dataset, ActivityLog, AnalysisHistory
from backend.app.schemas.schemas import DatasetResponse, DatasetListResponse
from backend.app.utils.file_reader import read_file
from backend.app.services.data_analyzer import analyze_data
from backend.app.services.data_cleaner import clean_data
from backend.app.services.insight_service import generate_insights

router = APIRouter(prefix="/datasets", tags=["Datasets"])

UPLOAD_FOLDER = "backend/app/uploads"
CLEANED_FOLDER = "backend/app/uploads/cleaned"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CLEANED_FOLDER, exist_ok=True)


@router.post("/upload", response_model=DatasetResponse, status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Determine format
    filename = file.filename
    if filename.endswith(".csv"):
        file_format = "CSV"
    elif filename.endswith((".xlsx", ".xls")):
        file_format = "Excel"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload CSV or Excel."
        )

    # Clean raw file names & paths
    raw_path = os.path.join(UPLOAD_FOLDER, f"raw_{current_user.id}_{filename}")
    with open(raw_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = os.path.getsize(raw_path)

    # Simple validation reading the file
    try:
        df = read_file(raw_path)
    except Exception as e:
        if os.path.exists(raw_path):
            os.remove(raw_path)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unable to parse dataset. Error: {str(e)}"
        )

    # Deduplicate check and base profile metadata
    cols_meta = {col: str(df[col].dtype) for col in df.columns}

    # Save to db
    dataset = Dataset(
        filename=filename,
        original_name=filename,
        file_size=file_size,
        file_format=file_format,
        raw_file_path=raw_path,
        owner_id=current_user.id,
        is_cleaned=False,
        dataset_metadata={"columns": cols_meta}
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    # Synchronous processing (fallback/immediate analysis for small files)
    try:
        # 1. Clean
        cleaned_df, cleaning_report = clean_data(df)
        cleaned_path = os.path.join(CLEANED_FOLDER, f"cleaned_{dataset.id}_{filename}")
        cleaned_df.to_csv(cleaned_path, index=False)
        dataset.cleaned_file_path = cleaned_path
        dataset.is_cleaned = True

        # 2. Analyze
        summary = analyze_data(cleaned_df)
        
        # 3. Generate Insights
        insights = generate_insights(cleaned_df)

        # 4. Save analysis history
        total_missing = sum(summary["missing_values"].values())
        history_record = AnalysisHistory(
            dataset_id=dataset.id,
            owner_id=current_user.id,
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
        db.add(history_record)

        # Log Activity
        log = ActivityLog(
            user_id=current_user.id,
            action=f"DATASET_UPLOAD_SUCCESS: {filename}"
        )
        db.add(log)
        db.commit()
    except Exception as e:
        print(f"Error executing immediate analysis: {str(e)}")
        # Fail gracefully, but save the raw upload
        pass

    return dataset


@router.get("/", response_model=DatasetListResponse)
def list_datasets(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    sort_by: str = "created_at",
    order: str = "desc",
    show_deleted: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Dataset).filter(Dataset.owner_id == current_user.id)
    
    if show_deleted:
        query = query.filter(Dataset.deleted_at.isnot(None))
    else:
        query = query.filter(Dataset.deleted_at.is_(None))

    if search:
        query = query.filter(Dataset.filename.ilike(f"%{search}%"))

    # Sorting
    order_func = desc if order.lower() == "desc" else asc
    if hasattr(Dataset, sort_by):
        query = query.order_by(order_func(getattr(Dataset, sort_by)))
    else:
        query = query.order_by(order_func(Dataset.created_at))

    total = query.count()
    pages = (total + limit - 1) // limit
    items = query.offset((page - 1) * limit).limit(limit).all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "pages": pages
    }


@router.delete("/{dataset_id}", status_code=status.HTTP_200_OK)
def delete_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    dataset = db.query(Dataset).filter(
        Dataset.id == dataset_id,
        Dataset.owner_id == current_user.id,
        Dataset.deleted_at.is_(None)
    ).first()

    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found or already deleted"
        )

    # Soft delete
    dataset.deleted_at = datetime.utcnow()
    db.commit()

    return {"message": "Dataset soft-deleted successfully"}


@router.post("/{dataset_id}/restore", status_code=status.HTTP_200_OK)
def restore_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    dataset = db.query(Dataset).filter(
        Dataset.id == dataset_id,
        Dataset.owner_id == current_user.id,
        Dataset.deleted_at.isnot(None)
    ).first()

    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found in archive"
        )

    # Restore
    dataset.deleted_at = None
    db.commit()

    return {"message": "Dataset restored successfully"}
