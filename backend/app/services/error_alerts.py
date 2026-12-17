from datetime import datetime, timedelta, timezone
import hashlib
import logging
import re
import threading
import time
import traceback
from typing import Iterable

from fastapi import BackgroundTasks, Request
from redis.exceptions import RedisError
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import database
from app.config import settings
from app.models.monitoring import ErrorAlertDedup
from app.models.user import User
from app.services.mailer import send_error_alert_email
from app.services.rate_limit import _get_redis_client
from app.services.security import decode_token, ensure_utc

logger = logging.getLogger("kockers.alerts")

_SENSITIVE_QUERY_MARKERS = (
    "pass",
    "token",
    "secret",
    "key",
    "auth",
    "cookie",
    "code",
    "signature",
)

_MAX_TRACEBACK_LINES = 30
_MAX_DETAILS_CHARS = 4000
_MAX_QUERY_CHARS = 500
_MAX_UA_CHARS = 250
_MAX_MEMORY_ENTRIES = 512

_URL_CREDS_RE = re.compile(r"(://[^:@/\s]+):([^@/\s]+)@")
_BEARER_RE = re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)
_SQL_PARAMS_RE = re.compile(r"\[parameters:\s*[^\]]*\]", re.IGNORECASE)

_memory_lock = threading.Lock()
_memory_dedup: dict[str, tuple[float, int]] = {}


def _redact_sensitive_text(text: str) -> str:
    if not text:
        return ""
    cleaned = _URL_CREDS_RE.sub(r"\1:[REDACTED]@", text)
    cleaned = _BEARER_RE.sub("Bearer [REDACTED]", cleaned)
    cleaned = _SQL_PARAMS_RE.sub("[parameters: [REDACTED]]", cleaned)
    return cleaned


def clear_error_alert_memory() -> None:
    with _memory_lock:
        _memory_dedup.clear()


def is_alerts_active() -> bool:
    return settings.APP_ENV.lower() == "production" and bool(settings.ERROR_ALERTS_ENABLED)


def is_mail_configured() -> bool:
    if (settings.RESEND_API_KEY or "").strip():
        return True
    return bool(
        (settings.SMTP_HOST or "").strip()
        and (settings.SMTP_USER or "").strip()
        and settings.SMTP_PASSWORD
    )


def sanitize_query_params(items: Iterable[tuple[str, str]]) -> str:
    parts: list[str] = []
    for raw_key, raw_val in items:
        key = str(raw_key)
        lower_key = key.lower()
        if any(marker in lower_key for marker in _SENSITIVE_QUERY_MARKERS):
            parts.append(f"{key}=[REDACTED]")
        else:
            parts.append(f"{key}={str(raw_val)[:120]}")
    return "&".join(parts)[:_MAX_QUERY_CHARS]


def _extract_top_app_frame(exc: BaseException) -> str:
    tb = exc.__traceback__
    if tb is None:
        return "unknown:0"
    frames = traceback.extract_tb(tb)
    if not frames:
        return "unknown:0"
    for frame in reversed(frames):
        normalized = frame.filename.replace("\\", "/")
        if "/app/" in normalized and not normalized.endswith("/services/error_handling.py"):
            idx = normalized.rfind("/app/")
            return f"{normalized[idx + 1:]}:{frame.lineno}"
    last = frames[-1]
    return f"{last.filename.replace('\\', '/').rsplit('/', 1)[-1]}:{last.lineno}"


def build_backend_fingerprint(method: str, route_label: str, exc: BaseException) -> str:
    frame_sig = _extract_top_app_frame(exc)
    raw = f"be|{method.upper()}|{route_label}|{type(exc).__name__}|{frame_sig}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_frontend_fingerprint(
    route: str,
    error_name: str,
    stack: str | None,
    message: str,
) -> str:
    anchor = ""
    if stack:
        for line in stack.splitlines():
            clean = line.strip()
            if clean:
                anchor = clean
                break
    if not anchor:
        anchor = message.strip()
    raw = f"fe|{route.strip()}|{error_name.strip()}|{anchor[:120]}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _format_traceback(exc: BaseException) -> str:
    lines = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)).splitlines()
    clipped = lines[-_MAX_TRACEBACK_LINES:]
    return _redact_sensitive_text("\n".join(clipped))[:_MAX_DETAILS_CHARS]


