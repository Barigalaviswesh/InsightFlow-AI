# Deployment Guide – InsightFlow AI

## Local (Docker Compose)

The easiest way to run everything:
```bash
docker-compose up --build
```
This spins up PostgreSQL, Redis, the FastAPI backend, Celery worker, and the React frontend behind Nginx.

---

## Cloud Deployment

### 1. Database (Neon PostgreSQL)
1. Sign up at [neon.tech](https://neon.tech) and create a database
2. Copy the connection string and set it as `DATABASE_URL`:
   ```
   DATABASE_URL=postgresql://user:pass@host/insightflow_ai?sslmode=require
   ```

### 2. Backend (Render)
1. Create a new Web Service on Render, point it to your repo
2. Runtime: Python 3
3. Build command: `pip install -r backend/requirements.txt`
4. Start command: `uvicorn backend.app.main:app --host 0.0.0.0 --port 8000`
5. Add environment variables:
   - `DATABASE_URL`
   - `JWT_SECRET_KEY`
   - `JWT_REFRESH_SECRET_KEY`
   - `REDIS_URL`

### 3. Frontend (Vercel)
1. Add a project on Vercel, set root directory to `frontend/`
2. Framework: Vite
3. Build command: `npm run build`
4. Output directory: `dist`
5. Add a `vercel.json` for client-side routing:
   ```json
   {
     "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
   }
   ```
6. Set `VITE_API_BASE_URL` env variable to your Render backend URL

### 4. Update CORS
Once deployed, update `allow_origins` in `backend/app/main.py` to include your Vercel frontend URL.
