from collections.abc import Sequence
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.rating import Rating
from app.schemas.catalog import RatingsAverages


@dataclass(slots=True)
class ItemRatingStats:
    avg_result: float
    ratings_count: int
    avg_attributes: RatingsAverages
    icon: str


def calculate_result(
    idea: int,
    quality: int,
    emotion: int,
    structure: int,
    meaning: int,
    re_experience: int,
    impression: int,
) -> float:
    """Compute weighted score in range 4.80..25.00 rounded to 2 decimals."""
    score = (
        0.8 * idea
        + 1.0 * quality
        + 0.6 * emotion
        + 0.85 * structure
        + 0.85 * meaning
        + 0.5 * re_experience
        + 0.2 * impression
    )
    return round(score, 2)


def get_rank_icon(score: float) -> str:
    """Map numeric rating score to its rank tier icon name."""
    if score <= 5:
        return "dirt"
    if score <= 10:
        return "bronze"
    if score <= 15:
        return "silver"
    if score <= 19:
        return "gold"
    if score <= 22:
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

    rows = db.execute(
        select(
            Rating.item_id,
            func.count(Rating.id),
            func.avg(Rating.result),
            func.avg(Rating.idea),
            func.avg(Rating.quality),
            func.avg(Rating.emotion),
            func.avg(Rating.structure),
            func.avg(Rating.meaning),
            func.avg(Rating.re_experience),
            func.avg(Rating.impression),
        )
        .where(Rating.item_id.in_(unique_ids))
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
