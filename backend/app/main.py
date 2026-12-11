from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from app.config import BACKEND_DIR, settings
from app.database import Base, SessionLocal, engine, ensure_schema_upgrades
import app.models  # noqa: F401
from app.routers import (
    api_health_router,
    auth_router,
    categories_router,
    favorites_router,
    items_router,
    ratings_router,
    root_health_router,
    subcategories_router,
)
from app.services.media import ensure_storage_dirs
from app.services.seeder import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_storage_dirs()
    Base.metadata.create_all(bind=engine)
    ensure_schema_upgrades(engine)
    with SessionLocal() as db:
        seed_database(db)
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def storage_cors_headers(request: Request, call_next):
    """Ensure `/storage` responses always include `Access-Control-Allow-Origin: *` for node-vibrant."""
    if request.url.path.startswith("/storage") and request.method == "OPTIONS":
        return Response(
            status_code=204,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "Cross-Origin-Resource-Policy": "cross-origin",
            },
        )
    response = await call_next(request)
    if request.url.path.startswith("/storage"):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Cross-Origin-Resource-Policy"] = "cross-origin"
    return response


app.include_router(root_health_router)
app.include_router(api_health_router)
app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(subcategories_router)
app.include_router(items_router)
app.include_router(ratings_router)
app.include_router(favorites_router)

storage_dir = ensure_storage_dirs()
app.mount("/storage", StaticFiles(directory=str(storage_dir)), name="storage")

FRONTEND_DIST_DIR = BACKEND_DIR.parent / "frontend" / "dist"
if FRONTEND_DIST_DIR.is_dir() and (FRONTEND_DIST_DIR / "index.html").is_file():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    _dist_root = FRONTEND_DIST_DIR.resolve()

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        first_segment = full_path.split("/", 1)[0]
        if first_segment in {"api", "storage", "docs", "openapi.json", "redoc", "up"}:
            raise HTTPException(status_code=404, detail="Not Found")

        if full_path:
            candidate = (_dist_root / full_path).resolve()
            if candidate.is_relative_to(_dist_root) and candidate.is_file():
                return FileResponse(candidate)

        return FileResponse(_dist_root / "index.html")