def _should_send_memory(fingerprint: str, dedup_seconds: int) -> tuple[bool, int]:
    now = time.monotonic()
    with _memory_lock:
        entry = _memory_dedup.get(fingerprint)
        if entry is not None:
            expires_at, suppressed = entry
            if expires_at > now:
                _memory_dedup[fingerprint] = (expires_at, suppressed + 1)
                return False, 0
            _memory_dedup[fingerprint] = (now + dedup_seconds, 0)
            return True, suppressed

        if len(_memory_dedup) >= _MAX_MEMORY_ENTRIES:
            expired = [k for k, (exp, _) in _memory_dedup.items() if exp <= now]
            for key in expired:
                del _memory_dedup[key]
            if len(_memory_dedup) >= _MAX_MEMORY_ENTRIES:
                oldest = min(_memory_dedup, key=lambda k: _memory_dedup[k][0])
                del _memory_dedup[oldest]

        _memory_dedup[fingerprint] = (now + dedup_seconds, 0)
        return True, 0


def _release_dedup_slot(fingerprint: str, backend_used: str) -> None:
    if backend_used == "redis":
        redis_client = _get_redis_client()
        if redis_client is not None:
            try:
                redis_client.delete(f"kr:err_alert:{fingerprint}")
            except RedisError:
                pass
    elif backend_used == "db":
        try:
            with database.SessionLocal() as db:
                db.execute(delete(ErrorAlertDedup).where(ErrorAlertDedup.fingerprint == fingerprint))
                db.commit()
        except Exception:
            pass
    elif backend_used == "memory":
        with _memory_lock:
            _memory_dedup.pop(fingerprint, None)


def _acquire_alert_slot(fingerprint: str, incident_id: str, title: str) -> tuple[bool, int, str, bool]:
    dedup_seconds = max(0, int(settings.ERROR_ALERT_DEDUP_SECONDS))
    if dedup_seconds == 0:
        return True, 0, "none", True

    redis_client = _get_redis_client()
    if redis_client is not None:
        key = f"kr:err_alert:{fingerprint}"
        cnt_key = f"kr:err_alert_cnt:{fingerprint}"
        try:
            acquired = redis_client.set(key, incident_id, ex=dedup_seconds, nx=True)
            if not acquired:
                redis_client.incr(cnt_key)
                redis_client.expire(cnt_key, dedup_seconds * 4)
                return False, 0, "redis", True
            raw_count = redis_client.get(cnt_key)
            if raw_count is not None:
                redis_client.delete(cnt_key)
            return True, int(raw_count or 0), "redis", True
        except RedisError as exc:
            logger.warning("Redis unavailable for error alert dedup, falling back to DB: %s", exc)

    now = datetime.now(timezone.utc)
    for attempt in range(2):
        try:
            with database.SessionLocal() as db:
                stmt = select(ErrorAlertDedup).where(ErrorAlertDedup.fingerprint == fingerprint)
                if db.get_bind().dialect.name != "sqlite":
                    stmt = stmt.with_for_update()
                row = db.scalars(stmt).first()
                if row is not None:
                    elapsed = (now - ensure_utc(row.last_sent_at)).total_seconds()
                    if elapsed < dedup_seconds:
                        row.occurrences_since_alert += 1
                        row.last_incident_id = incident_id[:16]
                        db.commit()
                        return False, 0, "db", True
                    suppressed = max(0, row.occurrences_since_alert - 1)
                    row.last_sent_at = now
                    row.occurrences_since_alert = 1
                    row.last_incident_id = incident_id[:16]
                    row.sample_title = title[:240]
                    db.execute(
                        delete(ErrorAlertDedup).where(
                            ErrorAlertDedup.last_sent_at < now - timedelta(days=7)
                        )
                    )
                    db.commit()
                    return True, suppressed, "db", True

                db.add(
                    ErrorAlertDedup(
                        fingerprint=fingerprint,
                        last_sent_at=now,
                        occurrences_since_alert=1,
                        last_incident_id=incident_id[:16],
                        sample_title=title[:240],
                    )
                )
                try:
                    db.commit()
                    return True, 0, "db", True
                except IntegrityError:
                    db.rollback()
                    if attempt == 0:
                        continue
                    return False, 0, "db", True
        except (SQLAlchemyError, Exception) as exc:
            if attempt == 0 and database.is_missing_schema_error(exc):
                try:
                    with database.SessionLocal() as init_db:
                        ErrorAlertDedup.__table__.create(bind=init_db.get_bind(), checkfirst=True)
                    continue
                except Exception as create_exc:
                    logger.warning("Failed to create error_alert_dedup table: %s", create_exc)
            logger.warning("DB unavailable for error alert dedup, falling back to memory: %s", exc)
            break

    allowed, suppressed = _should_send_memory(fingerprint, dedup_seconds)
    return allowed, suppressed, "memory", False


