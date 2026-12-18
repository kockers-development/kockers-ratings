from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Category, Item, Subcategory
from app.models.rating import Rating
from app.models.social import Collection, Follow, RatingReaction
from app.models.user import User
from app.services.media import resolve_media_url
from app.services.ranking import get_rank_icon

ATTR_KEYS = (
    "idea",
    "quality",
    "emotion",
    "structure",
    "meaning",
    "re_experience",
    "impression",
)


def calculate_taste_compatibility(
    db: Session, viewer_id: str, target_id: str
) -> dict[str, Any]:
    """Compute taste compatibility % between two users based on shared rated items."""
    if viewer_id == target_id:
        return {"percentage": 100.0, "shared_count": 0, "shared_items": []}

    viewer = db.get(User, viewer_id)
    target = db.get(User, target_id)
    if (
        viewer is None
        or target is None
        or viewer.is_shadowbanned
        or target.is_shadowbanned
    ):
        return {"percentage": None, "shared_count": 0, "shared_items": []}

    viewer_ratings = {
        r.item_id: r
        for r in db.scalars(
            select(Rating)
            .join(Item, Rating.item_id == Item.id)
            .where(
                Rating.user_id == viewer_id,
                Rating.is_hidden.is_(False),
                Item.is_hidden.is_(False),
            )
        ).all()
    }
    if not viewer_ratings:
        return {"percentage": None, "shared_count": 0, "shared_items": []}

    target_ratings = db.scalars(
        select(Rating)
        .join(Item, Rating.item_id == Item.id)
        .where(
            Rating.user_id == target_id,
            Rating.is_hidden.is_(False),
            Item.is_hidden.is_(False),
            Rating.item_id.in_(list(viewer_ratings.keys())),
        )
        .options(
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item).joinedload(Item.subcategory),
        )
    ).unique().all()

    if not target_ratings:
        return {"percentage": None, "shared_count": 0, "shared_items": []}

    diffs: list[float] = []
    shared_items: list[dict[str, Any]] = []
    for tr in target_ratings:
        vr = viewer_ratings[tr.item_id]
        diff = abs(float(vr.result) - float(tr.result))
        diffs.append(diff)
        if tr.item is not None:
            shared_items.append(
                {
                    "item_id": tr.item.id,
                    "title": tr.item.title,
                    "category_id": tr.item.subcategory.category_id
                    if tr.item.subcategory
                    else None,
                    "subcategory_id": tr.item.subcategory_id,
                    "thumbnail_url": resolve_media_url(tr.item.photo.thumbnail_path)
                    if tr.item.photo
                    else None,
                    "viewer_score": round(float(vr.result), 2),
                    "target_score": round(float(tr.result), 2),
                    "diff": round(float(vr.result) - float(tr.result), 2),
                }
            )

    avg_diff = sum(diffs) / len(diffs)
    # Max possible difference in v2.3 score scale 1.00..25.00 is 24.00
    similarity = max(0.0, min(100.0, round((1.0 - avg_diff / 24.0) * 100.0, 1)))
    shared_items.sort(key=lambda x: abs(x["diff"]))
    return {
        "percentage": similarity,
        "shared_count": len(shared_items),
        "shared_items": shared_items[:12],
    }


def compute_user_achievements(db: Session, user_id: str) -> list[dict[str, Any]]:
    """Compute and sync all 52 server-side achievements and progress for a user."""
    user = db.get(User, user_id)
    if user is None:
        return []
    from app.services.achievements import sync_user_achievements

    return sync_user_achievements(db, user)


def compute_user_recap(
    db: Session, user_id: str, period: str = "month"
) -> dict[str, Any]:
    """Build personal recap dashboard ('Your month / year in ratings')."""
    days = 365 if period == "year" else 30
    since = datetime.now(timezone.utc) - timedelta(days=days)

    ratings = db.scalars(
        select(Rating)
        .join(Item, Rating.item_id == Item.id)
        .where(
            Rating.user_id == user_id,
            Rating.is_hidden.is_(False),
            Item.is_hidden.is_(False),
            Rating.created_at >= since,
        )
        .options(
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
            joinedload(Rating.item).joinedload(Item.photo),
        )
        .order_by(Rating.created_at.desc())
    ).unique().all()

    rank_dist = {
        "diamond": 0,
        "platinum": 0,
        "gold": 0,
        "silver": 0,
        "bronze": 0,
        "dirt": 0,
    }
    if not ratings:
        return {
            "period": "year" if period == "year" else "month",
            "ratings_count": 0,
            "avg_score": 0.0,
            "avg_rank": "dirt",
            "favorite_category": None,
            "highest_rated": None,
            "lowest_rated": None,
            "rank_distribution": rank_dist,
            "top_criterion": None,
        }

    scores = [float(r.result) for r in ratings]
    avg_score = round(sum(scores) / len(scores), 2)
    cat_counter: Counter[str] = Counter()
    for r in ratings:
        tier = get_rank_icon(float(r.result))
        rank_dist[tier] += 1
        if r.item and r.item.subcategory and r.item.subcategory.category:
            cat_counter[r.item.subcategory.category.name] += 1

    highest = max(ratings, key=lambda r: float(r.result))
    lowest = min(ratings, key=lambda r: float(r.result))

    def _brief(r: Rating) -> dict[str, Any] | None:
        if r.item is None:
            return None
        return {
            "item_id": r.item.id,
            "title": r.item.title,
            "score": round(float(r.result), 2),
            "rank": get_rank_icon(float(r.result)),
            "category_id": r.item.subcategory.category_id
            if r.item.subcategory
            else None,
            "subcategory_id": r.item.subcategory_id,
            "thumbnail_url": resolve_media_url(r.item.photo.thumbnail_path)
            if r.item.photo
            else None,
        }

    # Normalize criteria to 0..1 to find user's highest-scoring criterion (ignoring skipped 0/None)
    criterion_avgs: dict[str, float] = {}
    for k in ATTR_KEYS:
        vals = [float(getattr(r, k)) for r in ratings if (getattr(r, k) or 0) > 0]
        if vals:
            max_val = 10.0 if k == "impression" else 5.0
            criterion_avgs[k] = (sum(vals) / len(vals)) / max_val
    top_criterion = max(criterion_avgs, key=criterion_avgs.get) if criterion_avgs else None

    return {
        "period": "year" if period == "year" else "month",
        "ratings_count": len(ratings),
        "avg_score": avg_score,
        "avg_rank": get_rank_icon(avg_score),
        "favorite_category": cat_counter.most_common(1)[0][0]
        if cat_counter
        else None,
        "highest_rated": _brief(highest),
        "lowest_rated": _brief(lowest),
        "rank_distribution": rank_dist,
        "top_criterion": top_criterion,
    }
