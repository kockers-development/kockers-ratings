from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Item, Photo
from app.models.rating import Favorite, Rating
from app.models.user import User
from app.schemas.auth import UserBrief
from app.schemas.catalog import (
    CategoryBrief,
    ItemBrief,
    ItemOut,
    PhotoOut,
    SubcategoryBrief,
)
from app.schemas.rating import ProfileRatingOut, RatingOut
from app.services.ranking import get_items_rating_stats, get_rank_icon


def photo_to_out(photo: Photo | None) -> PhotoOut | None:
    """Convert a Photo ORM record into a public PhotoOut payload."""
    if photo is None:
        return None
    return PhotoOut(
        id=photo.id,
        url=f"/storage/{photo.path}",
        thumbnail_url=f"/storage/{photo.thumbnail_path}",
    )


def build_items_out(
    db: Session,
    items: Sequence[Item],
    current_user: User | None = None,
) -> list[ItemOut]:
    """Build ItemOut payloads in bulk with zero N+1 rating or favorite queries."""
    if not items:
        return []

    item_ids = [item.id for item in items]
    stats_map = get_items_rating_stats(db, item_ids)

    favorite_ids: set[str] = set()
    if current_user is not None:
        favorite_ids = set(
            db.scalars(
                select(Favorite.item_id).where(
                    Favorite.user_id == current_user.id,
                    Favorite.item_id.in_(item_ids),
                )
            ).all()
        )

    result: list[ItemOut] = []
    for item in items:
        stats = stats_map[item.id]
        subcat = item.subcategory
        cat = subcat.category if subcat is not None else None
        subcat_brief = (
            SubcategoryBrief(
                id=subcat.id,
                name=subcat.name,
                category_id=subcat.category_id,
                category=CategoryBrief(id=cat.id, name=cat.name) if cat else None,
            )
            if subcat is not None
            else None
        )
        result.append(
            ItemOut(
                id=item.id,
                title=item.title,
                description=item.description,
                subcategory_id=item.subcategory_id,
                category_id=subcat.category_id if subcat is not None else None,
                subcategory_name=subcat.name if subcat is not None else None,
                category_name=cat.name if cat is not None else None,
                created_by=item.created_by,
                created_at=item.created_at,
                avg_result=stats.avg_result,
                ratings_count=stats.ratings_count,
                avg_attributes=stats.avg_attributes,
                icon=stats.icon,
                is_favorite=item.id in favorite_ids,
                photo=photo_to_out(item.photo),
                subcategory=subcat_brief,
            )
        )
    return result


def build_rating_out(rating: Rating) -> RatingOut:
    """Serialize a Rating ORM instance with its user brief and rank icon."""
    return RatingOut(
        id=rating.id,
        item_id=rating.item_id,
        user_id=rating.user_id,
        description=rating.description,
        idea=rating.idea,
        quality=rating.quality,
        emotion=rating.emotion,
        structure=rating.structure,
        meaning=rating.meaning,
        re_experience=rating.re_experience,
        impression=rating.impression,
        result=round(float(rating.result), 2),
        icon=get_rank_icon(float(rating.result)),
        created_at=rating.created_at,
        user=UserBrief(id=rating.user.id, username=rating.user.username),
    )


def build_profile_rating_out(rating: Rating) -> ProfileRatingOut:
    """Serialize a Rating ORM instance including brief item info for user profile."""
    item = rating.item
    item_brief = None
    if item is not None:
        subcat = item.subcategory
        item_brief = ItemBrief(
            id=item.id,
            title=item.title,
            subcategory_id=item.subcategory_id,
            category_id=subcat.category_id if subcat is not None else None,
            photo=photo_to_out(item.photo),
        )
    return ProfileRatingOut(
        id=rating.id,
        item_id=rating.item_id,
        user_id=rating.user_id,
        description=rating.description,
        idea=rating.idea,
        quality=rating.quality,
        emotion=rating.emotion,
        structure=rating.structure,
        meaning=rating.meaning,
        re_experience=rating.re_experience,
        impression=rating.impression,
        result=round(float(rating.result), 2),
        icon=get_rank_icon(float(rating.result)),
        created_at=rating.created_at,
        user=UserBrief(id=rating.user.id, username=rating.user.username),
        item=item_brief,
    )
