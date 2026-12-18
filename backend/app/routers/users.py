from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import ensure_not_frozen, get_current_user, get_optional_user
from app.models.catalog import Item, Subcategory
from app.models.rating import Favorite, Rating
from app.models.social import Collection, CollectionItem, Follow
from app.models.user import User
from app.schemas.auth import UserBrief
from app.schemas.profile import ProfileStats
from app.schemas.rating import ProfileRatingOut
from app.schemas.social import (
    CollectionSummaryOut,
    FollowToggleOut,
    PublicProfileOut,
    PublicUserCard,
)
from app.services.achievements import (
    get_user_unlocked_rewards,
    sync_user_achievements,
)
from app.services.analytics import (
    calculate_taste_compatibility,
    compute_user_recap,
)
from app.services.catalog_presenter import build_profile_rating_out
from app.services.media import resolve_media_url
from app.services.notifications import create_notification
from app.services.progression import (
    get_user_rank_info,
    get_user_season_stats_summary,
    get_user_trophies_list,
)
from app.services.ranking import get_rank_icon

router = APIRouter(prefix="/api/v1", tags=["Users & Feed"])


def _build_collection_summary(
    c: Collection, *, include_hidden: bool = False
) -> CollectionSummaryOut:
    visible_entries = [
        entry
        for entry in sorted(c.entries, key=lambda e: e.position)
        if entry.item is not None and (include_hidden or not entry.item.is_hidden)
    ]
    covers: list[str] = []
    for entry in visible_entries:
        if entry.item and entry.item.photo and len(covers) < 4:
            thumb_url = resolve_media_url(entry.item.photo.thumbnail_path)
            if thumb_url:
                covers.append(thumb_url)
    return CollectionSummaryOut(
        id=c.id,
        user_id=c.user_id,
        title=c.title,
        description=c.description,
        is_public=c.is_public,
        kind=c.kind,
        items_count=len(visible_entries),
        cover_urls=covers,
        created_at=c.created_at,
        updated_at=c.updated_at,
        user=UserBrief(
            id=c.user.id,
            username=c.user.username,
            avatar_url=c.user.avatar_url,
            role=c.user.role,
        ),
    )


