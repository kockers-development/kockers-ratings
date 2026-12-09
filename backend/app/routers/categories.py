from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import get_current_user, get_optional_user, require_moderator
from app.models.catalog import Category, Item, Photo, Subcategory
from app.models.user import User
from app.schemas.catalog import (
    CategoryCreate,
    CategoryDetailOut,
    CategoryOut,
    ItemOut,
    PopularCategoryOut,
    SubcategorySummary,
    SubcategoryWithItemsOut,
)
from app.services.catalog_presenter import build_items_out
from app.services.media import delete_photo_files
from app.services.rate_limit import check_rate_limit
from app.services.smart_unique import ensure_smart_unique_title

router = APIRouter(prefix="/api/v1/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)) -> list[CategoryOut]:
    """List all categories with their subcategory and item counts."""
    rows = db.execute(
        select(
            Category,
            func.count(func.distinct(Subcategory.id)).label("subcategories_count"),
            func.count(func.distinct(Item.id)).label("items_count"),
        )
        .outerjoin(Subcategory, Subcategory.category_id == Category.id)
        .outerjoin(Item, Item.subcategory_id == Subcategory.id)
        .group_by(Category.id)
        .order_by(Category.created_at.asc(), Category.name.asc())
    ).all()

    return [
        CategoryOut(
            id=cat.id,
            name=cat.name,
            subcategories_count=int(sub_cnt or 0),
            items_count=int(item_cnt or 0),
            created_at=cat.created_at,
        )
        for cat, sub_cnt, item_cnt in rows
    ]


@router.get("/popular", response_model=list[PopularCategoryOut])
def list_popular_categories(
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[PopularCategoryOut]:
    """Return up to 4 popular categories with nested subcategories and up to 8 latest items."""
    item_count_expr = func.count(func.distinct(Item.id))
    has_items_expr = case((item_count_expr > 0, 1), else_=0)

    categories = db.scalars(
        select(Category)
        .outerjoin(Subcategory, Subcategory.category_id == Category.id)
        .outerjoin(Item, Item.subcategory_id == Subcategory.id)
        .group_by(Category.id)
        .order_by(
            has_items_expr.desc(),
            item_count_expr.desc(),
            Category.created_at.asc(),
        )
        .limit(4)
    ).all()

    if not categories:
        return []

    cat_ids = [cat.id for cat in categories]

    subcategories = db.scalars(
        select(Subcategory)
        .where(Subcategory.category_id.in_(cat_ids))
        .order_by(Subcategory.name.asc())
    ).all()

    subcats_by_cat: dict[str, list[Subcategory]] = defaultdict(list)
    subcat_to_cat: dict[str, str] = {}
    for sub in subcategories:
        subcats_by_cat[sub.category_id].append(sub)
        subcat_to_cat[sub.id] = sub.category_id

    all_items = db.scalars(
        select(Item)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .where(Subcategory.category_id.in_(cat_ids))
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Item.created_at.desc())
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
                items_count=len(items_by_subcat.get(s.id, [])),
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

    return result


@router.get("/{category_id}", response_model=CategoryDetailOut)
def get_category(category_id: str, db: Session = Depends(get_db)) -> CategoryDetailOut:
    """Get category details along with its subcategories and item counts."""
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    rows = db.execute(
        select(
            Subcategory,
            func.count(Item.id).label("items_count"),
        )
        .outerjoin(Item, Item.subcategory_id == Subcategory.id)
        .where(Subcategory.category_id == category_id)
        .group_by(Subcategory.id)
        .order_by(Subcategory.name.asc())
    ).all()

    return CategoryDetailOut(
        id=category.id,
        name=category.name,
        created_at=category.created_at,
        subcategories=[
            SubcategorySummary(
                id=sub.id,
                name=sub.name,
                category_id=sub.category_id,
                items_count=int(cnt or 0),
                created_at=sub.created_at,
            )
            for sub, cnt in rows
        ],
    )


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CategoryOut:
    """Create a new top-level category with semantic uniqueness and rate-limiting."""
    ensure_smart_unique_title(db, Category, Category.name, payload.name)
    check_rate_limit(f"category:create:{current_user.id}")

    category = Category(name=payload.name)
    db.add(category)
    db.commit()
    db.refresh(category)

    return CategoryOut(
        id=category.id,
        name=category.name,
        subcategories_count=0,
        items_count=0,
        created_at=category.created_at,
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

    for path, thumb_path in photo_files:
        delete_photo_files(path, thumb_path)

    return {"deleted": True}
