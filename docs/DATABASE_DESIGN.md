# Database Design – InsightFlow AI

Using PostgreSQL with SQLAlchemy ORM. All models are in `backend/app/models/models.py`.

## Tables

### `users`
Stores user accounts.
- `id`, `username`, `email`, `hashed_password`
- `role` — `"Admin"` or `"User"` (first registered user becomes Admin)
- `is_active`, `is_verified`
- `created_at`, `updated_at`, `deleted_at` (soft delete)

### `datasets`
Tracks uploaded files.
- `id`, `filename`, `original_name`, `file_size`, `file_format`
- `raw_file_path`, `cleaned_file_path`
- `owner_id` → FK to `users`
- `is_cleaned`, `dataset_metadata` (JSON — column names/types)
- `created_at`, `updated_at`, `deleted_at` (soft delete)

### `analysis_history`
Stores analysis results for each dataset.
- `id`, `dataset_id` → FK to `datasets`, `owner_id` → FK to `users`
- `rows`, `columns`, `missing_values`, `duplicate_rows`
- `quality_score`, `risk_score`
- `summary_stats`, `outliers`, `correlation_matrix`, `insights`, `recommendations` — all JSON columns
- `created_at`

### `reports`
Tracks generated report files.
- `id`, `dataset_id` → FK, `owner_id` → FK
- `report_type` — `"PDF"`, `"EXCEL"`, `"HTML"`
- `file_path`, `status`, `created_at`

### `activity_logs`
User action history.
- `id`, `user_id` → FK, `action`, `ip_address`, `user_agent`, `created_at`

### `notifications`
In-app notifications.
- `id`, `user_id` → FK, `title`, `message`, `is_read`, `notification_type`, `created_at`

### `audit_logs`
Tracks sensitive changes (password updates, etc.).
- `id`, `user_id` → FK, `target_table`, `action`, `old_values`, `new_values`, `created_at`

### `settings`
Per-user preferences.
- `id`, `user_id` → FK (unique), `theme`, `notifications_enabled`, `created_at`, `updated_at`

## Relationships

```
users ──1:N──► datasets ──1:N──► analysis_history
     ├──1:N──► reports
     ├──1:N──► activity_logs
     ├──1:N──► notifications
     ├──1:N──► audit_logs
     └──1:1──► settings
```

All foreign keys use `ON DELETE CASCADE`. Soft deletes are done via `deleted_at` — queries filter `WHERE deleted_at IS NULL`.
