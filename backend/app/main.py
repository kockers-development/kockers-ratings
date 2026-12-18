from contextlib import asynccontextmanager
import html
import logging
import os
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from app.config import BACKEND_DIR, INSECURE_SECRET_KEYS, settings
from app.database import (
    Base,
    SessionLocal,
    engine,
    ensure_schema_upgrades,
    is_missing_schema_error,
    recover_schema_if_needed,
)
import app.models  # noqa: F401
from app.routers import (
    api_health_router,
    auth_router,
    categories_router,
    client_errors_router,
    collections_router,
    creators_router,
    edit_requests_router,
    favorites_router,
    items_router,
    metadata_router,
    moderation_router,
    notifications_router,
    og_router,
    ratings_router,
    reports_router,
    root_health_router,
    seasons_router,
    subcategories_router,
    users_router,
    wrapped_router,
)
from app.routers.og import build_og_metadata, render_og_preview_html
from app.services.error_handling import UnhandledExceptionMiddleware
from app.services.media import ensure_storage_dirs
from app.services.og_card import strip_markdown
from app.services.security import purge_expired_revoked_tokens
from app.services.seeder import seed_database

logger = logging.getLogger("kockers")

_CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob: https://*.public.blob.vercel-storage.com https://image.tmdb.org https://cdn.myanimelist.net https://myanimelist.net; "
    "font-src 'self' data:; "
    "connect-src 'self' https://*.public.blob.vercel-storage.com; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)


def _build_allowed_hosts() -> list[str]:
    hosts = list(settings.allowed_hosts_list)
    if os.environ.get("VERCEL") == "1":
        hosts.append("*.vercel.app")
    if not hosts:
        return ["localhost", "127.0.0.1", "testserver"]
    return list(dict.fromkeys(hosts))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.validate_runtime_security()
    if settings.APP_ENV.lower() != "production" and (
        not settings.SECRET_KEY
        or settings.SECRET_KEY in INSECURE_SECRET_KEYS
        or len(settings.SECRET_KEY.encode("utf-8")) < 32
    ):
        logger.warning(
            "Using weak or default SECRET_KEY in %s mode. Set a strong SECRET_KEY in .env.",
            settings.APP_ENV,
        )
    ensure_storage_dirs()
    if settings.RUN_SCHEMA_SYNC_ON_START:
        Base.metadata.create_all(bind=engine)
        ensure_schema_upgrades(engine)
    with SessionLocal() as db:
        try:
            seed_database(db)
            purge_expired_revoked_tokens(db)
        except Exception as exc:
            if not is_missing_schema_error(exc):
                raise
            db.rollback()
            logger.warning(
                "Missing DB schema during startup; running safe schema recovery and retrying startup tasks."
            )
            recover_schema_if_needed(engine)
            seed_database(db)
            purge_expired_revoked_tokens(db)
    yield


_MAX_SCHEMA_RECOVERY_BODY_BYTES = 65536


class SchemaRecoveryMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        buffered_messages: list[dict] = []
        buffered_bytes = 0
        can_replay = True
        response_started = False

        async def capturing_receive():
            nonlocal buffered_bytes, can_replay
            message = await receive()
            if message.get("type") == "http.request" and can_replay:
                body = message.get("body", b"")
                buffered_bytes += len(body)
                if buffered_bytes <= _MAX_SCHEMA_RECOVERY_BODY_BYTES:
                    buffered_messages.append(message)
                else:
                    can_replay = False
                    buffered_messages.clear()
            return message

        async def tracking_send(message):
            nonlocal response_started
            if message.get("type") == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, capturing_receive, tracking_send)
        except Exception as exc:
            if response_started or not is_missing_schema_error(exc):
                raise
            recovered = recover_schema_if_needed(engine)
            if not recovered or not can_replay:
                raise
            replay_queue = list(buffered_messages)

            async def replay_receive():
                if replay_queue:
                    return replay_queue.pop(0)
                return await receive()

            await self.app(scope, replay_receive, send)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    openapi_url=None if settings.docs_disabled else "/openapi.json",
    docs_url=None if settings.docs_disabled else "/docs",
    redoc_url=None if settings.docs_disabled else "/redoc",
    lifespan=lifespan,
)

app.add_middleware(SchemaRecoveryMiddleware)
app.add_middleware(UnhandledExceptionMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Requested-With"],
    expose_headers=["X-Incident-Id"],
)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=_build_allowed_hosts(),
)


