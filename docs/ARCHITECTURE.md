# Architecture – InsightFlow AI

The app is split into three layers: API routes, services, and database. Nothing fancy, just keeping concerns separate so things are easy to change.

## Layers

```
┌─────────────────────────────────┐
│        API Routes (v1)          │
│  auth, datasets, analysis,      │
│  reports, settings              │
└───────────────┬─────────────────┘
                ▼
┌─────────────────────────────────┐
│           Services              │
│  data_cleaner, data_analyzer,   │
│  insight_service, pdf_generator │
└───────────────┬─────────────────┘
                ▼
┌─────────────────────────────────┐
│       Database / Storage        │
│  SQLAlchemy models, PostgreSQL  │
└─────────────────────────────────┘
```

### API Routes (`backend/app/api/v1/`)
Handles HTTP — validates input via Pydantic, calls into services, returns responses. No business logic here.

### Services (`backend/app/services/`)
Where the actual work happens. pandas operations, stat calculations, file generation. No FastAPI imports in here.

### Database (`backend/app/models/`, `backend/app/database/`)
SQLAlchemy ORM models and session management. All DB access goes through here.

## Background Jobs

Celery + Redis handles anything that's slow. Currently the analysis pipeline runs synchronously for small files, but the Celery worker is set up for offloading larger jobs.

## Request flow example (file upload)

```
POST /api/v1/datasets/upload
  → auth check (JWT)
  → save raw file to disk
  → run data_cleaner → data_analyzer → insight_service → chart_generator
  → save results to PostgreSQL
  → return dataset response
```