def should_send_alert(fingerprint: str, incident_id: str, title: str) -> tuple[bool, int]:
    allowed, suppressed, _, _ = _acquire_alert_slot(fingerprint, incident_id, title)
    return allowed, suppressed


def resolve_admin_alert_recipients(*, use_db: bool = True) -> list[str]:
    candidates: list[str] = []
    if use_db:
        try:
            with database.SessionLocal() as db:
                emails = db.scalars(
                    select(User.email).where(
                        User.role == "admin",
                        User.approval_status == "approved",
                    )
                ).all()
                candidates.extend(str(email) for email in emails if email)
        except Exception as exc:
            logger.warning("Failed to load admin emails from DB for alert, using env fallback: %s", exc)

    candidates.extend(settings.ERROR_ALERT_EMAILS or [])
    if settings.ADMIN_EMAIL:
        candidates.append(settings.ADMIN_EMAIL)

    unique: list[str] = []
    seen: set[str] = set()
    for raw in candidates:
        clean = str(raw or "").strip().lower()
        if not clean or "@" not in clean or clean in seen:
            continue
        seen.add(clean)
        unique.append(clean)
    return unique


def _format_user_label(user: User | None) -> str:
    if user is None:
        return "Гость"
    return f"@{user.username} ({user.email}, id={user.id})"


def _extract_user_id_from_request(request: Request) -> str | None:
    auth_header = (request.headers.get("authorization") or "").strip()
    if not auth_header.lower().startswith("bearer "):
        return None
    token = auth_header[7:].strip()
    if not token:
        return None
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            return None
        user_id = str(payload.get("sub") or "").strip()
        return user_id or None
    except Exception:
        return None


def _resolve_user_label(user_id: str | None, *, use_db: bool = True) -> str:
    if not user_id:
        return "Гость"
    if use_db:
        try:
            with database.SessionLocal() as db:
                user = db.get(User, user_id)
                if user is not None:
                    return _format_user_label(user)
        except Exception:
            pass
    return f"user_id={user_id}"


def _deliver_error_alert(
    *,
    fingerprint: str,
    incident_id: str,
    source: str,
    title: str,
    occurred_at_utc: str,
    method_and_path: str,
    user_id: str | None,
    user_agent: str,
    query_summary: str,
    details_text: str,
) -> None:
    try:
        allowed, suppressed_count, backend_used, db_ok = _acquire_alert_slot(
            fingerprint,
            incident_id,
            title,
        )
        if not allowed:
            logger.info("Error alert [%s] suppressed by dedup window", incident_id)
            return

        recipients = resolve_admin_alert_recipients(use_db=db_ok)
        if not recipients:
            _release_dedup_slot(fingerprint, backend_used)
            logger.warning("Error alert [%s] skipped: no admin recipients resolved", incident_id)
            return

        user_label = _resolve_user_label(user_id, use_db=db_ok)
        delivered = False
        for recipient in recipients:
            try:
                if send_error_alert_email(
                    recipient,
                    incident_id=incident_id,
                    source=source,
                    title=title,
                    occurred_at_utc=occurred_at_utc,
                    method_and_path=method_and_path,
                    user_label=user_label,
                    user_agent=user_agent,
                    query_summary=query_summary,
                    details_text=details_text,
                    suppressed_count=suppressed_count,
                ):
                    delivered = True
            except Exception as exc:
                logger.warning("Failed sending error alert [%s] to %s: %s", incident_id, recipient, exc)
        if not delivered:
            _release_dedup_slot(fingerprint, backend_used)
    except Exception as exc:
        logger.warning("Unhandled error inside alert delivery for [%s]: %s", incident_id, exc)


