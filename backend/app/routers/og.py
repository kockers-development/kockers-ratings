from collections import OrderedDict
import hashlib
import threading
import time

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.catalog import Item
from app.models.rating import Rating
from app.models.user import User
from app.services.og_card import render_rating_og, render_user_og
from app.services.ranking import get_items_rating_stats, get_rank_icon
from app.services.rate_limit import check_rate_limit_window, get_client_ip

router = APIRouter(prefix="/api/v1/og", tags=["OpenGraph"])

_OG_CACHE_MAX_ENTRIES = 256
_OG_CACHE_TTL_SECONDS = 600
_og_cache_lock = threading.Lock()
_og_cache: OrderedDict[tuple[str, str, str], tuple[float, bytes]] = OrderedDict()


def _version_digest(*parts: object) -> str:
    joined = "|".join(str(p) for p in parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def _get_cached_og(key: tuple[str, str, str]) -> bytes | None:
    now = time.monotonic()
    with _og_cache_lock:
        entry = _og_cache.get(key)
        if entry is None:
            return None
        expires_at, payload = entry
        if expires_at <= now:
            del _og_cache[key]
            return None
        _og_cache.move_to_end(key)
        return payload


def _set_cached_og(key: tuple[str, str, str], payload: bytes) -> None:
    expires_at = time.monotonic() + _OG_CACHE_TTL_SECONDS
    with _og_cache_lock:
        _og_cache[key] = (expires_at, payload)
        _og_cache.move_to_end(key)
        while len(_og_cache) > _OG_CACHE_MAX_ENTRIES:
            _og_cache.popitem(last=False)


@router.get("/rating/{rating_id}.png")
def og_rating_card(
    rating_id: str,
    request: Request,
    db: Session = Depends(get_db),
) -> Response:
    check_rate_limit_window(
        f"og:ip:{get_client_ip(request)}", limit=30, window_seconds=60
    )
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(
            joinedload(Rating.user),
            joinedload(Rating.item).joinedload(Item.photo),
        )
    )
    if (
        rating is None
        or rating.is_hidden
        or (rating.user and rating.user.is_shadowbanned)
        or (rating.item and rating.item.is_hidden)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )

    cover = rating.item.photo.thumbnail_path if rating.item and rating.item.photo else None
    title = rating.item.title if rating.item else "Kockers Rating"
    score = float(rating.result)
    rank = get_rank_icon(score)
    username = rating.user.username if rating.user else "critic"
    version = _version_digest(
        rating.updated_at or rating.created_at,
        round(score, 2),
        rating.description or "",
        title,
        cover or "",
        username,
    )
    cache_key = ("rating", rating.id, version)
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_rating_og(
            title=title,
            score=score,
            rank=rank,
            username=username,
            excerpt=rating.description,
            cover_rel_path=cover,
        )
        _set_cached_og(cache_key, png)

    return Response(
        content=png,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.get("/item/{item_id}.png")
def og_item_card(
    item_id: str,
    request: Request,
    db: Session = Depends(get_db),
) -> Response:
    check_rate_limit_window(
        f"og:ip:{get_client_ip(request)}", limit=30, window_seconds=60
    )
    item = db.scalar(
        select(Item)
        .where(Item.id == item_id, Item.is_hidden.is_(False))
        .options(joinedload(Item.photo))
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )
    stats = get_items_rating_stats(db, [item.id])[item.id]
    cover = item.photo.thumbnail_path if item.photo else None
    version = _version_digest(
        item.title,
        item.description,
        cover or "",
        stats.avg_result,
        stats.ratings_count,
        stats.icon,
    )
    cache_key = ("item", item.id, version)
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_rating_og(
            title=item.title,
            score=stats.avg_result,
            rank=stats.icon,
            username=f"{stats.ratings_count} ratings",
            excerpt=item.description,
            cover_rel_path=cover,
            badge_text="KOCKERS // ITEM",
            footer_label=f"{stats.ratings_count} RATINGS",
        )
        _set_cached_og(cache_key, png)

    return Response(
        content=png,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.get("/user/{username}.png")
def og_user_card(
    username: str,
    request: Request,
    db: Session = Depends(get_db),
) -> Response:
    check_rate_limit_window(
        f"og:ip:{get_client_ip(request)}", limit=30, window_seconds=60
    )
    user = db.scalar(
        select(User).where(func.lower(User.username) == username.strip().lower())
    )
    if user is None or user.is_shadowbanned:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    row = db.execute(
        select(func.count(Rating.id), func.coalesce(func.avg(Rating.result), 0.0)).where(
            Rating.user_id == user.id, Rating.is_hidden.is_(False)
        )
    ).one()
    ratings_count = int(row[0] or 0)
    avg_score = round(float(row[1] or 0.0), 2)
    version = _version_digest(
        user.username,
        user.card_theme,
        ratings_count,
        avg_score,
        user.bio or "",
        user.avatar_url or "",
    )
    cache_key = ("user", user.id, version)
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_user_og(
            username=user.username,
            card_theme=user.card_theme,
            ratings_count=ratings_count,
            avg_score=avg_score,
            bio=user.bio,
            avatar_url=user.avatar_url,
        )
        _set_cached_og(cache_key, png)

    return Response(
        content=png,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=3600"},
    )
