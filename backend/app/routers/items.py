from datetime import datetime, timedelta, timezone
import json
from typing import Annotated, Any, Literal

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
from pydantic import BeforeValidator
from sqlalchemy import Numeric, cast, delete, exists, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import (
    ensure_not_frozen,
    get_optional_user,
    require_moderator,
)
from app.models.catalog import Category, Creator, Item, ItemSubgenre, Photo, Subcategory
from app.models.moderation import AuditLog
from app.models.rating import Rating
from app.models.user import User
from app.schemas.catalog import (
    VALID_ITEM_KINDS,
    VALID_RUBRIC_PRESETS,
    ChildItemBrief,
    ChildItemCreate,
    CreatorBrief,
    ItemOut,
    ItemSearchResponse,
)
from app.services.cache import (
    cache_get_json,
    cache_invalidate_prefix,
    cache_set_json,
    set_public_cache_headers,
)
from app.services.catalog_presenter import build_items_out
from app.services.item_deletion import delete_item_cascade
from app.services.media import delete_photo_files, save_uploaded_photo
from app.services.metadata_lookup import download_remote_photo
from app.services.progression import handle_item_created
from app.services.rate_limit import check_rate_limit_window
from app.services.security import ensure_utc

router = APIRouter(prefix="/api/v1", tags=["Items"])

SortOption = Literal[
    "newest",
    "oldest",
    "top_rated",
    "lowest_rated",
    "most_rated",
    "year_desc",
    "year_asc",
]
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


_META_TEMPLATE_TO_CREATOR_KIND: dict[str, str] = {
    "music": "artist",
    "film": "director",
    "anime": "studio",
    "brand_year": "brand",
}


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _empty_str_to_none(value: Any) -> Any:
    if isinstance(value, str) and not value.strip():
        return None
    return value


def _validate_release_year(year: int | None) -> int | None:
    if year is not None and (year < 1850 or year > 2100):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Release year must be between 1850 and 2100",
        )
    return year


def _validate_meta_json(raw: str | None) -> str | None:
    if raw is None or not raw.strip():
        return None
    if len(raw) > 20000:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="meta_json exceeds maximum length",
        )
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="meta_json must be a valid JSON object",
        ) from exc
    if not isinstance(parsed, dict):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="meta_json must be a JSON object",
        )
    return json.dumps(parsed, ensure_ascii=False)


def _parse_children_titles(raw: str | None) -> list[str]:
    if raw is None or not raw.strip():
        return []
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="children_titles must be a valid JSON array of strings",
        ) from exc
    if not isinstance(parsed, list) or any(not isinstance(t, str) for t in parsed):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="children_titles must be a JSON array of strings",
        )
    titles = [t.strip() for t in parsed if t.strip()]
    if len(titles) > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Maximum 100 child items allowed",
        )
    if any(len(t) > 200 for t in titles):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Each child title must be at most 200 characters",
        )
    return titles


def _parse_and_validate_subgenre_ids(
    db: Session,
    raw_json: str | None,
    category_id: str,
    main_subcategory_id: str,
) -> list[str]:
    if raw_json is None or not raw_json.strip():
        return []
    try:
        parsed = json.loads(raw_json)
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="subgenre_ids must be a valid JSON array of strings",
        ) from exc
    if not isinstance(parsed, list) or any(not isinstance(s, str) for s in parsed):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="subgenre_ids must be a JSON array of strings",
        )
    if len(parsed) > 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Maximum 10 subgenres allowed",
        )
    seen: set[str] = {main_subcategory_id}
    cleaned_ids: list[str] = []
    for raw_id in parsed:
        sid = raw_id.strip()
        if sid and sid not in seen:
            seen.add(sid)
            cleaned_ids.append(sid)
    if not cleaned_ids:
        return []

    subs = db.scalars(
        select(Subcategory).where(Subcategory.id.in_(cleaned_ids))
    ).all()
    if len(subs) != len(cleaned_ids) or any(
        sub.category_id != category_id for sub in subs
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Subgenres must belong to the same category",
        )
    return cleaned_ids


def _resolve_or_create_creator(
    db: Session, creator_name: str, meta_template: str | None
) -> Creator:
    clean_name = creator_name.strip()
    if len(clean_name) > 160:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Creator name must be at most 160 characters",
        )
    existing = db.scalar(
        select(Creator).where(func.lower(Creator.name) == clean_name.lower())
    )
    if existing is not None:
        return existing

    kind = _META_TEMPLATE_TO_CREATOR_KIND.get(meta_template or "none", "creator")
    creator = Creator(name=clean_name, kind=kind)
    try:
        with db.begin_nested():
            db.add(creator)
            db.flush()
        return creator
    except IntegrityError:
        existing_after = db.scalar(
            select(Creator).where(func.lower(Creator.name) == clean_name.lower())
        )
        if existing_after is not None:
            return existing_after
        raise


