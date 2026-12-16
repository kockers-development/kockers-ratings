from typing import Any

from pydantic import BaseModel, Field

from app.schemas.auth import UserOut
from app.schemas.catalog import ItemOut
from app.schemas.rating import ProfileRatingOut


def _default_tier_distribution() -> dict[str, int]:
    return {
        "diamond": 0,
        "platinum": 0,
        "gold": 0,
        "silver": 0,
        "bronze": 0,
        "dirt": 0,
    }


def _default_avg_attributes() -> dict[str, float]:
    return {
        "idea": 0.0,
        "quality": 0.0,
        "emotion": 0.0,
        "structure": 0.0,
        "meaning": 0.0,
        "re_experience": 0.0,
        "impression": 0.0,
    }


class ProfileStats(BaseModel):
    ratings_count: int
    avg_score_given: float
    favorites_count: int
    created_items_count: int = 0
    reviews_written_count: int = 0
    highest_score: float | None = None
    lowest_score: float | None = None
    tier_distribution: dict[str, int] = Field(
        default_factory=_default_tier_distribution
    )
    avg_attributes: dict[str, float] = Field(default_factory=_default_avg_attributes)
    top_category: str | None = None


class ProfileOut(BaseModel):
    user: UserOut
    stats: ProfileStats
    ratings: list[ProfileRatingOut]
    favorites: list[ItemOut]
    created_items: list[ItemOut] = Field(default_factory=list)
    user_rank: dict[str, Any] = Field(default_factory=dict)
    season_stats: dict[str, Any] = Field(default_factory=dict)
    trophies: list[dict[str, Any]] = Field(default_factory=list)
    achievements: list[dict[str, Any]] = Field(default_factory=list)
    unlocked_rewards: dict[str, Any] = Field(default_factory=dict)
    recap: dict[str, Any] | None = None
    followers_count: int = 0
    following_count: int = 0
