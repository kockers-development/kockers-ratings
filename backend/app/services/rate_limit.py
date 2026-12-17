from collections import deque
import logging
import os
import threading
import time

from fastapi import HTTPException, Request
import redis
from redis.exceptions import RedisError

from app.config import settings

logger = logging.getLogger(__name__)

_memory_lock = threading.Lock()
_memory_store: dict[str, float] = {}
_memory_window_store: dict[str, tuple[deque[float], int]] = {}

_redis_lock = threading.Lock()
_redis_client: redis.Redis | None = None
_redis_url: str | None = None


def _get_redis_client() -> redis.Redis | None:
    """Return a cached Redis client singleton, reconnecting only if REDIS_URL changes."""
    global _redis_client, _redis_url
    url = settings.REDIS_URL
    if not url:
        return None
    with _redis_lock:
        if _redis_client is None or _redis_url != url:
            try:
                _redis_client = redis.from_url(
                    url,
                    socket_connect_timeout=1,
                    socket_timeout=1,
                    decode_responses=True,
                )
                _redis_url = url
            except Exception as exc:
                logger.warning("Invalid REDIS_URL configuration, disabling Redis client: %s", exc)
                _redis_client = None
                _redis_url = url
        return _redis_client


def clear_memory_locks() -> None:
    """Clear in-memory rate-limit locks and sliding windows (used in tests)."""
    with _memory_lock:
        _memory_store.clear()
        _memory_window_store.clear()


def get_client_ip(request: Request) -> str:
    """Extract client IP, honoring proxy headers on localhost, Vercel, or trusted reverse proxies."""
    client_host = request.client.host if request.client and request.client.host else ""
    if (
        client_host in {"127.0.0.1", "::1"}
        or settings.TRUST_PROXY_HEADERS
        or os.environ.get("VERCEL") == "1"
    ):
        real_ip = (request.headers.get("x-real-ip") or "").strip()
        if real_ip:
            return real_ip
        forwarded = (request.headers.get("x-forwarded-for") or "").strip()
        if forwarded:
            parts = [p.strip() for p in forwarded.split(",") if p.strip()]
            if parts:
                return parts[-1]
    return client_host or "unknown"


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


def _check_memory_window(key: str, limit: int, window_seconds: int) -> None:
    now = time.monotonic()
    cutoff = now - window_seconds
    with _memory_lock:
        entry = _memory_window_store.get(key)
        if entry is None:
            bucket: deque[float] = deque()
            _memory_window_store[key] = (bucket, window_seconds)
        else:
            bucket, _ = entry
            _memory_window_store[key] = (bucket, window_seconds)

        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= limit:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
            )
        bucket.append(now)

        if len(_memory_window_store) > 1024:
            stale = [
                k
                for k, (dq, win) in _memory_window_store.items()
                if not dq or dq[-1] <= now - win
            ]
            for k in stale:
                del _memory_window_store[k]


def check_rate_limit(key: str, ttl_seconds: int | None = None) -> None:
    """Enforce cooldown rate limit via Redis with thread-safe in-memory fallback."""
    if not settings.RATE_LIMIT_ENABLED:
        return

    ttl = settings.RATE_LIMIT_SECONDS if ttl_seconds is None else ttl_seconds
    if ttl <= 0:
        return

    client = _get_redis_client()
    if client is not None:
        try:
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


def check_rate_limit_window(key: str, limit: int, window_seconds: int) -> None:
    """Enforce a bounded request quota (`limit` per `window_seconds`) via Redis or memory."""
    if not settings.RATE_LIMIT_ENABLED:
        return
    if limit <= 0 or window_seconds <= 0:
        return

    client = _get_redis_client()
    if client is not None:
        try:
            count = int(client.incr(key))
            if count == 1 or client.ttl(key) == -1:
                client.expire(key, window_seconds)
            if count > limit:
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests. Please try again later.",
                )
            return
        except HTTPException:
            raise
        except RedisError as exc:
            logger.warning("Redis unavailable for windowed rate limiting, using memory fallback: %s", exc)

    _check_memory_window(key, limit, window_seconds)
