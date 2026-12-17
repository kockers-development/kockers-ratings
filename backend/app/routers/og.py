from collections import OrderedDict
import hashlib
import html
import re
import threading
import time
from urllib.parse import quote, unquote, urlsplit

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.database import get_db
from app.models.catalog import Category, Item, Subcategory
from app.models.rating import Rating
from app.models.social import Collection, CollectionItem
from app.models.user import User
from app.services.og_card import (
    render_collection_og,
    render_rating_og,
    render_site_og,
    render_user_og,
    strip_markdown,
)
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
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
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
    subcat = rating.item.subcategory if rating.item else None
    cat = subcat.category if subcat else None
    category_name = cat.name if cat else None
    subcategory_name = subcat.name if subcat else None
    criteria = {
        "idea": rating.idea,
        "quality": rating.quality,
        "emotion": rating.emotion,
        "structure": rating.structure,
        "meaning": rating.meaning,
        "re_experience": rating.re_experience,
        "impression": rating.impression,
    }
    score = float(rating.result)
    rank = get_rank_icon(score)
    username = rating.user.username if rating.user else "critic"
    version = _version_digest(
        "v2",
        rating.updated_at or rating.created_at,
        round(score, 2),
        rating.description or "",
        title,
        cover or "",
        username,
        category_name or "",
        subcategory_name or "",
        *criteria.values(),
    )
    cache_key = ("v2:rating", rating.id, version)
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_rating_og(
            title=title,
            score=score,
            rank=rank,
            username=username,
            excerpt=rating.description,
            cover_rel_path=cover,
            category_name=category_name,
            subcategory_name=subcategory_name,
            criteria=criteria,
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
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )
    stats = get_items_rating_stats(db, [item.id])[item.id]
    cover = item.photo.thumbnail_path if item.photo else None
    subcat = item.subcategory
    cat = subcat.category if subcat else None
    category_name = cat.name if cat else None
    subcategory_name = subcat.name if subcat else None

    has_ratings = stats.ratings_count > 0
    item_score = stats.avg_result if has_ratings else None
    item_rank = stats.icon if has_ratings else "unrated"
    item_criteria = stats.avg_attributes if has_ratings else None

    version = _version_digest(
        "v2",
        item.title,
        item.description,
        cover or "",
        category_name or "",
        subcategory_name or "",
        item_score if item_score is not None else "unrated",
        stats.ratings_count,
        item_rank,
        stats.avg_attributes.model_dump() if has_ratings else "",
    )
    cache_key = ("v2:item", item.id, version)
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_rating_og(
            title=item.title,
            score=item_score,
            rank=item_rank,
            username=f"{stats.ratings_count}",
            excerpt=item.description,
            cover_rel_path=cover,
            badge_text="KOCKERS // Объект",
            category_name=category_name,
            subcategory_name=subcategory_name,
            criteria=item_criteria,
            ratings_count=stats.ratings_count,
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
        "v2",
        user.username,
        user.card_theme,
        ratings_count,
        avg_score,
        user.bio or "",
        user.avatar_url or "",
    )
    cache_key = ("v2:user", user.id, version)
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