@router.get("/subcategories/{subcategory_id}/items", response_model=list[ItemOut])
def list_items_in_subcategory(
    subcategory_id: str,
    include_children: bool = Query(default=False),
    item_kind: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[ItemOut]:
    """List visible items inside a subcategory ordered newest first."""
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
        .order_by(Item.position.asc().nullslast(), Item.created_at.desc())
    )
    if not include_children:
        stmt = stmt.where(Item.parent_id.is_(None))
    if item_kind is not None and item_kind.strip():
        clean_kind = item_kind.strip().lower()
        if clean_kind not in VALID_ITEM_KINDS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid item_kind. Allowed: item, container",
            )
        stmt = stmt.where(Item.item_kind == clean_kind)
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
        pos_vals = [v for v in vals if v > 0]
        spread = (
            round(max(pos_vals) - min(pos_vals), 2) if len(pos_vals) >= 2 else 0.0
        )
        winner_ids = [
            it.id for it, v in zip(items_out, vals) if v == max_val and max_val > 0
        ]
        criteria_comparison.append(
            {
                "criterion": key,
                "max_scale": 10 if key == "impression" else 5,
                "values": {it.id: v for it, v in zip(items_out, vals)},
                "spread": spread,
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
    subgenre_id: str | None = Query(default=None),
    subgenre_ids: str | None = Query(default=None),
    rank: str | None = Query(default=None),
    min_score: float | None = Query(default=None, ge=0.0, le=25.0),
    max_score: float | None = Query(default=None, ge=0.0, le=25.0),
    has_reviews: bool | None = Query(default=None),
    period: Literal["all", "week", "month", "year"] | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    year_from: int | None = Query(default=None, ge=1850, le=2100),
    year_to: int | None = Query(default=None, ge=1850, le=2100),
    creator_id: str | None = Query(default=None),
    item_kind: str | None = Query(default=None),
    rubric_preset: str | None = Query(default=None),
    include_children: bool = Query(default=True),
    sort: SortOption = Query(default="newest"),
    limit: int = Query(default=24, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ItemSearchResponse:
    """Search and filter catalog items with rank, score range, reviews, year, creator, kind, and sorting."""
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
        .outerjoin(Creator, Item.creator_id == Creator.id)
        .outerjoin(stats_subq, Item.id == stats_subq.c.item_id)
    )
    if not is_mod:
        base_stmt = base_stmt.where(Item.is_hidden.is_(False))

    if q is not None and q.strip():
        pattern = f"%{_escape_like(q.strip())}%"
        base_stmt = base_stmt.where(
            Item.title.ilike(pattern, escape="\\")
            | Item.description.ilike(pattern, escape="\\")
            | Creator.name.ilike(pattern, escape="\\")
        )

    if category_id:
        base_stmt = base_stmt.where(Subcategory.category_id == category_id)

    if subcategory_id:
        base_stmt = base_stmt.where(
            (Item.subcategory_id == subcategory_id)
            | Item.id.in_(
                select(ItemSubgenre.item_id).where(
                    ItemSubgenre.subcategory_id == subcategory_id
                )
            )
        )

    raw_subgenre_ids: list[str] = []
    if subgenre_id and subgenre_id.strip():
        raw_subgenre_ids.append(subgenre_id.strip())
    if subgenre_ids and subgenre_ids.strip():
        raw_subgenre_ids.extend(
            part.strip() for part in subgenre_ids.split(",") if part.strip()
        )
    unique_subgenre_ids = list(dict.fromkeys(raw_subgenre_ids))
    if len(unique_subgenre_ids) > 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Maximum 10 subgenres allowed in filter",
        )
    for sg_id in unique_subgenre_ids:
        base_stmt = base_stmt.where(
            (Item.subcategory_id == sg_id)
            | exists(
                select(1).where(
                    ItemSubgenre.item_id == Item.id,
                    ItemSubgenre.subcategory_id == sg_id,
                )
            )
        )

    if year_from is not None:
        base_stmt = base_stmt.where(Item.release_year >= year_from)

    if year_to is not None:
        base_stmt = base_stmt.where(Item.release_year <= year_to)

    if creator_id and creator_id.strip():
        base_stmt = base_stmt.where(Item.creator_id == creator_id.strip())

    if item_kind is not None and item_kind.strip():
        clean_kind = item_kind.strip().lower()
        if clean_kind not in VALID_ITEM_KINDS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid item_kind. Allowed: item, container",
            )
        base_stmt = base_stmt.where(Item.item_kind == clean_kind)

    if rubric_preset is not None and rubric_preset.strip():
        clean_preset = rubric_preset.strip().lower()
        if clean_preset not in VALID_RUBRIC_PRESETS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Invalid rubric_preset. Allowed: {', '.join(sorted(VALID_RUBRIC_PRESETS))}",
            )
        base_stmt = base_stmt.join(
            Category, Subcategory.category_id == Category.id
        ).where(Category.rubric_preset == clean_preset)

    if not include_children:
        base_stmt = base_stmt.where(Item.parent_id.is_(None))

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
    elif sort == "year_desc":
        ordered_stmt = base_stmt.order_by(
            Item.release_year.desc().nullslast(), Item.created_at.desc()
        )
    elif sort == "year_asc":
        ordered_stmt = base_stmt.order_by(
            Item.release_year.asc().nullslast(), Item.created_at.desc()
        )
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
    return build_items_out(db, [item], current_user, include_children_list=True)[0]


