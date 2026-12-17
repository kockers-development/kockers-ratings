from datetime import datetime, timedelta, timezone
import json
from typing import Any, Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from sqlalchemy import Numeric, cast, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import (
    ensure_not_frozen,
    get_optional_user,
    require_moderator,
)
from app.models.catalog import Item, Photo, Subcategory
from app.models.moderation import AuditLog
from app.models.rating import Rating
from app.models.user import User
from app.schemas.catalog import ItemOut, ItemSearchResponse
from app.services.cache import (
    cache_get_json,
    cache_invalidate_prefix,
    cache_set_json,
    set_public_cache_headers,
)
from app.services.catalog_presenter import build_items_out
from app.services.media import delete_photo_files, save_uploaded_photo
from app.services.metadata_lookup import download_remote_photo
from app.services.progression import handle_item_created
from app.services.rate_limit import check_rate_limit_window
from app.services.security import ensure_utc
from app.services.smart_unique import ensure_smart_unique_title

router = APIRouter(prefix="/api/v1", tags=["Items"])

SortOption = Literal["newest", "oldest", "top_rated", "lowest_rated", "most_rated"]
VALID_RANKS = {"dirt", "bronze", "silver", "gold", "platinum", "diamond"}
ATTR_KEYS = (
    "idea",
    "quality",
    "emotion",
    "structure",
    "meaning",
    "re_experience",
    "impression",
)


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.get("/subcategories/{subcategory_id}/items", response_model=list[ItemOut])
def list_items_in_subcategory(
    subcategory_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[ItemOut]:
    """List all visible items inside a subcategory ordered newest first."""
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    subcat = db.scalar(
        select(Subcategory)
        .where(Subcategory.id == subcategory_id)
        .options(joinedload(Subcategory.category))
    )
    if subcat is None or (
        not is_mod
        and (
            subcat.status != "approved"
            or subcat.is_hidden
            or subcat.category is None
            or subcat.category.status != "approved"
            or subcat.category.is_hidden
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found"
        )

    stmt = (
        select(Item)
        .where(Item.subcategory_id == subcategory_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Item.created_at.desc())
    )
    if not is_mod:
        stmt = stmt.where(Item.is_hidden.is_(False))

    items = db.scalars(stmt.offset(offset).limit(limit)).unique().all()
    return build_items_out(db, items, current_user)


@router.get("/items/popular", response_model=ItemOut | None)
def get_popular_item(
    response: Response,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ItemOut | None:
    """Return the featured item balancing high average score and vote count, falling back to latest."""
    set_public_cache_headers(response, is_authenticated=current_user is not None)
    cache_key = (
        f"items:popular:user:{current_user.id}"
        if current_user is not None
        else "items:popular:anon"
    )
    cached = cache_get_json(cache_key)
    if isinstance(cached, dict) and "item" in cached:
        return cached["item"]

    global_avg = db.scalar(
        select(func.avg(Rating.result))
        .join(User, Rating.user_id == User.id)
        .where(Rating.is_hidden.is_(False), User.is_shadowbanned.is_(False))
    )
    top_rated_id = None
    if global_avg is not None:
        prior = min(float(global_avg), 12.0)
        prior_weight = 2.0
        weighted_score = (func.sum(Rating.result) + prior_weight * prior) / (
            func.count(Rating.id) + prior_weight
        )
        top_rated_id = db.scalar(
            select(Item.id)
            .join(Rating, Rating.item_id == Item.id)
            .join(User, Rating.user_id == User.id)
            .where(
                Item.is_hidden.is_(False),
                Rating.is_hidden.is_(False),
                User.is_shadowbanned.is_(False),
            )
            .group_by(Item.id)
            .order_by(
                weighted_score.desc(),
                func.count(Rating.id).desc(),
                func.avg(Rating.result).desc(),
                Item.created_at.desc(),
            )
            .limit(1)
        )

    item_id = top_rated_id
    if item_id is None:
        item_id = db.scalar(
            select(Item.id)
            .where(Item.is_hidden.is_(False))
            .order_by(Item.created_at.desc())
            .limit(1)
        )

    if item_id is None:
        cache_set_json(cache_key, {"item": None})
        return None

    item = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    if item is None:
        cache_set_json(cache_key, {"item": None})
        return None
    out = build_items_out(db, [item], current_user)[0]
    cache_set_json(cache_key, {"item": out})
    return out


@router.get("/items/compare")
def compare_items(
    ids: str = Query(..., description="Comma-separated 2 to 3 item IDs"),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Compare 2 to 3 items side by side across all 7 criteria."""
    raw_ids = [part.strip() for part in ids.split(",") if part.strip()]
    unique_ids = list(dict.fromkeys(raw_ids))
    if len(unique_ids) < 2 or len(unique_ids) > 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide between 2 and 3 distinct item IDs to compare",
        )

    items = db.scalars(
        select(Item)
        .where(Item.id.in_(unique_ids), Item.is_hidden.is_(False))
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    ).unique().all()

    by_id = {it.id: it for it in items}
    ordered = [by_id[i] for i in unique_ids if i in by_id]
    if len(ordered) < 2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not enough valid items found for comparison",
        )

    items_out = build_items_out(db, ordered, current_user)
    criteria_comparison: list[dict[str, Any]] = []
    for key in ATTR_KEYS:
        vals = [getattr(it.avg_attributes, key) for it in items_out]
        max_val = max(vals)
        min_val = min(vals)
        winner_ids = [
            it.id for it, v in zip(items_out, vals) if v == max_val and max_val > 0
        ]
        criteria_comparison.append(
            {
                "criterion": key,
                "max_scale": 10 if key == "impression" else 5,
                "values": {it.id: v for it, v in zip(items_out, vals)},
                "spread": round(max_val - min_val, 2),
                "winner_ids": winner_ids,
            }
        )

    scores = [it.avg_result for it in items_out]
    top_score = max(scores)
    overall_winners = [it.id for it in items_out if it.avg_result == top_score and top_score > 0]

    return {
        "items": items_out,
        "criteria_comparison": criteria_comparison,
        "overall_spread": round(max(scores) - min(scores), 2),
        "overall_winner_ids": overall_winners,
    }


@router.get("/items/search", response_model=ItemSearchResponse)
def search_items(
    q: str | None = Query(default=None, max_length=200),
    category_id: str | None = Query(default=None),
    subcategory_id: str | None = Query(default=None),
    rank: str | None = Query(default=None),
    min_score: float | None = Query(default=None, ge=0.0, le=25.0),
    max_score: float | None = Query(default=None, ge=0.0, le=25.0),
    has_reviews: bool | None = Query(default=None),
    period: Literal["all", "week", "month", "year"] | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    sort: SortOption = Query(default="newest"),
    limit: int = Query(default=24, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ItemSearchResponse:
    """Search and filter catalog items with rank, score range, reviews, date, and sorting."""
    stats_subq = (
        select(
            Rating.item_id.label("item_id"),
            func.coalesce(func.avg(Rating.result), 0.0).label("avg_res"),
            func.count(Rating.id).label("cnt"),
        )
        .join(User, Rating.user_id == User.id)
        .where(Rating.is_hidden.is_(False), User.is_shadowbanned.is_(False))
        .group_by(Rating.item_id)
        .subquery()
    )

    reviews_subq = (
        select(Rating.item_id.label("item_id"))
        .join(User, Rating.user_id == User.id)
        .where(
            Rating.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
            Rating.description.is_not(None),
            func.length(func.trim(Rating.description)) > 0,
        )
        .distinct()
        .subquery()
    )

    rounded_avg = func.round(cast(func.coalesce(stats_subq.c.avg_res, 0.0), Numeric(10, 4)), 2)
    ratings_cnt = func.coalesce(stats_subq.c.cnt, 0)

    is_mod = current_user is not None and current_user.role in ("admin", "moderator")

    base_stmt = (
        select(Item.id)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .outerjoin(stats_subq, Item.id == stats_subq.c.item_id)
    )
    if not is_mod:
        base_stmt = base_stmt.where(Item.is_hidden.is_(False))

    if q is not None and q.strip():
        pattern = f"%{_escape_like(q.strip())}%"
        base_stmt = base_stmt.where(
            Item.title.ilike(pattern, escape="\\")
            | Item.description.ilike(pattern, escape="\\")
        )

    if category_id:
        base_stmt = base_stmt.where(Subcategory.category_id == category_id)

    if subcategory_id:
        base_stmt = base_stmt.where(Item.subcategory_id == subcategory_id)

    if rank:
        ranks = [r.strip().lower() for r in rank.split(",") if r.strip()]
        invalid = [r for r in ranks if r not in VALID_RANKS]
        if invalid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid rank value(s): {', '.join(invalid)}",
            )
        rank_clauses = []
        for r in ranks:
            if r == "dirt":
                rank_clauses.append(rounded_avg < 6.0)
            elif r == "bronze":
                rank_clauses.append((rounded_avg >= 6.0) & (rounded_avg < 11.0))
            elif r == "silver":
                rank_clauses.append((rounded_avg >= 11.0) & (rounded_avg < 15.5))
            elif r == "gold":
                rank_clauses.append((rounded_avg >= 15.5) & (rounded_avg < 19.5))
            elif r == "platinum":
                rank_clauses.append((rounded_avg >= 19.5) & (rounded_avg < 23.0))
            elif r == "diamond":
                rank_clauses.append(rounded_avg >= 23.0)
        if rank_clauses:
            base_stmt = base_stmt.where(or_(*rank_clauses))

    if min_score is not None:
        base_stmt = base_stmt.where(rounded_avg >= min_score)
    if max_score is not None:
        base_stmt = base_stmt.where(rounded_avg <= max_score)

    if has_reviews is True:
        base_stmt = base_stmt.where(Item.id.in_(select(reviews_subq.c.item_id)))
    elif has_reviews is False:
        base_stmt = base_stmt.where(Item.id.not_in(select(reviews_subq.c.item_id)))

    if period and period != "all":
        days = {"week": 7, "month": 30, "year": 365}[period]
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        base_stmt = base_stmt.where(Item.created_at >= cutoff)
    if date_from is not None:
        base_stmt = base_stmt.where(Item.created_at >= ensure_utc(date_from))
    if date_to is not None:
        base_stmt = base_stmt.where(Item.created_at <= ensure_utc(date_to))

    total = db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0

    if sort == "top_rated":
        ordered_stmt = base_stmt.order_by(
            rounded_avg.desc(), ratings_cnt.desc(), Item.created_at.desc()
        )
    elif sort == "lowest_rated":
        ordered_stmt = base_stmt.order_by(
            rounded_avg.asc(), ratings_cnt.desc(), Item.created_at.desc()
        )
    elif sort == "most_rated":
        ordered_stmt = base_stmt.order_by(
            ratings_cnt.desc(), rounded_avg.desc(), Item.created_at.desc()
        )
    elif sort == "oldest":
        ordered_stmt = base_stmt.order_by(Item.created_at.asc())
    else:
        ordered_stmt = base_stmt.order_by(Item.created_at.desc())

    paged_ids = list(db.scalars(ordered_stmt.offset(offset).limit(limit)).all())
    if not paged_ids:
        return ItemSearchResponse(items=[], total=int(total))

    items = db.scalars(
        select(Item)
        .where(Item.id.in_(paged_ids))
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    ).unique().all()

    items_by_id = {item.id: item for item in items}
    ordered_items = [
        items_by_id[item_id] for item_id in paged_ids if item_id in items_by_id
    ]

    return ItemSearchResponse(
        items=build_items_out(db, ordered_items, current_user),
        total=int(total),
    )


@router.get("/items/{item_id}", response_model=ItemOut)
def get_item(
    item_id: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ItemOut:
    """Get full details and rating aggregates for a single item."""
    item = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )
    if not is_mod:
        subcat = item.subcategory
        cat = subcat.category if subcat else None
        if (
            item.is_hidden
            or subcat is None
            or subcat.status != "approved"
            or subcat.is_hidden
            or cat is None
            or cat.status != "approved"
            or cat.is_hidden
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
            )
    return build_items_out(db, [item], current_user)[0]


@router.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
async def create_item(
    title: str = Form(...),
    description: str = Form(...),
    subcategory_id: str = Form(...),
    photo: UploadFile | None = File(default=None),
    photo_url: str | None = Form(default=None),
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> ItemOut:
    """Create a new catalog item with uploaded image or allowlisted metadata cover URL."""
    check_rate_limit_window(
        f"items:create:user:{current_user.id}", limit=10, window_seconds=300
    )
    clean_title = title.strip()
    clean_description = description.strip()

    if not clean_title or len(clean_title) > 200:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Title must be between 1 and 200 characters",
        )
    if not clean_description or len(clean_description) > 5000:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Description must be between 1 and 5000 characters",
        )

    subcat = db.scalar(
        select(Subcategory)
        .where(Subcategory.id == subcategory_id)
        .options(joinedload(Subcategory.category))
    )
    is_mod = current_user.role in ("admin", "moderator")
    if subcat is None or (
        not is_mod
        and (
            subcat.status != "approved"
            or subcat.is_hidden
            or subcat.category is None
            or subcat.category.status != "approved"
            or subcat.category.is_hidden
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found"
        )

    ensure_smart_unique_title(
        db,
        Item,
        Item.title,
        clean_title,
        filters={"subcategory_id": subcategory_id},
    )

    if photo is not None:
        rel_path, rel_thumb = await save_uploaded_photo(photo)
    elif photo_url and photo_url.strip():
        rel_path, rel_thumb = await download_remote_photo(photo_url)
    else:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Cover photo file or metadata photo_url is required",
        )

    try:
        photo_record = Photo(path=rel_path, thumbnail_path=rel_thumb)
        db.add(photo_record)
        db.flush()

        item = Item(
            title=clean_title,
            description=clean_description,
            subcategory_id=subcategory_id,
            photo_id=photo_record.id,
            created_by=current_user.id,
        )
        db.add(item)
        db.flush()
        handle_item_created(db, item)
        db.commit()
    except Exception:
        db.rollback()
        delete_photo_files(rel_path, rel_thumb)
        raise

    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    created_item = db.scalar(
        select(Item)
        .where(Item.id == item.id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    return build_items_out(db, [created_item], current_user)[0]


@router.patch("/items/{item_id}", response_model=ItemOut)
async def update_item(
    item_id: str,
    title: str | None = Form(default=None),
    description: str | None = Form(default=None),
    photo: UploadFile | None = File(default=None),
    photo_url: str | None = Form(default=None),
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> ItemOut:
    """Update an item's title, description, or cover image directly (moderator/admin only)."""
    item = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    changes: dict[str, Any] = {}
    if title is not None:
        clean_title = title.strip()
        if not clean_title or len(clean_title) > 200:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Title must be between 1 and 200 characters",
            )
        if clean_title != item.title:
            ensure_smart_unique_title(
                db,
                Item,
                Item.title,
                clean_title,
                filters=[Item.subcategory_id == item.subcategory_id],
                exclude_id=item.id,
            )
            changes["title"] = {"old": item.title, "new": clean_title}
            item.title = clean_title

    if description is not None:
        clean_description = description.strip()
        if not clean_description or len(clean_description) > 5000:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Description must be between 1 and 5000 characters",
            )
        if clean_description != item.description:
            changes["description_updated"] = True
            item.description = clean_description

    old_photo_id = item.photo.id if item.photo is not None else None
    old_files = (
        (item.photo.path, item.photo.thumbnail_path)
        if item.photo is not None
        else (None, None)
    )
    new_photo_files: tuple[str | None, str | None] = (None, None)
    if photo is not None:
        new_photo_files = await save_uploaded_photo(photo)
    elif photo_url and photo_url.strip():
        new_photo_files = await download_remote_photo(photo_url)

    try:
        if new_photo_files[0] is not None:
            new_photo = Photo(
                path=new_photo_files[0],
                thumbnail_path=new_photo_files[1] or new_photo_files[0],
            )
            db.add(new_photo)
            db.flush()
            item.photo_id = new_photo.id
            changes["cover_replaced"] = True

        db.add(
            AuditLog(
                actor_id=moderator.id,
                action="item:edit",
                target_type="item",
                target_id=item.id,
                details_json=json.dumps(changes, ensure_ascii=False)
                if changes
                else None,
            )
        )
        db.commit()
    except Exception:
        db.rollback()
        if new_photo_files[0] is not None:
            delete_photo_files(*new_photo_files)
        raise

    if new_photo_files[0] is not None and old_photo_id is not None:
        still_used = db.scalar(
            select(Item.id).where(Item.photo_id == old_photo_id).limit(1)
        )
        if still_used is None:
            old_photo = db.get(Photo, old_photo_id)
            if old_photo is not None:
                db.delete(old_photo)
                db.commit()
            delete_photo_files(*old_files)

    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    updated_item = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    return build_items_out(db, [updated_item], moderator)[0]


@router.delete("/items/{item_id}")
def delete_item(
    item_id: str,
    _moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Delete an item (moderator/admin only) along with its stored photo assets."""
    item = db.scalar(
        select(Item).where(Item.id == item_id).options(joinedload(Item.photo))
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    photo_record = item.photo
    photo_files = (
        (photo_record.path, photo_record.thumbnail_path)
        if photo_record is not None
        else (None, None)
    )

    db.delete(item)
    db.flush()
    if photo_record is not None:
        db.delete(photo_record)
    db.commit()

    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    delete_photo_files(*photo_files)
    return {"deleted": True}