@app.middleware("http")
async def security_and_storage_headers(request: Request, call_next):
    """Apply security headers globally and CORS headers for `/storage` assets."""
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
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), microphone=(), geolocation=(), payment=()",
    )
    response.headers.setdefault("Content-Security-Policy", _CSP_POLICY)
    if (
        settings.APP_ENV.lower() == "production"
        or request.url.scheme == "https"
    ):
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )
    if request.url.path.startswith("/storage"):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Cross-Origin-Resource-Policy"] = "cross-origin"
    return response


app.include_router(root_health_router)
app.include_router(api_health_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(categories_router)
app.include_router(subcategories_router)
app.include_router(items_router)
app.include_router(ratings_router)
app.include_router(favorites_router)
app.include_router(collections_router)
app.include_router(creators_router)
app.include_router(notifications_router)
app.include_router(reports_router)
app.include_router(edit_requests_router)
app.include_router(moderation_router)
app.include_router(metadata_router)
app.include_router(og_router)
app.include_router(seasons_router)
app.include_router(wrapped_router)
app.include_router(client_errors_router)

try:
    storage_dir = ensure_storage_dirs()
    if storage_dir.is_dir():
        app.mount("/storage", StaticFiles(directory=str(storage_dir)), name="storage")
    else:
        logger.warning(
            "Storage directory %s is missing; /storage static mount disabled",
            storage_dir,
        )
except Exception as exc:
    logger.warning("Could not mount /storage static files: %s", exc)

FRONTEND_DIST_DIR = BACKEND_DIR.parent / "frontend" / "dist"
_RE_EXISTING_SOCIAL_META = re.compile(
    r'<meta\s+[^>]*(?:property=["\']og:[^"\']+["\']|name=["\']twitter:[^"\']+["\'])[^>]*>\s*',
    re.IGNORECASE,
)


def _inject_og_tags(
    index_html: str,
    title: str,
    description: str,
    image_url: str,
    url: str | None = None,
) -> str:
    clean_desc = strip_markdown(description)
    if len(clean_desc) > 220:
        clean_desc = clean_desc[:219].rstrip() + "…"
    safe_title = html.escape(title, quote=True)
    safe_desc = html.escape(clean_desc, quote=True)
    safe_img = html.escape(image_url, quote=True)
    url_meta = f'<meta property="og:url" content="{html.escape(url, quote=True)}" />\n' if url else ""
    og_block = (
        f'<meta property="og:type" content="website" />\n'
        f'<meta property="og:site_name" content="Kockers Ratings" />\n'
        f'<meta property="og:title" content="{safe_title}" />\n'
        f'<meta property="og:description" content="{safe_desc}" />\n'
        f'<meta property="og:image" content="{safe_img}" />\n'
        f'<meta property="og:image:width" content="1200" />\n'
        f'<meta property="og:image:height" content="630" />\n'
        f"{url_meta}"
        f'<meta name="twitter:card" content="summary_large_image" />\n'
        f'<meta name="twitter:title" content="{safe_title}" />\n'
        f'<meta name="twitter:description" content="{safe_desc}" />\n'
        f'<meta name="twitter:image" content="{safe_img}" />\n'
        "</head>"
    )
    cleaned_html = _RE_EXISTING_SOCIAL_META.sub("", index_html)
    return cleaned_html.replace("</head>", og_block, 1)


if FRONTEND_DIST_DIR.is_dir() and (FRONTEND_DIST_DIR / "index.html").is_file():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str, request: Request):
    first_segment = full_path.split("/", 1)[0]
    if first_segment in {"api", "storage", "docs", "openapi.json", "redoc", "up"}:
        raise HTTPException(status_code=404, detail="Not Found")

    base_url = settings.PUBLIC_BASE_URL.strip().rstrip("/") or str(request.base_url).rstrip("/")
    index_path = FRONTEND_DIST_DIR / "index.html"
    if FRONTEND_DIST_DIR.is_dir() and index_path.is_file():
        dist_root = FRONTEND_DIST_DIR.resolve()
        if full_path:
            candidate = (dist_root / full_path).resolve()
            if candidate.is_relative_to(dist_root) and candidate.is_file():
                return FileResponse(candidate)

        with SessionLocal() as db:
            meta = build_og_metadata(f"/{full_path}", base_url, db)
        raw = index_path.read_text(encoding="utf-8")
        return HTMLResponse(
            _inject_og_tags(
                raw,
                title=meta["title"],
                description=meta["description"],
                image_url=meta["image_url"],
                url=meta["url"],
            )
        )

    with SessionLocal() as db:
        meta = build_og_metadata(f"/{full_path}", base_url, db)
    return HTMLResponse(render_og_preview_html(meta))