@router.post(
    "/items/{parent_id}/children",
    response_model=ChildItemBrief,
    status_code=status.HTTP_201_CREATED,
)
def add_child_item(
    parent_id: str,
    payload: ChildItemCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> ChildItemBrief:
    """Append a child item (e.g. a track) to an existing container item."""
    check_rate_limit_window(
        f"items:child:create:user:{current_user.id}", limit=60, window_seconds=300
    )
    parent = db.scalar(
        select(Item)
        .where(Item.id == parent_id)
        .options(
            joinedload(Item.subcategory).joinedload(Subcategory.category),
            joinedload(Item.item_creator),
        )
    )
    is_mod = current_user.role in ("admin", "moderator")
    if parent is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Parent item not found"
        )
    if not is_mod:
        subcat = parent.subcategory
        cat = subcat.category if subcat else None
        if (
            parent.is_hidden
            or subcat is None
            or subcat.status != "approved"
            or subcat.is_hidden
            or cat is None
            or cat.status != "approved"
            or cat.is_hidden
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Parent item not found"
            )

    if parent.item_kind != "container" or parent.parent_id is not None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Children can only be added to top-level container items",
        )

    existing_count = (
        db.scalar(select(func.count(Item.id)).where(Item.parent_id == parent.id)) or 0
    )
    if existing_count >= 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Maximum 100 child items allowed per container",
        )

    if payload.position is not None:
        resolved_pos = payload.position
    else:
        max_pos = (
            db.scalar(
                select(func.coalesce(func.max(Item.position), 0)).where(
                    Item.parent_id == parent.id
                )
            )
            or 0
        )
        resolved_pos = int(max_pos) + 1

    child = Item(
        title=payload.title,
        description=payload.description,
        subcategory_id=parent.subcategory_id,
        photo_id=parent.photo_id,
        created_by=current_user.id,
        item_kind="item",
        parent_id=parent.id,
        position=resolved_pos,
        release_year=parent.release_year,
        creator_id=parent.creator_id,
    )
    db.add(child)
    db.commit()
    db.refresh(child)

    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    creator_brief = (
        CreatorBrief(
            id=parent.item_creator.id,
            name=parent.item_creator.name,
            kind=parent.item_creator.kind,
        )
        if parent.item_creator is not None
        else None
    )

    return ChildItemBrief(
        id=child.id,
        title=child.title,
        description=child.description,
        position=child.position,
        avg_result=0.0,
        ratings_count=0,
        icon="dirt",
        user_result=None,
        subcategory_id=child.subcategory_id,
        category_id=parent.subcategory.category_id if parent.subcategory else "",
        release_year=child.release_year,
        creator=creator_brief,
        created_by=child.created_by,
    )


