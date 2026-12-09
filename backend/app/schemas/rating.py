from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.schemas.auth import UserBrief
from app.schemas.catalog import ItemBrief


class RatingCreate(BaseModel):
    idea: int = Field(ge=1, le=5)
    quality: int = Field(ge=1, le=5)
    emotion: int = Field(ge=1, le=5)
    structure: int = Field(ge=1, le=5)
    meaning: int = Field(ge=1, le=5)
    re_experience: int = Field(ge=1, le=5)
    impression: int = Field(ge=1, le=10)
    description: str | None = None

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class RatingOut(BaseModel):
    id: str
    item_id: str
    user_id: str
    description: str | None = None
    idea: int
    quality: int
    emotion: int
    structure: int
    meaning: int
    re_experience: int
    impression: int
    result: float
    icon: str
    created_at: datetime
    user: UserBrief


class ProfileRatingOut(RatingOut):
    item: ItemBrief | None = None


class AlreadyRatedOut(BaseModel):
    already_rated: bool
    rating: RatingOut | None = None


class FavoriteToggleOut(BaseModel):
    item_id: str
    is_favorite: bool
