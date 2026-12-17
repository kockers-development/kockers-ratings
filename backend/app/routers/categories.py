from collections import defaultdict
import json

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import (
    ensure_not_frozen,
    get_optional_user,
    require_moderator,
)
from app.models.catalog import Category, Item, Photo, Subcategory
from app.models.moderation import AuditLog
from app.models.user import User
from app.schemas.catalog import (
    CategoryCreate,
    CategoryDetailOut,
    CategoryOut,
    CategoryUpdate,
    ItemOut,
    PopularCategoryOut,
    SubcategorySummary,
    SubcategoryWithItemsOut,
)
from app.services.antispam import is_newcomer
from app.services.cache import (
    cache_get_json,
    cache_invalidate_prefix,
    cache_set_json,
    set_public_cache_headers,
)
from app.services.catalog_presenter import build_items_out
from app.services.media import delete_photo_files
from app.services.rate_limit import check_rate_limit

router = APIRouter(prefix="/api/v1/categories", tags=["Categories"])


def _ensure_category_name_available(
    db: Session, name: str, *, exclude_id: str | None = None
) -> None:
    """Reject exact duplicate category names with HTTP 409."""
    stmt = select(Category.id).where(Category.name == name)
    if exclude_id is not None:
        stmt = stmt.where(Category.id != exclude_id)
    if db.scalar(stmt) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists",
        )