@router.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
async def create_item(
    title: str = Form(...),
    description: str = Form(""),
    subcategory_id: str = Form(...),
    photo: UploadFile | None = File(default=None),
    photo_url: str | None = Form(default=None),
    item_kind: str = Form("item"),
    parent_id: str | None = Form(default=None),
    position: Annotated[int | None, BeforeValidator(_empty_str_to_none)] = Form(
        default=None
    ),
    release_year: Annotated[int | None, BeforeValidator(_empty_str_to_none)] = Form(
        default=None
    ),
    creator_name: str | None = Form(default=None),
    meta_json: str | None = Form(default=None),
    children_titles: str | None = Form(default=None),
    subgenre_ids: str | None = Form(default=None),
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> ItemOut:
    """Create a new catalog item (or container with optional children) with uploaded or allowlisted cover."""
    check_rate_limit_window(
        f"items:create:user:{current_user.id}", limit=10, window_seconds=300
    )
    clean_title = title.strip()
    clean_description = description.strip()
    clean_parent_id = parent_id.strip() if parent_id and parent_id.strip() else None

    if not clean_title or len(clean_title) > 200:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Title must be between 1 and 200 characters",
        )
    if clean_parent_id is None:
        if not clean_description or len(clean_description) > 5000:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Description must be between 1 and 5000 characters",
            )
    elif len(clean_description) > 5000:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Description must be at most 5000 characters",
        )

    clean_kind = (item_kind or "item").strip().lower()
    if clean_kind not in VALID_ITEM_KINDS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid item_kind. Allowed: item, container",
        )

    if position is not None and position < 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Position must be non-negative",
        )

    _validate_release_year(release_year)
    clean_meta_json = _validate_meta_json(meta_json)
    parsed_children = (
        _parse_children_titles(children_titles) if clean_kind == "container" else []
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

    resolved_subgenre_ids = _parse_and_validate_subgenre_ids(
        db, subgenre_ids, subcat.category_id, subcategory_id
    )

    parent_item: Item | None = None
    if clean_parent_id is not None:
        if clean_kind == "container":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A container item cannot have a parent",
            )
        parent_item = db.get(Item, clean_parent_id)
        if parent_item is None or (parent_item.is_hidden and not is_mod):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent item not found",
            )
        if parent_item.subcategory_id != subcategory_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Parent item must belong to the same subcategory",
            )
        if parent_item.parent_id is not None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Nested items deeper than 1 level are not allowed",
            )
        if parent_item.item_kind != "container":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Children can only be added to container items",
            )

    rel_path: str | None = None
    rel_thumb: str | None = None
    if photo is not None:
        rel_path, rel_thumb = await save_uploaded_photo(photo)
    elif photo_url and photo_url.strip():
        rel_path, rel_thumb = await download_remote_photo(photo_url)
    elif parent_item is not None and parent_item.photo_id is not None:
        pass
    else:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Cover photo file or metadata photo_url is required",
        )

    try:
        if rel_path is not None:
            photo_record = Photo(
                path=rel_path, thumbnail_path=rel_thumb or rel_path
            )
            db.add(photo_record)
            db.flush()
            resolved_photo_id: str | None = photo_record.id
        else:
            resolved_photo_id = parent_item.photo_id if parent_item else None

        resolved_creator_id: str | None = None
        if creator_name and creator_name.strip():
            meta_tpl = subcat.category.meta_template if subcat.category else "none"
            creator_obj = _resolve_or_create_creator(db, creator_name, meta_tpl)
            resolved_creator_id = creator_obj.id

        item = Item(
            title=clean_title,
            description=clean_description,
            subcategory_id=subcategory_id,
            photo_id=resolved_photo_id,
            created_by=current_user.id,
            item_kind=clean_kind,
            parent_id=clean_parent_id,
            position=position,
            release_year=release_year,
            creator_id=resolved_creator_id,
            meta_json=clean_meta_json,
        )
        db.add(item)
        db.flush()

        for sid in resolved_subgenre_ids:
            db.add(ItemSubgenre(item_id=item.id, subcategory_id=sid))
        if resolved_subgenre_ids:
            db.flush()

        if clean_kind == "container" and parsed_children:
            for idx, child_title in enumerate(parsed_children, start=1):
                db.add(
                    Item(
                        title=child_title,
                        description="",
                        subcategory_id=subcategory_id,
                        photo_id=resolved_photo_id,
                        created_by=current_user.id,
                        item_kind="item",
                        parent_id=item.id,
                        position=idx,
                        release_year=release_year,
                        creator_id=resolved_creator_id,
                    )
                )
            db.flush()

        handle_item_created(db, item)
        db.commit()
    except Exception:
        db.rollback()
        if rel_path is not None:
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
    return build_items_out(
        db, [created_item], current_user, include_children_list=True
    )[0]


