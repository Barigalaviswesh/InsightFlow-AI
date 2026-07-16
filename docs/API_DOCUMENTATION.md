# API Reference – InsightFlow AI

Base URL: `http://localhost:8000`  
Swagger UI: `http://localhost:8000/docs`

All protected routes need a JWT bearer token:
```
Authorization: Bearer <access_token>
```

---

## Auth — `/api/v1/auth`

### POST `/register`
Create a new account.
```json
{
  "username": "viswesh",
  "email": "viswesh@example.com",
  "password": "yourpassword"
}
```
Returns the created user object.

### POST `/login`
Log in. Sends form data (not JSON).
```
Content-Type: application/x-www-form-urlencoded
username=viswesh&password=yourpassword
```
Returns:
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer",
  "user": { "id": 1, "username": "viswesh", "email": "..." }
}
```

### POST `/refresh-token`
Get a new access token using the refresh token.
```json
{ "refresh_token": "..." }
```

### GET `/me`
Get the currently logged-in user's info. Requires auth.

### POST `/change-password`
Change password. Requires auth.
```json
{ "old_password": "...", "new_password": "..." }
```

---

## Datasets — `/api/v1/datasets`

### POST `/upload`
Upload a CSV or Excel file. Requires auth.
```
Content-Type: multipart/form-data
file: <binary>
```
Triggers the full analysis pipeline on upload.

### GET `/`
List your datasets. Supports pagination and search.
- `?page=1&limit=10&search=sales`

### DELETE `/{dataset_id}`
Soft-delete a dataset.

### POST `/{dataset_id}/restore`
Restore a soft-deleted dataset.

---

## Analysis — `/api/v1/analysis`

### GET `/dataset/{dataset_id}`
Get analysis results for a dataset (quality score, insights, stats, etc.).

### GET `/dataset/{dataset_id}/charts`
Get Plotly chart specs for the dataset. Optional `?x_axis=` and `?y_axis=` params.

---

## Reports — `/api/v1/reports`

### POST `/generate`
Generate a report for a dataset.
- `?dataset_id=1&report_type=PDF` (PDF, EXCEL, or HTML)

### GET `/{report_id}/download`
Download a generated report file. Requires auth — uses axios, not window.open.

---

## Settings — `/api/v1/settings`

### GET `/`
Get your current settings (theme, notifications).

### PUT `/`
Update settings.
```json
{ "theme": "dark", "notifications_enabled": true }
```
