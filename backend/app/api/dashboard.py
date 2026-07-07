from fastapi import APIRouter
import os

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/")
async def dashboard():

    chart_folder = "backend/app/static/charts"

    charts = []

    if os.path.exists(chart_folder):
        charts = os.listdir(chart_folder)

    return {
        "project": "InsightFlow AI",
        "status": "Ready",
        "charts": charts
    }