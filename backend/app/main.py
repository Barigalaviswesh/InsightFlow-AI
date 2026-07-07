import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.api.upload import router as upload_router
from backend.app.api.dashboard import router as dashboard_router
from backend.app.api.report import router as report_router
from backend.app.api.history import router as history_router

# Database
from backend.app.database.database import Base, engine

# Import models BEFORE create_all()
from backend.app.database.models import AnalysisHistory
from backend.app.database.user_model import User

app = FastAPI(
    title="InsightFlow AI",
    description="AI Powered Data Analytics Platform",
    version="1.0.0"
)

# -----------------------------
# Create Database Tables
# -----------------------------
Base.metadata.create_all(bind=engine)

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Create folders
# -----------------------------
os.makedirs("backend/app/static", exist_ok=True)
os.makedirs("backend/app/uploads", exist_ok=True)
os.makedirs("backend/app/uploads/cleaned", exist_ok=True)
os.makedirs("backend/app/reports/generated", exist_ok=True)

# -----------------------------
# Static Files
# -----------------------------
app.mount(
    "/static",
    StaticFiles(directory="backend/app/static"),
    name="static"
)

app.mount(
    "/uploads",
    StaticFiles(directory="backend/app/uploads"),
    name="uploads"
)

app.mount(
    "/reports",
    StaticFiles(directory="backend/app/reports/generated"),
    name="reports"
)

# -----------------------------
# Routers
# -----------------------------
app.include_router(upload_router)
app.include_router(dashboard_router)
app.include_router(report_router)
app.include_router(history_router)

# -----------------------------
# Root
# -----------------------------
@app.get("/")
def root():
    return {
        "project": "InsightFlow AI",
        "version": "1.0.0",
        "developer": "Barigala Viswesh",
        "status": "Running Successfully"
    }

# -----------------------------
# Health
# -----------------------------
@app.get("/health")
def health():
    return {
        "status": "Healthy",
        "server": "Running"
    }