# Kockers Ratings

Street-culture community rating platform (`Closed_beta v0.2`) where users organize **Categories → Subcategories → Objects (with cover art)**, score anything across **7 weighted criteria** (`4.80–25.00`, 6 rank tiers from `dirt` to `diamond`), save favorites, and leave community reviews.

## Tech Stack

- **Backend:** Python 3.12+ / FastAPI, SQLAlchemy 2.0 (SQLite by default, PostgreSQL-ready via `DATABASE_URL`), Pydantic v2, PyJWT + bcrypt auth with token revocation, Pillow (`400x700` cover thumbnails), hybrid Redis / in-memory rate limiting, `SmartUniqueTitle` anti-duplicate validation.
- **Frontend:** Vue 3 (SPA), Vue Router 4, Tailwind CSS v4, Vite 7, Axios, `node-vibrant` (dynamic photo-driven page theming), self-hosted Syne / Space Grotesk / Space Mono typography, street-grunge / graffiti-sticker visual identity.

## Quick Start

### 1. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

- Swagger UI / OpenAPI docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/api/v1/health` (and `/up`)
- On first startup, the idempotent seeder populates 4 categories, 31 subcategories, 4 showcase items with generated cover art & thumbnails, sample ratings, and demo accounts:
  - Regular user: `demo@kockers.dev` / `password123`
  - Admin user: `admin@kockers.dev` / `admin12345`

### 2. Frontend (Vue 3 + Vite)

```powershell
cd frontend
npm install
npm run dev
```

- Dev server runs at `http://localhost:5173` and proxies `/api` and `/storage` to `http://127.0.0.1:8000`.
- For production build (`frontend/dist/`, automatically served by FastAPI on `http://127.0.0.1:8000`):

```powershell
cd frontend
npm run build
```

## Running Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
