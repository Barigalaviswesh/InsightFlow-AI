# Security – InsightFlow AI

## Passwords
Hashed with bcrypt via `passlib`. Plain text passwords are never stored.

## JWT Tokens
- Access tokens expire in 60 minutes, signed with HS256
- Refresh tokens expire in 7 days
- Secrets are loaded from environment variables (`JWT_SECRET_KEY`, `JWT_REFRESH_SECRET_KEY`)

## CORS
Only `localhost:5173` and `localhost:3000` are whitelisted. No wildcard origins.

## Role-based access
Two roles: `Admin` and `User`. The first registered account becomes Admin. Admin-only endpoints are protected via the `get_current_admin_user` dependency.

## SQL injection
Not possible — all DB queries go through SQLAlchemy's ORM. No raw SQL strings.

## XSS
Frontend uses React JSX which escapes output by default. Security headers (CSP, X-Frame-Options, X-XSS-Protection, etc.) are added by `SecurityHeadersMiddleware`.

## Rate limiting
`slowapi` limits requests per IP. Default is 60 requests/minute.

## Soft deletes
Users and datasets are never hard-deleted from the database. Records get a `deleted_at` timestamp and queries filter them out.
