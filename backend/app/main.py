import os
import sys
from pathlib import Path

# Resolve root imports if running inside the backend folder
BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles


# Versioned API Routers
from backend.app.api.v1.auth_router import router as auth_router_v1
from backend.app.api.v1.dataset_router import router as dataset_router_v1
from backend.app.api.v1.analysis_router import router as analysis_router_v1
from backend.app.api.v1.report_router import router as report_router_v1
from backend.app.api.v1.settings_router import router as settings_router_v1

# Middlewares & Handlers
from backend.app.core.logging_config import CorrelationIdMiddleware
from backend.app.core.security_middleware import SecurityHeadersMiddleware
from backend.app.core.exceptions import setup_exception_handlers

# Database
from backend.app.database.database import Base, engine

# Import models BEFORE create_all()
from backend.app.database.models import AnalysisHistory
from backend.app.database.user_model import User

app = FastAPI(
    title="InsightFlow AI",
    description="Data analytics platform for uploading, analyzing, and reporting on datasets.",
    version="1.0.0"
)

# -----------------------------
# Middlewares & Handlers Setup
# -----------------------------
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
setup_exception_handlers(app)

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
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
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


# Versioned API Routers (v1)
app.include_router(auth_router_v1, prefix="/api/v1")
app.include_router(dataset_router_v1, prefix="/api/v1")
app.include_router(analysis_router_v1, prefix="/api/v1")
app.include_router(report_router_v1, prefix="/api/v1")
app.include_router(settings_router_v1, prefix="/api/v1")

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