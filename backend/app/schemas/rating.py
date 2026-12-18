from datetime import datetime

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.auth import UserBrief
from app.schemas.catalog import ItemBrief


class RatingCreate(BaseModel):
    idea: int | None = Field(default=None, ge=1, le=5)
    quality: int | None = Field(default=None, ge=1, le=5)
    emotion: int | None = Field(default=None, ge=1, le=5)
    structure: int | None = Field(default=None, ge=1, le=5)
    meaning: int | None = Field(default=None, ge=1, le=5)
    re_experience: int | None = Field(default=None, ge=1, le=5)
    impression: int | None = Field(default=None, ge=1, le=10)
    description: str | None = Field(default=None, max_length=5000)

    @model_validator(mode="after")
    def ensure_at_least_one_criterion(self) -> "RatingCreate":
        if all(
            getattr(self, key) is None
            for key in (
                "idea",
                "quality",
                "emotion",
                "structure",
                "meaning",
                "re_experience",
                "impression",
            )
        ):
            raise ValueError("At least one criterion must be rated")
        return self

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class RatingUpdate(BaseModel):
    idea: int | None = Field(default=None, ge=1, le=5)
    quality: int | None = Field(default=None, ge=1, le=5)
    emotion: int | None = Field(default=None, ge=1, le=5)
    structure: int | None = Field(default=None, ge=1, le=5)
    meaning: int | None = Field(default=None, ge=1, le=5)
    re_experience: int | None = Field(default=None, ge=1, le=5)
    impression: int | None = Field(default=None, ge=1, le=10)
    description: str | None = Field(default=None, max_length=5000)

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
    idea: int | None = None
    quality: int | None = None
    emotion: int | None = None
    structure: int | None = None
    meaning: int | None = None
    re_experience: int | None = None
    impression: int | None = None
    result: float
    raw_result: float = 0.0
    penalty: float = 0.0
    icon: str
    created_at: datetime
    updated_at: datetime | None = None
    likes_count: int = 0
    dislikes_count: int = 0
    user_reaction: int = 0
    comments_count: int = 0
    user: UserBrief


class RatingHistoryOut(BaseModel):
    id: str
    rating_id: str
    old_result: float
    new_result: float
    old_description: str | None = None
    new_description: str | None = None
    old_scores: dict[str, int | None]
    new_scores: dict[str, int | None]
    edited_at: datetime


class RatingReactionRequest(BaseModel):
    value: int = Field(ge=-1, le=1)


class RatingReactionOut(BaseModel):
    rating_id: str
    likes_count: int
    dislikes_count: int
    user_reaction: int


class RatingCommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    parent_id: str | None = None

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Comment cannot be empty")
        return cleaned


class RatingCommentOut(BaseModel):
    id: str
    rating_id: str
    user_id: str
    parent_id: str | None = None
    content: str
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
