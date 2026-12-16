import logging
from typing import Any
from urllib.parse import urlparse

from fastapi import HTTPException, status
import httpx

from app.config import settings
from app.services.media import _process_and_store_bytes

logger = logging.getLogger(__name__)

ALLOWED_IMAGE_HOSTS = {
    "image.tmdb.org",
    "cdn.myanimelist.net",
    "myanimelist.net",
}


async def lookup_metadata(source: str, query: str) -> list[dict[str, Any]]:
    """Query Jikan (Anime) or TMDB (Movies/TV) for item metadata autofill."""
    clean_q = query.strip()
    if len(clean_q) < 2:
        return []

    src = source.strip().lower()
    if src == "jikan":
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    "https://api.jikan.moe/v4/anime",
                    params={"q": clean_q, "limit": 6, "sfw": "true"},
                )
                resp.raise_for_status()
                payload = resp.json()
        except httpx.HTTPError as exc:
            status_code = (
                exc.response.status_code
                if isinstance(exc, httpx.HTTPStatusError)
                else None
            )
            logger.warning(
                "Jikan API lookup failed (%s, status=%s)",
                type(exc).__name__,
                status_code,
            )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Jikan API lookup failed",
            ) from exc

        results: list[dict[str, Any]] = []
        for entry in payload.get("data", []):
            images = entry.get("images") or {}
            jpg = images.get("jpg") or {}
            image_url = jpg.get("large_image_url") or jpg.get("image_url")
            results.append(
                {
                    "title": (entry.get("title") or "").strip()[:200],
                    "description": (entry.get("synopsis") or "").strip()[:2000],
                    "image_url": image_url,
                    "year": entry.get("year"),
                    "source": "jikan",
                }
            )
        return [r for r in results if r["title"]]

    if src == "tmdb":
        if not settings.TMDB_API_KEY:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="TMDB API key is not configured on the server",
            )
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    "https://api.themoviedb.org/3/search/multi",
                    headers={"Authorization": f"Bearer {settings.TMDB_API_KEY}"},
                    params={
                        "query": clean_q,
                        "language": "ru-RU",
                        "include_adult": "false",
                    },
                )
                resp.raise_for_status()
                payload = resp.json()
        except httpx.HTTPError as exc:
            status_code = (
                exc.response.status_code
                if isinstance(exc, httpx.HTTPStatusError)
                else None
            )
            logger.warning(
                "TMDB API lookup failed (%s, status=%s)",
                type(exc).__name__,
                status_code,
            )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="TMDB API lookup failed",
            ) from exc

        results = []
        for entry in payload.get("results", [])[:6]:
            media_type = entry.get("media_type")
            if media_type not in ("movie", "tv"):
                continue
            title = (entry.get("title") or entry.get("name") or "").strip()[:200]
            poster = entry.get("poster_path")
            release = entry.get("release_date") or entry.get("first_air_date") or ""
            year = int(release[:4]) if len(release) >= 4 and release[:4].isdigit() else None
            results.append(
                {
                    "title": title,
                    "description": (entry.get("overview") or "").strip()[:2000],
                    "image_url": f"https://image.tmdb.org/t/p/w780{poster}"
                    if poster
                    else None,
                    "year": year,
                    "source": "tmdb",
                }
            )
        return [r for r in results if r["title"]]

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Unsupported metadata source. Use 'jikan' or 'tmdb'",
    )


async def download_remote_photo(photo_url: str) -> tuple[str, str]:
    """Safely stream-download and store a remote cover image from an allowlisted host."""
    clean_url = photo_url.strip()
    parsed = urlparse(clean_url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in ALLOWED_IMAGE_HOSTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Remote photo URL must use HTTPS from an allowlisted metadata provider",
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    buf = bytearray()
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=False) as client:
            async with client.stream("GET", clean_url) as resp:
                resp.raise_for_status()
                raw_len = resp.headers.get("content-length")
                if raw_len is not None:
                    try:
                        if int(raw_len) > max_bytes:
                            raise HTTPException(
                                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                                detail=f"Image exceeds maximum upload size of {settings.MAX_UPLOAD_SIZE_MB} MB",
                            )
                    except ValueError:
                        pass
                async for chunk in resp.aiter_bytes(65536):
                    buf.extend(chunk)
                    if len(buf) > max_bytes:
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail=f"Image exceeds maximum upload size of {settings.MAX_UPLOAD_SIZE_MB} MB",
                        )
    except HTTPException:
        raise
    except httpx.HTTPError as exc:
        status_code = (
            exc.response.status_code
            if isinstance(exc, httpx.HTTPStatusError)
            else None
        )
        logger.warning(
            "Failed to fetch remote cover image (%s, status=%s)",
            type(exc).__name__,
            status_code,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to fetch remote cover image",
        ) from exc

    return _process_and_store_bytes(bytes(buf))