def schedule_backend_error_alert(
    *,
    incident_id: str,
    exc: BaseException,
    request: Request,
    background_tasks: BackgroundTasks,
) -> bool:
    path = request.url.path or "/"
    if path.rstrip("/") == "/api/v1/client-errors":
        return False

    route = request.scope.get("route")
    route_template = getattr(route, "path", None) or path
    title = _redact_sensitive_text(f"{type(exc).__name__}: {str(exc)[:180]}".strip(": "))

    if not is_alerts_active():
        logger.error(
            "Backend alert skipped (APP_ENV=%s, enabled=%s) [%s] %s %s: %s",
            settings.APP_ENV,
            settings.ERROR_ALERTS_ENABLED,
            incident_id,
            request.method,
            path,
            title,
        )
        return False

    if not is_mail_configured():
        logger.warning("Backend alert [%s] skipped: mail transport is not configured", incident_id)
        return False

    fingerprint = build_backend_fingerprint(request.method, route_template, exc)
    occurred_at_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    user_id = _extract_user_id_from_request(request)
    user_agent = (request.headers.get("user-agent") or "").strip()[:_MAX_UA_CHARS]
    query_summary = sanitize_query_params(request.query_params.multi_items())
    details_text = _format_traceback(exc)

    background_tasks.add_task(
        _deliver_error_alert,
        fingerprint=fingerprint,
        incident_id=incident_id,
        source="Backend 500",
        title=title,
        occurred_at_utc=occurred_at_utc,
        method_and_path=f"{request.method} {path}",
        user_id=user_id,
        user_agent=user_agent,
        query_summary=query_summary,
        details_text=details_text,
    )
    return True


def schedule_frontend_error_alert(
    *,
    incident_id: str,
    error_name: str,
    message: str,
    stack: str | None,
    route: str,
    component: str | None,
    release: str | None,
    request: Request,
    background_tasks: BackgroundTasks,
) -> bool:
    title = f"{error_name}: {message}"[:200]

    if not is_alerts_active():
        logger.error(
            "Frontend alert skipped (APP_ENV=%s, enabled=%s) [%s] %s: %s",
            settings.APP_ENV,
            settings.ERROR_ALERTS_ENABLED,
            incident_id,
            route,
            title,
        )
        return False

    if not is_mail_configured():
        logger.warning("Frontend alert [%s] skipped: mail transport is not configured", incident_id)
        return False

    fingerprint = build_frontend_fingerprint(route, error_name, stack, message)
    occurred_at_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    user_id = _extract_user_id_from_request(request)
    user_agent = (request.headers.get("user-agent") or "").strip()[:_MAX_UA_CHARS]

    detail_parts = [f"{error_name}: {message}"]
    if component:
        detail_parts.append(f"Component: {component}")
    if release:
        detail_parts.append(f"Release: {release}")
    if stack:
        detail_parts.append("")
        detail_parts.append(stack)
    details_text = "\n".join(detail_parts)[:_MAX_DETAILS_CHARS]

    background_tasks.add_task(
        _deliver_error_alert,
        fingerprint=fingerprint,
        incident_id=incident_id,
        source="Frontend Crash",
        title=title,
        occurred_at_utc=occurred_at_utc,
        method_and_path=f"SPA {route}",
        user_id=user_id,
        user_agent=user_agent,
        query_summary="",
        details_text=details_text,
    )
    return True
