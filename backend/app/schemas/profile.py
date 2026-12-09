from pydantic import BaseModel

from app.schemas.auth import UserOut
from app.schemas.catalog import ItemOut
from app.schemas.rating import ProfileRatingOut


class ProfileStats(BaseModel):
    ratings_count: int
    avg_score_given: float
    favorites_count: int


class ProfileOut(BaseModel):
    user: UserOut
    stats: ProfileStats
    ratings: list[ProfileRatingOut]
    favorites: list[ItemOut]
