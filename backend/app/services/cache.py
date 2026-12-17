import json
import logging
import threading
import time
from typing import Any

from fastapi import Response
from fastapi.encoders import jsonable_encoder
from redis.exceptions import RedisError

from app.config import settings
from app.services.rate_limit import _get_redis_client

logger = logging.getLogger("kockers.cache")

_CACHE_PREFIX = "kr:cache:"
_MAX_MEMORY_ENTRIES = 512

_cache_lock = threading.Lock()
_memory_cache: dict[str, tuple[float, str]] = {}


def _full_key(key: str) -> str:
    return f"{_CACHE_PREFIX}{key}"


def clear_cache() -> None:
    """Clear in-memory cache entries (and matching Redis keys if configured)."""
    with _cache_lock:
        _memory_cache.clear()
    client = _get_redis_client()
    if client is not None:
        try:
            batch: list[str] = []
            for k in client.scan_iter(match=f"{_CACHE_PREFIX}*", count=200):
                batch.append(k)
                if len(batch) >= 200:
                    client.delete(*batch)
                    batch.clear()
            if batch:
                client.delete(*batch)
        except RedisError as exc:
            logger.warning("Redis cache clear failed: %s", exc)


def cache_get_json(key: str) -> Any | None:
    """Retrieve a cached JSON-decoded value by key from Redis or in-memory TTL cache."""
    full = _full_key(key)
    client = _get_redis_client()
    if client is not None:
        try:
            raw = client.get(full)
            if raw is not None:
                return json.loads(raw)
        except (RedisError, ValueError, TypeError) as exc:
            logger.warning("Redis cache get failed for %s: %s", key, exc)

    now = time.monotonic()
    with _cache_lock:
        entry = _memory_cache.get(full)
        if entry is None:
            return None
        expires_at, raw = entry
        if expires_at <= now:
            del _memory_cache[full]
            return None
        try:
            return json.loads(raw)
        except (ValueError, TypeError):
            del _memory_cache[full]
            return None


def cache_set_json(key: str, value: Any, ttl_seconds: int | None = None) -> None:
    """Store a JSON-serializable value in Redis (with TTL) and/or in-memory fallback."""
    ttl = settings.CACHE_TTL_SECONDS if ttl_seconds is None else ttl_seconds
    if ttl <= 0:
        return

    try:
        serialized = json.dumps(jsonable_encoder(value), ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        logger.warning("Failed to serialize cache payload for %s: %s", key, exc)
        return

    full = _full_key(key)
    client = _get_redis_client()
    if client is not None:
        try:
            client.set(full, serialized, ex=ttl)
            return
        except RedisError as exc:
            logger.warning("Redis cache set failed for %s: %s", key, exc)

    now = time.monotonic()
    with _cache_lock:
        if len(_memory_cache) >= _MAX_MEMORY_ENTRIES:
            expired = [k for k, (exp, _) in _memory_cache.items() if exp <= now]
            for k in expired:
                del _memory_cache[k]
            if len(_memory_cache) >= _MAX_MEMORY_ENTRIES:
                # Evict oldest inserted key
                oldest_key = next(iter(_memory_cache), None)
                if oldest_key is not None:
                    del _memory_cache[oldest_key]
        _memory_cache[full] = (now + ttl, serialized)


def cache_invalidate_prefix(prefix: str) -> None:
    """Invalidate all cached keys starting with `prefix` in Redis and in-memory cache."""
    full_prefix = _full_key(prefix)
    with _cache_lock:
        matching = [k for k in _memory_cache if k.startswith(full_prefix)]
        for k in matching:
            del _memory_cache[k]

    client = _get_redis_client()
    if client is not None:
        try:
            batch: list[str] = []
            for k in client.scan_iter(match=f"{full_prefix}*", count=200):
                batch.append(k)
                if len(batch) >= 200:
                    client.delete(*batch)
                    batch.clear()
            if batch:
                client.delete(*batch)
        except RedisError as exc:
            logger.warning("Redis cache invalidation failed for %s: %s", prefix, exc)


def set_public_cache_headers(
    response: Response,
    is_authenticated: bool,
    max_age: int = 30,
    swr: int = 120,
) -> None:
    """Set CDN/browser Cache-Control and Vary headers based on auth state."""
    if is_authenticated:
        response.headers["Cache-Control"] = "private, no-store"
    else:
        response.headers["Cache-Control"] = (
            f"public, s-maxage={max_age}, stale-while-revalidate={swr}"
        )
    existing_vary = response.headers.get("Vary")
    if existing_vary:
        parts = [p.strip() for p in existing_vary.split(",") if p.strip()]
        if "Authorization" not in parts:
            parts.append("Authorization")
            response.headers["Vary"] = ", ".join(parts)
    else:
        response.headers["Vary"] = "Authorization"
