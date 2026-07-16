# InsightFlow AI – Project Overview

## What is this?

InsightFlow AI is a web app for analyzing spreadsheet data. You upload a CSV or Excel file, it cleans the data, runs statistical analysis, generates charts, and lets you download a report. Built with FastAPI on the backend and React on the frontend.

## Tech Stack

- **Backend**: FastAPI, Python (pandas, NumPy, Plotly), SQLAlchemy, PostgreSQL, Celery, Redis
- **Frontend**: React (Vite), Plotly.js, Tailwind CSS
- **Infra**: Docker Compose

## Project Structure

| Directory | What's in it |
|-----------|-------------|
| `backend/` | FastAPI app, data processing, API routes |
| `frontend/` | React UI — upload, dashboard, charts, reports |
| `data/` | Sample CSV files for testing |
| `docs/` | Architecture, API docs, DB schema, deployment guide |
| `notebooks/` | Exploratory data analysis notebooks |
| `reports/` | Generated PDF/HTML reports |
| `scripts/` | Utility scripts |
| `tests/` | Backend and frontend tests |
| `assets/` | Static images/icons |

## How data flows

1. User uploads a CSV/Excel file via the UI
2. Backend saves the file and runs the analysis pipeline:
   - `data_cleaner.py` — removes duplicates, fills nulls
   - `data_analyzer.py` — computes stats, quality score, risk score, outliers
   - `insight_service.py` — generates text insights from the data
   - `chart_generator.py` — builds Plotly chart specs
3. Results are saved to PostgreSQL
4. Frontend fetches and renders charts, insights, and metrics
5. User can download a PDF or Excel report

## Getting Started

```bash
# Backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` for the app. API runs on `http://localhost:8000`.
