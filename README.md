# Kockers Ratings

Street-culture community rating platform (`v0.2.0`) where users organize **Categories → Subcategories → Objects (with cover art)**, score anything across **7 weighted criteria** (`1.00–25.00`, 6 rank tiers from `dirt` to `diamond`), save favorites, build collections, and leave community reviews.

## Tech Stack

- **Backend:** Python 3.12+ / FastAPI, SQLAlchemy 2.0 (PostgreSQL via `psycopg[binary]` in production, SQLite default for local development), Pydantic v2, PyJWT + bcrypt auth with token revocation, Pillow (`400x700` cover thumbnails, `320x320` avatars, `1200x630` OG cards), Vercel Blob media storage (with local disk fallback), hybrid Redis / in-memory rate limiting, `SmartUniqueTitle` anti-duplicate validation.
- **Frontend:** Vue 3 (SPA), Vue Router 4, Tailwind CSS v4, Vite 7, Axios, `node-vibrant` (dynamic photo-driven page theming), self-hosted Syne / Space Grotesk / Space Mono / Unbounded typography, street-grunge / graffiti-sticker visual identity.

## Quick Start (Local Development)

### 1. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

- Copy `backend/.env.example` to `backend/.env` and configure `APP_ENV=development` (or set a strong `SECRET_KEY >= 32 bytes` in production) and `DATABASE_URL` (e.g., `sqlite:///./kockers.db` locally or PostgreSQL in production).
- Health check: `http://127.0.0.1:8000/api/v1/health` (and `/up`).
- On startup with `SEED_CATALOG_ON_START=true`, the idempotent seeder populates the 4 base categories and 31 subcategories.
- **Initial admin bootstrap:** set `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and `ADMIN_USERNAME` (default `"admin"`) in the environment to create the initial administrator account automatically on startup. No demo accounts or sample items are seeded.

### 2. Frontend (Vue 3 + Vite)

```powershell
cd frontend
npm install
npm run dev
```

- Dev server runs at `http://localhost:5173` and proxies `/api` and `/storage` to `http://127.0.0.1:8000`.
- For production build (`frontend/dist/`, also served by FastAPI when running standalone):

```powershell
cd frontend
npm run build
```

## Production Deployment (Vercel + PostgreSQL + Vercel Blob)

This repository is configured for **Vercel Services** (Beta) via `vercel.json`:

- `frontend`: Vite SPA rooted in `frontend/` with SPA catch-all rewrite to `/index.html`.
- `backend`: FastAPI ASGI service rooted in `backend/` (`entrypoint: "app.main:app"`), handling `/api/(.*)` and `/up`.

### Required Production Environment Variables

- `APP_ENV="production"`
- `SECRET_KEY`: random secret at least 32 bytes long.
- `DATABASE_URL`: PostgreSQL connection string (`postgres://...` and `postgresql://...` are automatically normalized to `postgresql+psycopg://`, using `pool_pre_ping=True` and `NullPool` on Vercel Serverless).
- `BLOB_READ_WRITE_TOKEN`: Vercel Blob read-write token for storing covers, thumbnails, and avatars publicly on `*.public.blob.vercel-storage.com`.
- `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_USERNAME`: credentials for idempotent creation of the initial admin user.
- `PUBLIC_BASE_URL` (optional): canonical public origin for OpenGraph image URLs, CORS, and `TrustedHostMiddleware` (`VERCEL_URL`, `VERCEL_PROJECT_PRODUCTION_URL`, and `*.vercel.app` on Vercel are allowed automatically).
- `TRUST_PROXY_HEADERS=true` (also auto-enabled when `VERCEL=1`).
- `REDIS_URL` (optional): Redis / Upstash URL for distributed rate limiting.

### CI/CD (GitHub Actions)

`.github/workflows/ci.yml` runs:

1. `backend`: Python 3.12 + `pip install -r backend/requirements.txt` + `pytest -v`.
2. `frontend`: Node 22 + `npm ci` + `npm run build`.
3. `deploy`: pushes to `main` deploy to Vercel using `vercel pull`, `vercel build --prod`, and `vercel deploy --prebuilt --prod` when `VERCEL_TOKEN`, `VERCEL_ORG_ID`, and `VERCEL_PROJECT_ID` secrets are configured.

## Running Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
