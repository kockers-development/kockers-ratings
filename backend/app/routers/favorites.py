from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import get_current_user
from app.models.catalog import Item, Subcategory
from app.models.rating import Favorite
from app.models.user import User
from app.schemas.catalog import ItemOut
from app.schemas.rating import FavoriteToggleOut
from app.services.catalog_presenter import build_items_out

router = APIRouter(prefix="/api/v1", tags=["Favorites"])


@router.get("/favorites", response_model=list[ItemOut])
def list_favorites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ItemOut]:
    """List items favorited by the authenticated user."""
    items = db.scalars(
        select(Item)
        .join(Favorite, Favorite.item_id == Item.id)
        .where(Favorite.user_id == current_user.id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Favorite.created_at.desc())
    ).unique().all()

    return build_items_out(db, items, current_user)


@router.post("/items/{item_id}/favorite", response_model=FavoriteToggleOut)
def toggle_favorite(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FavoriteToggleOut:
    """Toggle an item in the authenticated user's favorites."""
    if db.get(Item, item_id) is None:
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
        db.commit()
        return FavoriteToggleOut(item_id=item_id, is_favorite=False)

    db.add(Favorite(user_id=current_user.id, item_id=item_id))
    db.commit()
    return FavoriteToggleOut(item_id=item_id, is_favorite=True)
