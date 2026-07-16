# Changelog – InsightFlow AI

## [1.1.0] – 2026-07-16

### Added
- JWT auth with access and refresh token rotation
- New database schema — `users`, `datasets`, `analysis_history`, `reports`, `settings`, `activity_logs`, `audit_logs`, `notifications` with soft-delete support
- Background task support via Celery + Redis
- Excel export using `openpyxl` with styled headers and auto column widths
- Global HTTP and validation error handlers
- Security headers middleware (CSP, X-Frame-Options, etc.)
- Rate limiting via `slowapi`
- Sidebar nav, auth context, and Plotly interactive charts on the frontend
- Docker setup for backend, Celery worker, and React/Nginx frontend

### Changed
- Replaced static matplotlib PNG charts with Plotly JSON specs for interactive browser rendering
- Reorganized backend into API / Services / Database layers
