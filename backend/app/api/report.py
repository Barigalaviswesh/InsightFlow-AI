from fastapi import APIRouter
from backend.app.reports.pdf_generator import generate_pdf

router = APIRouter(prefix="/report", tags=["Report"])


@router.post("/generate")
async def generate_report(data: dict):

    summary = data["summary"]
    insights = data["insights"]

    pdf = generate_pdf(summary, insights)

    return {
        "message": "PDF Generated Successfully",
        "pdf": pdf
    }