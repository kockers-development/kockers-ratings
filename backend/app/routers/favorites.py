from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import ensure_not_frozen, get_current_user
from app.models.catalog import Item, Subcategory
from app.models.rating import Favorite
from app.models.user import User
from app.schemas.catalog import ItemOut
from app.schemas.rating import FavoriteToggleOut
from app.services.cache import cache_invalidate_prefix
from app.services.catalog_presenter import build_items_out

router = APIRouter(prefix="/api/v1", tags=["Favorites"])


@router.get("/favorites", response_model=list[ItemOut])
def list_favorites(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ItemOut]:
    """List items favorited by the authenticated user."""
    items = db.scalars(
        select(Item)
        .join(Favorite, Favorite.item_id == Item.id)
        .where(Favorite.user_id == current_user.id, Item.is_hidden.is_(False))
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Favorite.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).unique().all()

    return build_items_out(db, items, current_user)


@router.post("/items/{item_id}/favorite", response_model=FavoriteToggleOut)
def toggle_favorite(
    item_id: str,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> FavoriteToggleOut:
    """Toggle an item in the authenticated user's favorites."""
    item = db.get(Item, item_id)
    if item is None or (
        item.is_hidden and current_user.role not in ("admin", "moderator")
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    existing = db.scalar(
        select(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.item_id == item_id,
        )
    )
    if existing is not None:
        db.delete(existing)
        try:
            db.commit()
            cache_invalidate_prefix(f"categories:popular:user:{current_user.id}")
            cache_invalidate_prefix(f"items:popular:user:{current_user.id}")
            return FavoriteToggleOut(item_id=item_id, is_favorite=False)
        except IntegrityError:
            db.rollback()
    else:
        db.add(Favorite(user_id=current_user.id, item_id=item_id))
        try:
            db.commit()
            cache_invalidate_prefix(f"categories:popular:user:{current_user.id}")
            cache_invalidate_prefix(f"items:popular:user:{current_user.id}")
            return FavoriteToggleOut(item_id=item_id, is_favorite=True)
        except IntegrityError:
            db.rollback()

    still_fav = (
        db.scalar(
            select(Favorite.id).where(
                Favorite.user_id == current_user.id,
                Favorite.item_id == item_id,
            )
        )
        is not None
    )
    return FavoriteToggleOut(item_id=item_id, is_favorite=still_fav)
