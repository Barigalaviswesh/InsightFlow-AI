import os
from typing import List, Optional
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_db, get_current_active_user
from backend.app.models.models import User, Dataset, AnalysisHistory
from backend.app.schemas.schemas import AnalysisResponse
from backend.app.utils.file_reader import read_file

router = APIRouter(prefix="/analysis", tags=["Data Analysis"])


@router.get("/dataset/{dataset_id}", response_model=AnalysisResponse)
def get_dataset_analysis(
    dataset_id: int,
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

    # Fetch latest analysis history for this dataset
    analysis = db.query(AnalysisHistory).filter(
        AnalysisHistory.dataset_id == dataset.id,
        AnalysisHistory.owner_id == current_user.id
    ).order_by(AnalysisHistory.created_at.desc()).first()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not completed yet for this dataset."
        )

    return analysis


@router.get("/dataset/{dataset_id}/charts")
def get_interactive_charts(
    dataset_id: int,
    x_axis: Optional[str] = None,
    y_axis: Optional[str] = None,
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
            detail="Dataset not found"
        )

    # Read the dataset file (cleaned if available, otherwise raw)
    file_path = dataset.cleaned_file_path or dataset.raw_file_path
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset source file not found on disk"
        )

    df = read_file(file_path)

    # Automatically choose columns if not provided
    numeric_cols = list(df.select_dtypes(include=["number"]).columns)
    text_cols = list(df.select_dtypes(include=["object"]).columns)

    if not x_axis:
        x_axis = text_cols[0] if text_cols else (numeric_cols[0] if numeric_cols else None)
    if not y_axis:
        y_axis = numeric_cols[0] if numeric_cols else None

    # List of chart JSON specifications
    charts = []

    # 1. Bar Chart (Categorical vs Numeric or frequency)
    if x_axis and y_axis and x_axis in df.columns and y_axis in df.columns:
        grouped = df.groupby(x_axis)[y_axis].sum().reset_index()
        charts.append({
            "id": "bar_chart",
            "title": f"Sum of {y_axis} by {x_axis}",
            "type": "bar",
            "data": [{
                "x": list(grouped[x_axis]),
                "y": list(grouped[y_axis]),
                "type": "bar",
                "marker": {"color": "rgb(59, 130, 246)"}
            }],
            "layout": {
                "xaxis": {"title": x_axis},
                "yaxis": {"title": y_axis},
                "margin": {"t": 40, "b": 60, "l": 60, "r": 40}
            }
        })

    # 2. Line Chart (Trend over index or date)
    date_col = next((col for col in df.columns if "date" in col.lower() or "year" in col.lower()), None)
    if date_col and y_axis:
        grouped = df.groupby(date_col)[y_axis].mean().reset_index()
        charts.append({
            "id": "line_chart",
            "title": f"Average {y_axis} Trend over {date_col}",
            "type": "line",
            "data": [{
                "x": list(grouped[date_col].astype(str)),
                "y": list(grouped[y_axis]),
                "type": "scatter",
                "mode": "lines+markers",
                "line": {"color": "rgb(16, 185, 129)"}
            }],
            "layout": {
                "xaxis": {"title": date_col},
                "yaxis": {"title": y_axis}
            }
        })

    # 3. Pie Chart
    if x_axis and y_axis and x_axis in df.columns and y_axis in df.columns:
        grouped = df.groupby(x_axis)[y_axis].sum().reset_index().head(10)
        charts.append({
            "id": "pie_chart",
            "title": f"Distribution of {y_axis} by {x_axis} (Top 10)",
            "type": "pie",
            "data": [{
                "labels": list(grouped[x_axis]),
                "values": list(grouped[y_axis]),
                "type": "pie"
            }],
            "layout": {}
        })

    # 4. Scatter Plot (Numeric vs Numeric)
    if len(numeric_cols) >= 2:
        col_x = numeric_cols[0]
        col_y = numeric_cols[1]
        sample_df = df.head(500)  # limit payload size
        charts.append({
            "id": "scatter_plot",
            "title": f"Correlation Scatter: {col_x} vs {col_y}",
            "type": "scatter",
            "data": [{
                "x": list(sample_df[col_x]),
                "y": list(sample_df[col_y]),
                "mode": "markers",
                "type": "scatter",
                "marker": {"color": "rgb(236, 72, 153)", "size": 8}
            }],
            "layout": {
                "xaxis": {"title": col_x},
                "yaxis": {"title": col_y}
            }
        })

    # 5. Correlation Heatmap
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr().fillna(0)
        charts.append({
            "id": "correlation_heatmap",
            "title": "Pearson Correlation Heatmap",
            "type": "heatmap",
            "data": [{
                "z": corr_matrix.values.tolist(),
                "x": numeric_cols,
                "y": numeric_cols,
                "type": "heatmap",
                "colorscale": "Viridis"
            }],
            "layout": {
                "margin": {"t": 40, "b": 40, "l": 80, "r": 40}
            }
        })

    # 6. Box Plot (Outlier Distribution)
    if y_axis:
        charts.append({
            "id": "box_plot",
            "title": f"Outlier Range Distribution for {y_axis}",
            "type": "box",
            "data": [{
                "y": list(df[y_axis].dropna()),
                "type": "box",
                "boxpoints": "outliers",
                "marker": {"color": "rgb(139, 92, 246)"}
            }],
            "layout": {
                "yaxis": {"title": y_axis}
            }
        })

    return {
        "x_axis_options": text_cols + numeric_cols,
        "y_axis_options": numeric_cols,
        "charts": charts
    }