@router.get("", response_model=list[CategoryOut])
def list_categories(
    response: Response,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[CategoryOut]:
    """List all categories with their subcategory and item counts."""
    set_public_cache_headers(response, is_authenticated=current_user is not None)
    cache_key = "categories:list"
    cached = cache_get_json(cache_key)
    if cached is not None:
        return cached

    rows = db.execute(
        select(
            Category,
            func.count(func.distinct(Subcategory.id)).label("subcategories_count"),
            func.count(func.distinct(Item.id)).label("items_count"),
        )
        .outerjoin(
            Subcategory,
            (Subcategory.category_id == Category.id)
            & (Subcategory.status == "approved")
            & (Subcategory.is_hidden.is_(False)),
        )
        .outerjoin(
            Item,
            (Item.subcategory_id == Subcategory.id) & (Item.is_hidden.is_(False)),
        )
        .where(Category.status == "approved", Category.is_hidden.is_(False))
        .group_by(Category.id)
        .order_by(Category.created_at.asc(), Category.name.asc())
    ).all()

    result = [
        CategoryOut(
            id=cat.id,
            name=cat.name,
            subcategories_count=int(sub_cnt or 0),
            items_count=int(item_cnt or 0),
            created_by=cat.created_by,
            created_at=cat.created_at,
        )
        for cat, sub_cnt, item_cnt in rows
    ]
    cache_set_json(cache_key, result)
    return result


@router.get("/popular", response_model=list[PopularCategoryOut])
def list_popular_categories(
    response: Response,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[PopularCategoryOut]:
    """Return up to 4 popular categories with nested subcategories and up to 8 latest items."""
    set_public_cache_headers(response, is_authenticated=current_user is not None)
    cache_key = (
        f"categories:popular:user:{current_user.id}"
        if current_user is not None
        else "categories:popular:anon"
    )
    cached = cache_get_json(cache_key)
    if cached is not None:
        return cached

    item_count_expr = func.count(func.distinct(Item.id))
    has_items_expr = case((item_count_expr > 0, 1), else_=0)

    categories = db.scalars(
        select(Category)
        .outerjoin(
            Subcategory,
            (Subcategory.category_id == Category.id)
            & (Subcategory.status == "approved")
            & (Subcategory.is_hidden.is_(False)),
        )
        .outerjoin(
            Item,
            (Item.subcategory_id == Subcategory.id) & (Item.is_hidden.is_(False)),
        )
        .where(Category.status == "approved", Category.is_hidden.is_(False))
        .group_by(Category.id)
        .order_by(
            has_items_expr.desc(),
            item_count_expr.desc(),
            Category.created_at.asc(),
        )
        .limit(4)
    ).all()

    if not categories:
        cache_set_json(cache_key, [])
        return []

    cat_ids = [cat.id for cat in categories]

    subcategories = db.scalars(
        select(Subcategory)
        .where(
            Subcategory.category_id.in_(cat_ids),
            Subcategory.status == "approved",
            Subcategory.is_hidden.is_(False),
        )
        .order_by(Subcategory.name.asc())
    ).all()

    subcats_by_cat: dict[str, list[Subcategory]] = defaultdict(list)
    subcat_to_cat: dict[str, str] = {}
    for sub in subcategories:
        subcats_by_cat[sub.category_id].append(sub)
        subcat_to_cat[sub.id] = sub.category_id

    subcat_counts = {
        sub_id: int(cnt or 0)
        for sub_id, cnt in db.execute(
            select(Item.subcategory_id, func.count(Item.id))
            .join(Subcategory, Item.subcategory_id == Subcategory.id)
            .where(
                Subcategory.category_id.in_(cat_ids),
                Subcategory.status == "approved",
                Subcategory.is_hidden.is_(False),
                Item.is_hidden.is_(False),
            )
            .group_by(Item.subcategory_id)
        ).all()
    }

    ranked_subq = (
        select(
            Item.id.label("item_id"),
            func.row_number()
            .over(
                partition_by=Subcategory.category_id,
                order_by=(Item.created_at.desc(), Item.id.desc()),
            )
            .label("rn"),
        )
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .where(
            Subcategory.category_id.in_(cat_ids),
            Subcategory.status == "approved",
            Subcategory.is_hidden.is_(False),
            Item.is_hidden.is_(False),
        )
        .subquery()
    )

    all_items = db.scalars(
        select(Item)
        .join(ranked_subq, Item.id == ranked_subq.c.item_id)
        .where(ranked_subq.c.rn <= 8)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Item.created_at.desc(), Item.id.desc())
    ).unique().all()

    items_out = build_items_out(db, all_items, current_user)

    items_by_cat: dict[str, list[ItemOut]] = defaultdict(list)
    items_by_subcat: dict[str, list[ItemOut]] = defaultdict(list)
    for item_out in items_out:
        cat_id = subcat_to_cat.get(item_out.subcategory_id)
        if cat_id and len(items_by_cat[cat_id]) < 8:
            items_by_cat[cat_id].append(item_out)
        items_by_subcat[item_out.subcategory_id].append(item_out)

    result: list[PopularCategoryOut] = []
    for cat in categories:
        cat_subs = subcats_by_cat.get(cat.id, [])
        non_empty_subs = [s for s in cat_subs if items_by_subcat.get(s.id)]
        selected_subs = non_empty_subs if non_empty_subs else cat_subs

        subcat_payloads = [
            SubcategoryWithItemsOut(
                id=s.id,
                name=s.name,
                category_id=s.category_id,
                items_count=subcat_counts.get(s.id, 0),
                items=items_by_subcat.get(s.id, [])[:8],
            )
            for s in selected_subs
        ]
        result.append(
            PopularCategoryOut(
                id=cat.id,
                name=cat.name,
                created_at=cat.created_at,
                subcategories=subcat_payloads,
                items=items_by_cat.get(cat.id, []),
            )
        )

    cache_set_json(cache_key, result)
    return result


@router.get("/{category_id}", response_model=CategoryDetailOut)
def get_category(
    category_id: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CategoryDetailOut:
    """Get category details along with its subcategories and item counts."""
    category = db.get(Category, category_id)
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    if category is None or (
        not is_mod and (category.status != "approved" or category.is_hidden)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    stmt = (
        select(
            Subcategory,
            func.count(Item.id).label("items_count"),
        )
        .outerjoin(
            Item,
            (Item.subcategory_id == Subcategory.id)
            if is_mod
            else ((Item.subcategory_id == Subcategory.id) & (Item.is_hidden.is_(False))),
        )
        .where(Subcategory.category_id == category_id)
        .group_by(Subcategory.id)
        .order_by(Subcategory.name.asc())
    )
    if not is_mod:
        stmt = stmt.where(
            Subcategory.status == "approved",
            Subcategory.is_hidden.is_(False),
        )
    rows = db.execute(stmt).all()

    return CategoryDetailOut(
        id=category.id,
        name=category.name,
        created_by=category.created_by,
        created_at=category.created_at,
        subcategories=[
            SubcategorySummary(
                id=sub.id,
                name=sub.name,
                category_id=sub.category_id,
                items_count=int(cnt or 0),
                created_by=sub.created_by,
                created_at=sub.created_at,
            )
            for sub, cnt in rows
        ],
    )


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> CategoryOut:
    """Create a new top-level category with Trust Level, exact name uniqueness, and rate-limiting."""
    if is_newcomer(db, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="New accounts must wait 24 hours and post at least 3 ratings before creating categories",
        )
    _ensure_category_name_available(db, payload.name)
    check_rate_limit(f"category:create:{current_user.id}")

    category = Category(name=payload.name, created_by=current_user.id, status="approved")
    db.add(category)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists",
        ) from exc
    db.refresh(category)
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")

    return CategoryOut(
        id=category.id,
        name=category.name,
        subcategories_count=0,
        items_count=0,
        created_by=category.created_by,
        created_at=category.created_at,
    )


@router.patch("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: str,
    payload: CategoryUpdate,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> CategoryOut:
    """Rename a category directly (moderator/admin only)."""
    cat = db.get(Category, category_id)
    if cat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    clean_name = payload.name
    _ensure_category_name_available(db, clean_name, exclude_id=cat.id)

    old_name = cat.name
    cat.name = clean_name
    db.add(
        AuditLog(
            actor_id=moderator.id,
            action="category:edit",
            target_type="category",
            target_id=cat.id,
            details_json=json.dumps(
                {"old_name": old_name, "new_name": clean_name}, ensure_ascii=False
            ),
        )
    )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists",
        ) from exc
    db.refresh(cat)
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    subcategories_count = (
        db.scalar(
            select(func.count(Subcategory.id)).where(
                Subcategory.category_id == cat.id,
                Subcategory.status == "approved",
                Subcategory.is_hidden.is_(False),
            )
        )
        or 0
    )
    items_count = (
        db.scalar(
            select(func.count(Item.id))
            .join(Subcategory, Item.subcategory_id == Subcategory.id)
            .where(
                Subcategory.category_id == cat.id,
                Subcategory.status == "approved",
                Subcategory.is_hidden.is_(False),
                Item.is_hidden.is_(False),
            )
        )
        or 0
    )

    return CategoryOut(
        id=cat.id,
        name=cat.name,
        subcategories_count=int(subcategories_count),
        items_count=int(items_count),
        created_by=cat.created_by,
        created_at=cat.created_at,
    )


@router.delete("/{category_id}")
def delete_category(
    category_id: str,
    _moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Delete a category (moderator/admin only) and clean up descendant photo assets."""
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    photos = db.scalars(
        select(Photo)
        .join(Item, Item.photo_id == Photo.id)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .where(Subcategory.category_id == category_id)
    ).all()
    photo_files = [(p.path, p.thumbnail_path) for p in photos]
    photo_ids = [p.id for p in photos]

    db.delete(category)
    db.flush()

    if photo_ids:
        for orphan in db.scalars(select(Photo).where(Photo.id.in_(photo_ids))).all():
            db.delete(orphan)

    db.commit()
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    for path, thumb_path in photo_files:
        delete_photo_files(path, thumb_path)

    return {"deleted": True}
