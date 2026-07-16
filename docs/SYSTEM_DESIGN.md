# System Design – InsightFlow AI

## High-level overview

```
React (Vite) ──HTTP/JSON──► FastAPI ──────► PostgreSQL
                                │
                                ├──────────► Redis (job queue)
                                │
                          Celery Worker ──► Disk (files, reports)
```

## Components

**React frontend** — handles user sessions, file uploads, chart rendering, report downloads. Built with Vite and Tailwind.

**FastAPI backend** — REST API under `/api/v1/`. Handles auth, dataset management, analysis results, and report generation. Uses JWT for auth.

**PostgreSQL** — stores users, datasets, analysis history, reports, logs, notifications, and settings.

**Redis** — message broker for Celery background tasks.

**Celery worker** — processes datasets in the background so large files don't block the API.

**Disk storage** — uploaded files, cleaned files, and generated reports are saved to the local filesystem (or a volume in Docker).

## Auth flow

1. User logs in → backend returns JWT access token (60 min) + refresh token (7 days)
2. Frontend stores tokens in localStorage
3. Every request includes `Authorization: Bearer <token>`
4. On 401, the axios interceptor tries to refresh automatically
5. If refresh fails, user is redirected to login

## Data pipeline flow

1. File uploaded to `POST /api/v1/datasets/upload`
2. File saved to disk, Dataset record created in DB
3. Pipeline runs synchronously:
   - `clean_data()` — deduplication, null fill
   - `analyze_data()` — stats, quality score, risk score, outliers
   - `generate_insights()` — text insights from column data
   - `generate_charts()` — Plotly-compatible JSON chart specs
4. AnalysisHistory record saved with all results
5. Frontend polls `/api/v1/analysis/dataset/{id}` to get results
