from fastapi import APIRouter, UploadFile, File
import shutil
import os

from backend.app.utils.file_reader import read_file
from backend.app.services.data_analyzer import analyze_data
from backend.app.services.data_cleaner import clean_data
from backend.app.charts.chart_generator import generate_charts
from backend.app.services.insight_service import generate_insights
from backend.app.database.crud import save_analysis

router = APIRouter(prefix="/upload", tags=["Upload"])

UPLOAD_FOLDER = "backend/app/uploads"
CLEANED_FOLDER = "backend/app/uploads/cleaned"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CLEANED_FOLDER, exist_ok=True)


@router.post("/")
async def upload_file(file: UploadFile = File(...)):

    # Save uploaded file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Read file
    df = read_file(file_path)

    # Analyze data
    summary = analyze_data(df)

    # Clean data
    cleaned_df, cleaning_report = clean_data(df)

    charts = generate_charts(cleaned_df)
    insights = generate_insights(cleaned_df)
    
    save_analysis(
    summary,
    file.filename,
    insights
 )

    # Save cleaned file
    cleaned_path = os.path.join(
        CLEANED_FOLDER,
        f"cleaned_{file.filename}"
    )

    cleaned_df.to_csv(cleaned_path, index=False)

    # Return response
    return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "analysis": summary,
        "cleaning_report": cleaning_report,
        "cleaned_file": f"/uploads/cleaned/cleaned_{file.filename}",
        "generated_charts": charts,
        "generated_insights": insights
    }