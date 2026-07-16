# InsightFlow AI

A data analytics web app where you can upload CSV or Excel files, get automatic analysis, view charts, and download reports.

## What it does

- Upload CSV or Excel datasets
- Auto-cleans and profiles the data (missing values, duplicates, outliers)
- Generates quality and risk scores
- Shows interactive charts (bar, line, scatter, histogram, heatmap)
- Downloads PDF or Excel reports
- JWT-based auth with access + refresh tokens

## Tech Stack

**Backend:** FastAPI, SQLAlchemy, PostgreSQL, Celery, Redis, pandas, reportlab, openpyxl  
**Frontend:** React (Vite), Tailwind CSS, Plotly.js, React Router

## Running locally

### With Docker (easiest)
```bash
docker-compose up --build
```
- Frontend: `http://localhost:80`
- Backend API: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`

### Manual setup

**Backend:**
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`, backend on `http://localhost:8000`.

## Docs

See the `docs/` folder for architecture, API reference, database schema, deployment, and security notes.