@router.get("/users/{username}", response_model=PublicProfileOut)
def get_public_profile(
    username: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> PublicProfileOut:
    """Fetch a public user profile with stats, ratings, collections, achievements, and taste compatibility."""
    target = db.scalar(
        select(User).where(func.lower(User.username) == username.strip().lower())
    )
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    is_self = current_user is not None and current_user.id == target.id
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    hide_shadowbanned = target.is_shadowbanned and not is_self and not is_mod

    ratings_stmt = (
        select(Rating)
        .where(Rating.user_id == target.id)
        .options(
            joinedload(Rating.user),
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
        )
        .order_by(Rating.created_at.desc())
    )
    if hide_shadowbanned:
        ratings = []
    elif not is_self and not is_mod:
        ratings = db.scalars(
            ratings_stmt.where(Rating.is_hidden.is_(False))
        ).unique().all()
    else:
        ratings = db.scalars(ratings_stmt).unique().all()

    tier_distribution = {
        "diamond": 0,
        "platinum": 0,
        "gold": 0,
        "silver": 0,
        "bronze": 0,
        "dirt": 0,
    }
    attr_keys = (
        "idea",
        "quality",
        "emotion",
        "structure",
        "meaning",
        "re_experience",
        "impression",
    )
    if ratings:
        scores = [float(r.result) for r in ratings]
        avg_given = round(sum(scores) / len(scores), 2)
        highest_score = round(max(scores), 2)
        lowest_score = round(min(scores), 2)
        reviews_written_count = sum(
            1 for r in ratings if r.description and r.description.strip()
        )
        cat_counts: Counter[str] = Counter()
        for r in ratings:
            tier_distribution[get_rank_icon(float(r.result))] += 1
            if r.item and r.item.subcategory and r.item.subcategory.category:
                cat_counts[r.item.subcategory.category.name] += 1
        avg_attributes = {}
        for k in attr_keys:
            vals = [float(getattr(r, k)) for r in ratings if (getattr(r, k) or 0) > 0]
            avg_attributes[k] = round(sum(vals) / len(vals), 2) if vals else 0.0
        top_category = cat_counts.most_common(1)[0][0] if cat_counts else None
    else:
        avg_given = 0.0
        highest_score = None
        lowest_score = None
        reviews_written_count = 0
        avg_attributes = {k: 0.0 for k in attr_keys}
        top_category = None

    favorites_count = (
        db.scalar(select(func.count(Favorite.id)).where(Favorite.user_id == target.id))
        or 0
    )
    created_items_count = (
        db.scalar(select(func.count(Item.id)).where(Item.created_by == target.id)) or 0
    )

    collections = db.scalars(
        select(Collection)
        .where(Collection.user_id == target.id, Collection.is_public.is_(True))
        .options(
            joinedload(Collection.user),
            joinedload(Collection.entries)
            .joinedload(CollectionItem.item)
            .joinedload(Item.photo),
        )
        .order_by(Collection.updated_at.desc())
    ).unique().all()

    followers_count = (
        db.scalar(select(func.count(Follow.id)).where(Follow.following_id == target.id))
        or 0
    )
    following_count = (
        db.scalar(select(func.count(Follow.id)).where(Follow.follower_id == target.id))
        or 0
    )
    is_following = False
    compatibility = None
    if current_user is not None and not is_self:
        is_following = (
            db.scalar(
                select(Follow.id).where(
                    Follow.follower_id == current_user.id,
                    Follow.following_id == target.id,
                )
            )
            is not None
        )
        if not hide_shadowbanned:
            compatibility = calculate_taste_compatibility(db, current_user.id, target.id)

    achievements = sync_user_achievements(db, target)
    if db.new or db.dirty:
        db.commit()
        db.refresh(target)

    recap_data = None if hide_shadowbanned else compute_user_recap(db, target.id, "month")

    return PublicProfileOut(
        user=PublicUserCard.model_validate(target),
        stats=ProfileStats(
            ratings_count=len(ratings),
            avg_score_given=avg_given,
            favorites_count=int(favorites_count),
            created_items_count=int(created_items_count),
            reviews_written_count=reviews_written_count,
            highest_score=highest_score,
            lowest_score=lowest_score,
            tier_distribution=tier_distribution,
            avg_attributes=avg_attributes,
            top_category=top_category,
        ),
        ratings=[build_profile_rating_out(r) for r in ratings[:50]],
        public_collections=[
            _build_collection_summary(c, include_hidden=is_mod) for c in collections
        ],
        user_rank=get_user_rank_info(int(target.total_kxp or 0)),
        season_stats=get_user_season_stats_summary(db, target.id),
        trophies=get_user_trophies_list(db, target.id),
        achievements=achievements,
        unlocked_rewards=get_user_unlocked_rewards(db, target),
        recap=recap_data,
        compatibility=compatibility,
        followers_count=int(followers_count),
        following_count=int(following_count),
        is_following=is_following,
    )


@router.get("/users/{username}/compatibility")
def get_taste_compatibility(
    username: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Compute taste compatibility with a target user."""
    target = db.scalar(
        select(User).where(func.lower(User.username) == username.strip().lower())
    )
    is_self = target is not None and current_user.id == target.id
    is_mod = current_user.role in ("admin", "moderator")
    if target is None or (target.is_shadowbanned and not is_self and not is_mod):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return calculate_taste_compatibility(db, current_user.id, target.id)


@router.post("/users/{username}/follow", response_model=FollowToggleOut)
def toggle_follow(
    username: str,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> FollowToggleOut:
    """Follow or unfollow another user."""
    target = db.scalar(
        select(User).where(func.lower(User.username) == username.strip().lower())
    )
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    if target.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot follow yourself",
        )

    existing = db.scalar(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == target.id,
        )
    )
    if existing is not None:
        db.delete(existing)
        is_following = False
    else:
        db.add(Follow(follower_id=current_user.id, following_id=target.id))
        is_following = True
        create_notification(
            db,
            user_id=target.id,
            kind="new_follower",
            title="Новый подписчик",
            body=f"На ваши оценки подписался @{current_user.username}.",
            link=f"/u/{current_user.username}",
        )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        is_following = (
            db.scalar(
                select(Follow.id).where(
                    Follow.follower_id == current_user.id,
                    Follow.following_id == target.id,
                )
            )
            is not None
        )

    followers_count = (
        db.scalar(select(func.count(Follow.id)).where(Follow.following_id == target.id))
        or 0
    )
    return FollowToggleOut(
        username=target.username,
        is_following=is_following,
        followers_count=int(followers_count),
    )


@router.get("/users/{username}/followers", response_model=list[UserBrief])
def list_followers(
    username: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[UserBrief]:
    target = db.scalar(
        select(User).where(func.lower(User.username) == username.strip().lower())
    )
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    users = db.scalars(
        select(User)
        .join(Follow, Follow.follower_id == User.id)
        .where(Follow.following_id == target.id)
        .order_by(Follow.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return [UserBrief.model_validate(u) for u in users]


@router.get("/users/{username}/following", response_model=list[UserBrief])
def list_following(
    username: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[UserBrief]:
    target = db.scalar(
        select(User).where(func.lower(User.username) == username.strip().lower())
    )
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    users = db.scalars(
        select(User)
        .join(Follow, Follow.following_id == User.id)
        .where(Follow.follower_id == target.id)
        .order_by(Follow.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return [UserBrief.model_validate(u) for u in users]


@router.get("/feed", response_model=list[ProfileRatingOut])
def get_following_feed(
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProfileRatingOut]:
    """Activity feed of latest ratings from users that the current user follows."""
    followed_ids = list(
        db.scalars(
            select(Follow.following_id).where(Follow.follower_id == current_user.id)
        ).all()
    )
    if not followed_ids:
        return []

    ratings = db.scalars(
        select(Rating)
        .join(User, Rating.user_id == User.id)
        .join(Item, Rating.item_id == Item.id)
        .where(
            Rating.user_id.in_(followed_ids),
            Rating.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
            Item.is_hidden.is_(False),
        )
        .options(
            joinedload(Rating.user),
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
        )
        .order_by(Rating.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).unique().all()

    return [build_profile_rating_out(r) for r in ratings]
