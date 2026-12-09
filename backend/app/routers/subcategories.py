from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import get_current_user, require_moderator
from app.models.catalog import Category, Item, Photo, Subcategory
from app.models.user import User
from app.schemas.catalog import (
    CategoryBrief,
    SubcategoryCreate,
    SubcategoryDetailOut,
    SubcategoryOut,
)
from app.services.media import delete_photo_files
from app.services.rate_limit import check_rate_limit
from app.services.smart_unique import ensure_smart_unique_title

router = APIRouter(prefix="/api/v1", tags=["Subcategories"])


@router.get(
    "/categories/{category_id}/subcategories", response_model=list[SubcategoryOut]
)
def list_subcategories_for_category(
    category_id: str, db: Session = Depends(get_db)
) -> list[SubcategoryOut]:
    """List subcategories belonging to a given category."""
    if db.get(Category, category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    rows = db.execute(
        select(Subcategory, func.count(Item.id).label("items_count"))
        .outerjoin(Item, Item.subcategory_id == Subcategory.id)
        .where(Subcategory.category_id == category_id)
        .group_by(Subcategory.id)
        .order_by(Subcategory.name.asc())
    ).all()

    return [
        SubcategoryOut(
            id=sub.id,
            name=sub.name,
            category_id=sub.category_id,
            items_count=int(cnt or 0),
            created_at=sub.created_at,
        )
        for sub, cnt in rows
    ]


@router.get("/subcategories/{subcategory_id}", response_model=SubcategoryDetailOut)
def get_subcategory(
    subcategory_id: str, db: Session = Depends(get_db)
) -> SubcategoryDetailOut:
    """Fetch a single subcategory along with its parent category."""
    subcat = db.scalar(
        select(Subcategory)
        .where(Subcategory.id == subcategory_id)
        .options(joinedload(Subcategory.category))
    )
    if subcat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found"
        )

    items_count = (
        db.scalar(
            select(func.count(Item.id)).where(Item.subcategory_id == subcategory_id)
        )
        or 0
    )

    return SubcategoryDetailOut(
        id=subcat.id,
        name=subcat.name,
        category_id=subcat.category_id,
        items_count=int(items_count),
        created_at=subcat.created_at,
        category=CategoryBrief(id=subcat.category.id, name=subcat.category.name),
    )


@router.post(
    "/subcategories", response_model=SubcategoryOut, status_code=status.HTTP_201_CREATED
)
def create_subcategory(
    payload: SubcategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubcategoryOut:
    """Create a subcategory inside an existing category."""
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

    subcat = Subcategory(name=payload.name, category_id=payload.category_id)
    db.add(subcat)
    db.commit()
    db.refresh(subcat)

    return SubcategoryOut(
        id=subcat.id,
        name=subcat.name,
        category_id=subcat.category_id,
        items_count=0,
        created_at=subcat.created_at,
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

    for path, thumb_path in photo_files:
        delete_photo_files(path, thumb_path)

    return {"deleted": True}