@router.patch("/items/{item_id}", response_model=ItemOut)
async def update_item(
    item_id: str,
    title: str | None = Form(default=None),
    description: str | None = Form(default=None),
    photo: UploadFile | None = File(default=None),
    photo_url: str | None = Form(default=None),
    item_kind: str | None = Form(default=None),
    release_year: str | None = Form(default=None),
    creator_name: str | None = Form(default=None),
    meta_json: str | None = Form(default=None),
    subgenre_ids: str | None = Form(default=None),
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> ItemOut:
    """Update an item's fields or cover image directly (moderator/admin only)."""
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
            changes["title"] = {"old": item.title, "new": clean_title}
            item.title = clean_title

    if description is not None:
        clean_description = description.strip()
        if (item.parent_id is None and not clean_description) or len(
            clean_description
        ) > 5000:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Description must be between 1 and 5000 characters",
            )
        if clean_description != item.description:
            changes["description_updated"] = True
            item.description = clean_description

    if item_kind is not None and item_kind.strip():
        clean_kind = item_kind.strip().lower()
        if clean_kind not in VALID_ITEM_KINDS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid item_kind. Allowed: item, container",
            )
        if clean_kind == "container" and item.parent_id is not None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A child item cannot be converted to a container",
            )
        if clean_kind != item.item_kind:
            changes["item_kind"] = {"old": item.item_kind, "new": clean_kind}
            item.item_kind = clean_kind

    if release_year is not None:
        cleaned_year = release_year.strip()
        if not cleaned_year:
            parsed_year: int | None = None
        else:
            try:
                parsed_year = int(cleaned_year)
            except ValueError as exc:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Release year must be a valid integer",
                ) from exc
            _validate_release_year(parsed_year)
        if parsed_year != item.release_year:
            changes["release_year"] = {
                "old": item.release_year,
                "new": parsed_year,
            }
            item.release_year = parsed_year

    if meta_json is not None:
        new_meta_json = _validate_meta_json(meta_json)
        if new_meta_json != item.meta_json:
            changes["meta_updated"] = True
            item.meta_json = new_meta_json

    resolved_subgenre_ids: list[str] | None = None
    if subgenre_ids is not None:
        item_category_id = item.subcategory.category_id if item.subcategory else ""
        resolved_subgenre_ids = _parse_and_validate_subgenre_ids(
            db, subgenre_ids, item_category_id, item.subcategory_id
        )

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
        if creator_name is not None:
            if creator_name.strip():
                meta_tpl = (
                    item.subcategory.category.meta_template
                    if item.subcategory and item.subcategory.category
                    else "none"
                )
                creator_obj = _resolve_or_create_creator(db, creator_name, meta_tpl)
                if item.creator_id != creator_obj.id:
                    changes["creator_id"] = {
                        "old": item.creator_id,
                        "new": creator_obj.id,
                    }
                    item.creator_id = creator_obj.id
            elif item.creator_id is not None:
                changes["creator_id"] = {"old": item.creator_id, "new": None}
                item.creator_id = None

        if new_photo_files[0] is not None:
            new_photo = Photo(
                path=new_photo_files[0],
                thumbnail_path=new_photo_files[1] or new_photo_files[0],
            )
            db.add(new_photo)
            db.flush()
            item.photo_id = new_photo.id
            changes["cover_replaced"] = True

        if resolved_subgenre_ids is not None:
            db.execute(
                delete(ItemSubgenre)
                .where(ItemSubgenre.item_id == item.id)
                .execution_options(synchronize_session=False)
            )
            for sid in resolved_subgenre_ids:
                db.add(ItemSubgenre(item_id=item.id, subcategory_id=sid))
            changes["subgenre_ids"] = resolved_subgenre_ids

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
    return build_items_out(
        db, [updated_item], moderator, include_children_list=True
    )[0]


@router.delete("/items/{item_id}")
def delete_item(
    item_id: str,
    delete_children: bool = Query(default=True),
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Delete an item (moderator/admin only) along with children, ratings, social links, and orphan photos."""
    actor_id = moderator.id
    deleted = delete_item_cascade(db, item_id, delete_children=delete_children)
    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    (
        _,
        item_title,
        deleted_ratings_count,
        deleted_children_count,
        orphan_photo_files,
    ) = deleted

    db.add(
        AuditLog(
            actor_id=actor_id,
            action="delete_item",
            target_type="item",
            target_id=item_id,
            details_json=json.dumps(
                {
                    "title": item_title,
                    "deleted_ratings_count": deleted_ratings_count,
                    "deleted_children_count": deleted_children_count,
                },
                ensure_ascii=False,
            ),
        )
    )
    db.commit()

    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    for path, thumb_path in orphan_photo_files:
        delete_photo_files(path, thumb_path)

    return {
        "detail": "Item deleted",
        "deleted_ratings_count": deleted_ratings_count,
        "deleted_children_count": deleted_children_count,
    }