@router.get("/site.png")
def og_site_card(
    request: Request,
    title: str | None = Query(default=None, max_length=120),
    subtitle: str | None = Query(default=None, max_length=180),
) -> Response:
    """Render branded 1200x630 OpenGraph card for the site or catalog sections."""
    check_rate_limit_window(
        f"og:ip:{get_client_ip(request)}", limit=30, window_seconds=60
    )
    clean_title = title.strip() if title and title.strip() else None
    clean_sub = subtitle.strip() if subtitle and subtitle.strip() else None
    version = _version_digest("v2", clean_title or "", clean_sub or "")
    cache_key = ("v2:site", version, "")
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_site_og(title=clean_title, subtitle=clean_sub)
        _set_cached_og(cache_key, png)

    return Response(
        content=png,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.get("/collection/{collection_id}.png")
def og_collection_card(
    collection_id: str,
    request: Request,
    db: Session = Depends(get_db),
) -> Response:
    """Render 1200x630 OpenGraph card for a public collection."""
    check_rate_limit_window(
        f"og:ip:{get_client_ip(request)}", limit=30, window_seconds=60
    )
    col = db.scalar(
        select(Collection)
        .where(Collection.id == collection_id)
        .options(
            joinedload(Collection.user),
            joinedload(Collection.entries)
            .joinedload(CollectionItem.item)
            .joinedload(Item.photo),
        )
    )
    if (
        col is None
        or not col.is_public
        or (col.user and col.user.is_shadowbanned)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found"
        )

    visible_entries = [
        e
        for e in sorted(col.entries, key=lambda entry: (entry.position, entry.created_at))
        if e.item is not None and not e.item.is_hidden
    ]
    cover = None
    for entry in visible_entries:
        if entry.item and entry.item.photo and entry.item.photo.thumbnail_path:
            cover = entry.item.photo.thumbnail_path
            break

    username = col.user.username if col.user else "critic"
    version = _version_digest(
        "v2",
        col.updated_at or col.created_at,
        col.title,
        col.description or "",
        col.kind,
        len(visible_entries),
        cover or "",
        username,
    )
    cache_key = ("v2:collection", col.id, version)
    png = _get_cached_og(cache_key)
    if png is None:
        png = render_collection_og(
            title=col.title,
            username=username,
            items_count=len(visible_entries),
            kind=col.kind,
            description=col.description,
            cover_rel_path=cover,
        )
        _set_cached_og(cache_key, png)

    return Response(
        content=png,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=3600"},
    )


def _normalize_og_path(raw_path: str) -> str:
    parsed = urlsplit(raw_path or "/")
    clean = re.sub(r"/+", "/", "/" + (parsed.path or "").lstrip("/"))
    if clean != "/" and clean.endswith("/"):
        clean = clean.rstrip("/")
    return clean or "/"


def _resolve_og_base_url(request: Request) -> str:
    if settings.PUBLIC_BASE_URL and settings.PUBLIC_BASE_URL.strip():
        return settings.PUBLIC_BASE_URL.strip().rstrip("/")
    return str(request.base_url).rstrip("/")


def build_og_metadata(path: str, base_url: str, db: Session) -> dict[str, str]:
    """Resolve OpenGraph title, description, image_url, and canonical URL for any SPA route."""
    clean_base = base_url.rstrip("/")
    clean_path = _normalize_og_path(path)
    parts = [unquote(p) for p in clean_path.split("/") if p]

    default_meta = {
        "title": "Kockers Ratings — Оцени всё по шкале 1.00–25.00",
        "description": "Оценки по 7 критериям, 6 рангов от Dirt до Diamond, коллекции и обзоры комьюнити.",
        "image_url": f"{clean_base}/og-site.png?v=2",
        "url": f"{clean_base}{clean_path}",
        "site_name": "Kockers Ratings",
    }

    if not parts:
        return default_meta

    # /u/{username}
    if len(parts) == 2 and parts[0] == "u":
        username = parts[1].strip()
        user = db.scalar(
            select(User).where(
                func.lower(User.username) == username.lower(),
                User.is_shadowbanned.is_(False),
            )
        )
        if user is not None:
            return {
                **default_meta,
                "title": f"@{user.username} — Kockers Ratings",
                "description": user.bio or f"Профиль критика @{user.username} на Kockers Ratings",
                "image_url": f"{clean_base}/api/v1/og/user/{quote(user.username)}.png",
            }
        return default_meta

    # /share/rating/{rating_id}
    if len(parts) == 3 and parts[0] == "share" and parts[1] == "rating":
        rating_id = parts[2].strip()
        rating = db.scalar(
            select(Rating)
            .where(Rating.id == rating_id, Rating.is_hidden.is_(False))
            .options(joinedload(Rating.user), joinedload(Rating.item))
        )
        if (
            rating is not None
            and rating.item is not None
            and not rating.item.is_hidden
            and not (rating.user and rating.user.is_shadowbanned)
        ):
            rank = get_rank_icon(float(rating.result)).upper()
            author = rating.user.username if rating.user else "critic"
            return {
                **default_meta,
                "title": f"{rating.item.title} — {float(rating.result):.2f}/25 ({rank})",
                "description": rating.description
                or f"Оценка от @{author} на Kockers Ratings",
                "image_url": f"{clean_base}/api/v1/og/rating/{quote(rating.id)}.png",
            }
        return default_meta

    # /collections/{collection_id}
    if len(parts) == 2 and parts[0] == "collections":
        collection_id = parts[1].strip()
        col = db.scalar(
            select(Collection)
            .where(Collection.id == collection_id, Collection.is_public.is_(True))
            .options(joinedload(Collection.user))
        )
        if col is not None and not (col.user and col.user.is_shadowbanned):
            author = f"@{col.user.username}" if col.user else "critic"
            kind_ru = "Тирлист" if col.kind == "tierlist" else "Коллекция"
            return {
                **default_meta,
                "title": f"{col.title} — {kind_ru} {author} | Kockers Ratings",
                "description": col.description or f"{kind_ru} от {author} на Kockers Ratings",
                "image_url": f"{clean_base}/api/v1/og/collection/{quote(col.id)}.png",
            }
        return default_meta

    # /categories/{cat_id}/{sub_id}/{item_id}/rate
    if parts[0] == "categories" and len(parts) in (4, 5) and (len(parts) == 4 or parts[4] == "rate"):
        item_id = parts[3].strip()
        item = db.scalar(
            select(Item)
            .where(Item.id == item_id, Item.is_hidden.is_(False))
            .options(joinedload(Item.subcategory).joinedload(Subcategory.category))
        )
        if item is not None:
            subcat = item.subcategory
            cat = subcat.category if subcat else None
            if (
                subcat is not None
                and subcat.status == "approved"
                and not subcat.is_hidden
                and cat is not None
                and cat.status == "approved"
                and not cat.is_hidden
            ):
                stats = get_items_rating_stats(db, [item.id])[item.id]
                rank = stats.icon.upper()
                title = (
                    f"{item.title} — {stats.avg_result:.2f}/25 ({rank})"
                    if stats.ratings_count > 0
                    else f"{item.title} — Kockers Ratings"
                )
                return {
                    **default_meta,
                    "title": title,
                    "description": item.description or f"Оцени «{item.title}» на Kockers Ratings",
                    "image_url": f"{clean_base}/api/v1/og/item/{quote(item.id)}.png",
                }
        return default_meta

    # /categories/{cat_id}/{sub_id}
    if parts[0] == "categories" and len(parts) == 3:
        sub_id = parts[2].strip()
        subcat = db.scalar(
            select(Subcategory)
            .where(
                Subcategory.id == sub_id,
                Subcategory.status == "approved",
                Subcategory.is_hidden.is_(False),
            )
            .options(joinedload(Subcategory.category))
        )
        if (
            subcat is not None
            and subcat.category is not None
            and subcat.category.status == "approved"
            and not subcat.category.is_hidden
        ):
            cat_name = subcat.category.name
            return {
                **default_meta,
                "title": f"{subcat.name} ({cat_name}) — Kockers Ratings",
                "description": f"Объекты и оценки в подкатегории «{subcat.name}».",
                "image_url": (
                    f"{clean_base}/api/v1/og/site.png"
                    f"?title={quote(subcat.name)}&subtitle={quote(cat_name)}"
                ),
            }
        return default_meta

    # /categories/{cat_id}
    if parts[0] == "categories" and len(parts) == 2:
        cat_id = parts[1].strip()
        cat = db.scalar(
            select(Category).where(
                Category.id == cat_id,
                Category.status == "approved",
                Category.is_hidden.is_(False),
            )
        )
        if cat is not None:
            return {
                **default_meta,
                "title": f"{cat.name} — Каталог Kockers Ratings",
                "description": f"Подкатегории и объекты раздела «{cat.name}».",
                "image_url": f"{clean_base}/api/v1/og/site.png?title={quote(cat.name)}",
            }
        return default_meta

    return default_meta


def render_og_preview_html(meta: dict[str, str]) -> str:
    """Render a minimal clean HTML page with OpenGraph and Twitter meta tags."""
    clean_desc = strip_markdown(meta.get("description", ""))
    if len(clean_desc) > 220:
        clean_desc = clean_desc[:219].rstrip() + "…"

    safe_title = html.escape(meta.get("title", "Kockers Ratings"), quote=True)
    safe_desc = html.escape(clean_desc, quote=True)
    safe_img = html.escape(meta.get("image_url", ""), quote=True)
    safe_url = html.escape(meta.get("url", ""), quote=True)
    safe_site = html.escape(meta.get("site_name", "Kockers Ratings"), quote=True)

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <title>{safe_title}</title>
  <meta name="description" content="{safe_desc}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{safe_site}" />
  <meta property="og:title" content="{safe_title}" />
  <meta property="og:description" content="{safe_desc}" />
  <meta property="og:image" content="{safe_img}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:url" content="{safe_url}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{safe_title}" />
  <meta name="twitter:description" content="{safe_desc}" />
  <meta name="twitter:image" content="{safe_img}" />
</head>
<body>
  <main>
    <h1>{safe_title}</h1>
    <p>{safe_desc}</p>
  </main>
</body>
</html>"""


@router.get("/preview", include_in_schema=False)
def og_preview(
    request: Request,
    path: str = Query(default="/", max_length=500),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Return an HTML document with dynamic OpenGraph meta tags for any route path."""
    base_url = _resolve_og_base_url(request)
    meta = build_og_metadata(path, base_url, db)
    return HTMLResponse(content=render_og_preview_html(meta))
