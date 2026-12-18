from collections.abc import Sequence
from dataclasses import dataclass

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.rating import Rating
from app.models.user import User
from app.schemas.catalog import RatingsAverages


@dataclass(slots=True)
class ItemRatingStats:
    avg_result: float
    ratings_count: int
    avg_attributes: RatingsAverages
    icon: str


CRITERIA_WEIGHTS: dict[str, float] = {
    "quality": 1.0,
    "emotion": 0.9,
    "idea": 0.8,
    "structure": 0.7,
    "meaning": 0.6,
    "re_experience": 0.6,
    "impression": 0.2,
}


def calculate_score_breakdown(
    idea: int | None = None,
    quality: int | None = None,
    emotion: int | None = None,
    structure: int | None = None,
    meaning: int | None = None,
    re_experience: int | None = None,
    impression: int | None = None,
) -> tuple[float, float, float]:
    """Compute Kockers v2.3 score breakdown: (total, raw, penalty) supporting skipped (None/<=0) criteria."""
    scores = {
        "quality": quality,
        "emotion": emotion,
        "idea": idea,
        "structure": structure,
        "meaning": meaning,
        "re_experience": re_experience,
        "impression": impression,
    }
    active_entries: list[tuple[str, int, float]] = []
    for key, weight in CRITERIA_WEIGHTS.items():
        val = scores[key]
        if val is not None and int(val) > 0:
            active_entries.append((key, int(val), weight))

    if not active_entries:
        raise ValueError("At least one criterion must be rated")

    active_max = sum(
        (10.0 if key == "impression" else 5.0) * weight
        for key, _, weight in active_entries
    )
    scale = 25.0 / active_max

    raw_sum = 0.0
    penalty_sum = 0.0
    for _, score, weight in active_entries:
        raw_sum += score * weight
        if score < 2:
            penalty_sum += (2 - score) * 2 * weight

    raw_val = raw_sum * scale
    penalty_val = penalty_sum * scale
    total = round(min(25.0, max(1.0, raw_val - penalty_val)), 2)
    return total, round(raw_val, 2), round(penalty_val, 2)


def calculate_result(
    idea: int | None = None,
    quality: int | None = None,
    emotion: int | None = None,
    structure: int | None = None,
    meaning: int | None = None,
    re_experience: int | None = None,
    impression: int | None = None,
) -> float:
    """Compute weighted Kockers v2.3 score in range 1.00..25.00 rounded to 2 decimals."""
    total, _, _ = calculate_score_breakdown(
        idea=idea,
        quality=quality,
        emotion=emotion,
        structure=structure,
        meaning=meaning,
        re_experience=re_experience,
        impression=impression,
    )
    return total


def get_rank_icon(score: float) -> str:
    """Map numeric rating score (v2.3 thresholds) to its rank tier icon name."""
    if score < 6.0:
        return "dirt"
    if score < 11.0:
        return "bronze"
    if score < 15.5:
        return "silver"
    if score < 19.5:
        return "gold"
    if score < 23.0:
        return "platinum"
    return "diamond"


def _empty_stats() -> ItemRatingStats:
    return ItemRatingStats(
        avg_result=0.0,
        ratings_count=0,
        avg_attributes=RatingsAverages(),
        icon="dirt",
    )


def get_items_rating_stats(
    db: Session, item_ids: Sequence[str]
) -> dict[str, ItemRatingStats]:
    """Batch-fetch aggregated rating stats for a list of item IDs in one SQL query."""
    unique_ids = list(dict.fromkeys(item_ids))
    if not unique_ids:
        return {}

    result_map: dict[str, ItemRatingStats] = {
        item_id: _empty_stats() for item_id in unique_ids
    }

    def _pos_avg(col):
        return func.avg(case((col > 0, col), else_=None))

    rows = db.execute(
        select(
            Rating.item_id,
            func.count(Rating.id),
            func.avg(Rating.result),
            _pos_avg(Rating.idea),
            _pos_avg(Rating.quality),
            _pos_avg(Rating.emotion),
            _pos_avg(Rating.structure),
            _pos_avg(Rating.meaning),
            _pos_avg(Rating.re_experience),
            _pos_avg(Rating.impression),
        )
        .join(User, Rating.user_id == User.id)
        .where(
            Rating.item_id.in_(unique_ids),
            Rating.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
        )
        .group_by(Rating.item_id)
    ).all()

    for row in rows:
        (
            item_id,
            count,
            avg_res,
            avg_idea,
            avg_quality,
            avg_emotion,
            avg_structure,
            avg_meaning,
            avg_re_exp,
            avg_impression,
        ) = row
        rounded_result = round(float(avg_res or 0.0), 2)
        result_map[item_id] = ItemRatingStats(
            avg_result=rounded_result,
            ratings_count=int(count or 0),
            avg_attributes=RatingsAverages(
                idea=round(float(avg_idea or 0.0), 2),
                quality=round(float(avg_quality or 0.0), 2),
                emotion=round(float(avg_emotion or 0.0), 2),
                structure=round(float(avg_structure or 0.0), 2),
                meaning=round(float(avg_meaning or 0.0), 2),
                re_experience=round(float(avg_re_exp or 0.0), 2),
                impression=round(float(avg_impression or 0.0), 2),
            ),
            icon=get_rank_icon(rounded_result) if count else "dirt",
        )

    return result_map
