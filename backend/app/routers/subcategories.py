import json

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import ensure_not_frozen, get_optional_user, require_moderator
from app.models.catalog import Category, Item, Photo, Subcategory
from app.models.moderation import AuditLog
from app.models.user import User
from app.schemas.catalog import (
    CategoryBrief,
    SubcategoryCreate,
    SubcategoryDetailOut,
    SubcategoryOut,
    SubcategoryUpdate,
)
from app.services.antispam import is_newcomer
from app.services.cache import (
    cache_get_json,
    cache_invalidate_prefix,
    cache_set_json,
    set_public_cache_headers,
)
from app.services.media import delete_photo_files
from app.services.rate_limit import check_rate_limit
from app.services.smart_unique import ensure_smart_unique_title

router = APIRouter(prefix="/api/v1", tags=["Subcategories"])


@router.get(
    "/categories/{category_id}/subcategories", response_model=list[SubcategoryOut]
)
def list_subcategories_for_category(
    category_id: str,
    response: Response,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[SubcategoryOut]:
    """List subcategories belonging to a given category."""
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    set_public_cache_headers(response, is_authenticated=current_user is not None)
    cache_key = f"subcategories:cat:{category_id}:public"
    if not is_mod:
        cached = cache_get_json(cache_key)
        if cached is not None:
            return cached

    category = db.get(Category, category_id)
    if category is None or (
        not is_mod and (category.status != "approved" or category.is_hidden)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    stmt = (
        select(Subcategory, func.count(Item.id).label("items_count"))
        .outerjoin(
            Item,
            (Item.subcategory_id == Subcategory.id) & (Item.is_hidden.is_(False)),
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

    result = [
        SubcategoryOut(
            id=sub.id,
            name=sub.name,
            category_id=sub.category_id,
            items_count=int(cnt or 0),
            created_by=sub.created_by,
            created_at=sub.created_at,
        )
        for sub, cnt in rows
    ]
    if not is_mod:
        cache_set_json(cache_key, result)
    return result


@router.get("/subcategories/{subcategory_id}", response_model=SubcategoryDetailOut)
def get_subcategory(
    subcategory_id: str,
    response: Response,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> SubcategoryDetailOut:
    """Fetch a single subcategory along with its parent category."""
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    set_public_cache_headers(response, is_authenticated=current_user is not None)
    cache_key = f"subcategories:detail:{subcategory_id}:public"
    if not is_mod:
        cached = cache_get_json(cache_key)
        if cached is not None:
            return cached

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

    items_count = (
        db.scalar(
            select(func.count(Item.id)).where(
                Item.subcategory_id == subcategory_id,
                Item.is_hidden.is_(False),
            )
        )
        or 0
    )

    result = SubcategoryDetailOut(
        id=subcat.id,
        name=subcat.name,
        category_id=subcat.category_id,
        items_count=int(items_count),
        created_by=subcat.created_by,
        created_at=subcat.created_at,
        category=CategoryBrief(id=subcat.category.id, name=subcat.category.name),
    )
    if not is_mod:
        cache_set_json(cache_key, result)
    return result


@router.post(
    "/subcategories", response_model=SubcategoryOut, status_code=status.HTTP_201_CREATED
)
def create_subcategory(
    payload: SubcategoryCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> SubcategoryOut:
    """Create a subcategory inside an existing category."""
    if is_newcomer(db, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="New accounts must wait 24 hours and post at least 3 ratings before creating subcategories",
        )
    category = db.get(Category, payload.category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    ensure_smart_unique_title(
        db,
        Subcategory,
        Subcategory.name,
        payload.name,
        filters={"category_id": payload.category_id},
    )
    check_rate_limit(f"subcategory:create:{current_user.id}")

    subcat = Subcategory(
        name=payload.name,
        category_id=payload.category_id,
        created_by=current_user.id,
        status="approved",
    )
    db.add(subcat)
    db.commit()
    db.refresh(subcat)
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")

    return SubcategoryOut(
        id=subcat.id,
        name=subcat.name,
        category_id=subcat.category_id,
        items_count=0,
        created_by=subcat.created_by,
        created_at=subcat.created_at,
    )


@router.patch("/subcategories/{subcategory_id}", response_model=SubcategoryOut)
def update_subcategory(
    subcategory_id: str,
    payload: SubcategoryUpdate,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> SubcategoryOut:
    """Rename a subcategory directly (moderator/admin only)."""
    sub = db.get(Subcategory, subcategory_id)
    if sub is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found"
        )

    clean_name = payload.name
    ensure_smart_unique_title(
        db,
        Subcategory,
        Subcategory.name,
        clean_name,
        filters=[Subcategory.category_id == sub.category_id],
        exclude_id=sub.id,
    )

    old_name = sub.name
    sub.name = clean_name
    db.add(
        AuditLog(
            actor_id=moderator.id,
            action="subcategory:edit",
            target_type="subcategory",
            target_id=sub.id,
            details_json=json.dumps(
                {"old_name": old_name, "new_name": clean_name}, ensure_ascii=False
            ),
        )
    )
    db.commit()
    db.refresh(sub)
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")

    items_count = (
        db.scalar(
            select(func.count(Item.id)).where(
                Item.subcategory_id == sub.id,
                Item.is_hidden.is_(False),
            )
        )
        or 0
    )

    return SubcategoryOut(
        id=sub.id,
        name=sub.name,
        category_id=sub.category_id,
        items_count=int(items_count),
        created_by=sub.created_by,
        created_at=sub.created_at,
    )


@router.delete("/subcategories/{subcategory_id}")
def delete_subcategory(
    subcategory_id: str,
    _moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Delete a subcategory (moderator/admin only) and clean up descendant photo files."""
    subcat = db.get(Subcategory, subcategory_id)
    if subcat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found"
        )

    photos = db.scalars(
        select(Photo)
        .join(Item, Item.photo_id == Photo.id)
        .where(Item.subcategory_id == subcategory_id)
    ).all()
    photo_files = [(p.path, p.thumbnail_path) for p in photos]
    photo_ids = [p.id for p in photos]

    db.delete(subcat)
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
