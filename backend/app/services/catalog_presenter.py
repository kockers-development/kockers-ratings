from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Item, Photo
from app.models.progression import SeasonPick
from app.models.rating import Favorite, Rating
from app.models.social import RatingComment, RatingReaction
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
from app.services.media import resolve_media_url
from app.services.ranking import get_items_rating_stats, get_rank_icon


def photo_to_out(photo: Photo | None) -> PhotoOut | None:
    """Convert a Photo ORM record into a public PhotoOut payload."""
    if photo is None:
        return None
    return PhotoOut(
        id=photo.id,
        url=resolve_media_url(photo.path) or "",
        thumbnail_url=resolve_media_url(photo.thumbnail_path) or "",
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

    season_picks_rows = db.execute(
        select(SeasonPick.item_id, SeasonPick.badge_label)
        .where(SeasonPick.item_id.in_(item_ids))
        .order_by(SeasonPick.year.asc(), SeasonPick.awarded_at.asc())
    ).all()
    season_badges_map: dict[str, list[str]] = {}
    for p_item_id, badge_label in season_picks_rows:
        season_badges_map.setdefault(p_item_id, []).append(badge_label)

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
                season_badges=season_badges_map.get(item.id, []),
                photo=photo_to_out(item.photo),
                subcategory=subcat_brief,
            )
        )
    return result


def build_rating_out(
    rating: Rating,
    likes_count: int = 0,
    dislikes_count: int = 0,
    user_reaction: int = 0,
    comments_count: int = 0,
) -> RatingOut:
    """Serialize a Rating ORM instance with its user brief, reactions, and rank icon."""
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
        raw_result=round(float(getattr(rating, "raw_result", 0.0) or 0.0), 2),
        penalty=round(float(getattr(rating, "penalty", 0.0) or 0.0), 2),
        icon=get_rank_icon(float(rating.result)),
        created_at=rating.created_at,
        updated_at=rating.updated_at,
        likes_count=likes_count,
        dislikes_count=dislikes_count,
        user_reaction=user_reaction,
        comments_count=comments_count,
        user=UserBrief(
            id=rating.user.id,
            username=rating.user.username,
            avatar_url=rating.user.avatar_url,
            avatar_frame=getattr(rating.user, "avatar_frame", "none") or "none",
            role=rating.user.role,
        ),
    )


def build_ratings_out_bulk(
    db: Session,
    ratings: Sequence[Rating],
    current_user: User | None = None,
) -> list[RatingOut]:
    """Serialize ratings in bulk with reaction counts and comment counts."""
    if not ratings:
        return []

    rating_ids = [r.id for r in ratings]
    likes_map: dict[str, int] = {}
    dislikes_map: dict[str, int] = {}
    user_react_map: dict[str, int] = {}
    comments_map: dict[str, int] = {}

    reactions = db.scalars(
        select(RatingReaction).where(RatingReaction.rating_id.in_(rating_ids))
    ).all()
    for react in reactions:
        if react.value == 1:
            likes_map[react.rating_id] = likes_map.get(react.rating_id, 0) + 1
        elif react.value == -1:
            dislikes_map[react.rating_id] = dislikes_map.get(react.rating_id, 0) + 1
        if current_user is not None and react.user_id == current_user.id:
            user_react_map[react.rating_id] = react.value

    comments = db.scalars(
        select(RatingComment)
        .join(User, RatingComment.user_id == User.id)
        .where(
            RatingComment.rating_id.in_(rating_ids),
            RatingComment.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
        )
    ).all()
    for c in comments:
        comments_map[c.rating_id] = comments_map.get(c.rating_id, 0) + 1

    return [
        build_rating_out(
            r,
            likes_count=likes_map.get(r.id, 0),
            dislikes_count=dislikes_map.get(r.id, 0),
            user_reaction=user_react_map.get(r.id, 0),
            comments_count=comments_map.get(r.id, 0),
        )
        for r in ratings
    ]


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
        raw_result=round(float(getattr(rating, "raw_result", 0.0) or 0.0), 2),
        penalty=round(float(getattr(rating, "penalty", 0.0) or 0.0), 2),
        icon=get_rank_icon(float(rating.result)),
        created_at=rating.created_at,
        updated_at=rating.updated_at,
        user=UserBrief(
            id=rating.user.id,
            username=rating.user.username,
            avatar_url=rating.user.avatar_url,
            avatar_frame=getattr(rating.user, "avatar_frame", "none") or "none",
            role=rating.user.role,
        ),
        item=item_brief,
    )
