from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import get_current_user
from app.models.catalog import Item
from app.models.rating import Rating
from app.models.user import User
from app.schemas.rating import AlreadyRatedOut, RatingCreate, RatingOut
from app.services.catalog_presenter import build_rating_out
from app.services.ranking import calculate_result

router = APIRouter(prefix="/api/v1", tags=["Ratings"])


@router.get("/items/{item_id}/ratings", response_model=list[RatingOut])
def list_item_ratings(item_id: str, db: Session = Depends(get_db)) -> list[RatingOut]:
    """List all ratings for an item ordered newest first."""
    if db.get(Item, item_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    ratings = db.scalars(
        select(Rating)
        .where(Rating.item_id == item_id)
        .options(joinedload(Rating.user))
        .order_by(Rating.created_at.desc())
    ).unique().all()

    return [build_rating_out(r) for r in ratings]


@router.get("/items/{item_id}/already-rated", response_model=AlreadyRatedOut)
def check_already_rated(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AlreadyRatedOut:
    """Check whether the authenticated user has already rated the item."""
    if db.get(Item, item_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    rating = db.scalar(
        select(Rating)
        .where(Rating.user_id == current_user.id, Rating.item_id == item_id)
        .options(joinedload(Rating.user))
    )
    return AlreadyRatedOut(
        already_rated=rating is not None,
        rating=build_rating_out(rating) if rating is not None else None,
    )


@router.post(
    "/items/{item_id}/ratings",
    response_model=RatingOut,
    status_code=status.HTTP_201_CREATED,
)
def create_rating(
    item_id: str,
    payload: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RatingOut:
    """Create a rating for an item with server-side weighted score computation."""
    if db.get(Item, item_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    existing = db.scalar(
        select(Rating).where(
            Rating.user_id == current_user.id, Rating.item_id == item_id
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already rated this item",
        )

    computed_result = calculate_result(
        idea=payload.idea,
        quality=payload.quality,
        emotion=payload.emotion,
        structure=payload.structure,
        meaning=payload.meaning,
        re_experience=payload.re_experience,
        impression=payload.impression,
    )

    rating = Rating(
        user_id=current_user.id,
        item_id=item_id,
        description=payload.description,
        idea=payload.idea,
        quality=payload.quality,
        emotion=payload.emotion,
        structure=payload.structure,
        meaning=payload.meaning,
        re_experience=payload.re_experience,
        impression=payload.impression,
        result=computed_result,
    )
    db.add(rating)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already rated this item",
        ) from exc

    loaded = db.scalar(
        select(Rating)
        .where(Rating.id == rating.id)
        .options(joinedload(Rating.user))
    )
    return build_rating_out(loaded)


@router.delete("/ratings/{rating_id}")
def delete_rating(
    rating_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Delete a rating (allowed for the rating owner, moderator, or admin)."""
    rating = db.get(Rating, rating_id)
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )

    if rating.user_id != current_user.id and current_user.role not in (
        "admin",
        "moderator",
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this rating",
        )

    db.delete(rating)
    db.commit()
    return {"deleted": True}
