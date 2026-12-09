import logging
import threading
import time

from fastapi import HTTPException
import redis
from redis.exceptions import RedisError

from app.config import settings

logger = logging.getLogger(__name__)

_memory_lock = threading.Lock()
_memory_store: dict[str, float] = {}


def clear_memory_locks() -> None:
    """Clear in-memory rate-limit locks (used in tests)."""
    with _memory_lock:
        _memory_store.clear()


def _check_memory_limit(key: str, ttl: int) -> None:
    now = time.monotonic()
    with _memory_lock:
        expired_keys = [k for k, exp in _memory_store.items() if exp <= now]
        for k in expired_keys:
            del _memory_store[k]

        if key in _memory_store:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait before creating another entry.",
            )
        _memory_store[key] = now + ttl


def check_rate_limit(key: str, ttl_seconds: int | None = None) -> None:
    """Enforce cooldown rate limit via Redis with thread-safe in-memory fallback."""
    if not settings.RATE_LIMIT_ENABLED:
        return

    ttl = settings.RATE_LIMIT_SECONDS if ttl_seconds is None else ttl_seconds
    if ttl <= 0:
        return

    if settings.REDIS_URL:
        try:
            client = redis.from_url(
                settings.REDIS_URL,
                socket_connect_timeout=1,
                socket_timeout=1,
                decode_responses=True,
            )
            acquired = client.set(key, "1", ex=ttl, nx=True)
            if not acquired:
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests. Please wait before creating another entry.",
                )
            return
        except HTTPException:
            raise
        except RedisError as exc:
            logger.warning("Redis unavailable for rate limiting, using memory fallback: %s", exc)

    _check_memory_limit(key, ttl)
