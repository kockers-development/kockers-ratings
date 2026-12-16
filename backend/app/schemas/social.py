from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.auth import UserBrief
from app.schemas.catalog import ItemOut
from app.schemas.profile import ProfileStats
from app.schemas.rating import ProfileRatingOut


class CollectionCreate(BaseModel):
    title: str = Field(min_length=2, max_length=140)
    description: str | None = Field(default=None, max_length=1000)
    is_public: bool = True
    kind: Literal["list", "tierlist"] = "list"

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Collection title must be at least 2 characters")
        return cleaned


class CollectionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=140)
    description: str | None = Field(default=None, max_length=1000)
    is_public: bool | None = None
    kind: Literal["list", "tierlist"] | None = None


class CollectionEntryAdd(BaseModel):
    item_id: str
    position: int = 0
    tier_label: str | None = Field(default=None, max_length=20)
    note: str | None = Field(default=None, max_length=280)


class CollectionEntryUpdate(BaseModel):
    position: int | None = None
    tier_label: str | None = Field(default=None, max_length=20)
    note: str | None = Field(default=None, max_length=280)


class CollectionEntryOut(BaseModel):
    id: str
    item_id: str
    position: int
    tier_label: str | None = None
    note: str | None = None
    created_at: datetime
    item: ItemOut


class CollectionSummaryOut(BaseModel):
    id: str
    user_id: str
    title: str
    description: str | None = None
    is_public: bool
    kind: str
    items_count: int = 0
    cover_urls: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    user: UserBrief


class CollectionDetailOut(CollectionSummaryOut):
    entries: list[CollectionEntryOut] = Field(default_factory=list)


class PublicUserCard(BaseModel):
    id: str
    username: str
    role: str
    bio: str | None = None
    avatar_url: str | None = None
    card_theme: str = "diamond"
    total_kxp: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    user_rank: dict[str, Any] = Field(default_factory=dict)
    profile_banner_theme: str = "default"
    avatar_frame: str = "none"
    equipped_title: str | None = None
    profile_accent: str = "auto"
    pinned_trophies: list[str] = Field(default_factory=list)
    pinned_badges: list[str] = Field(default_factory=list)
    profile_layout: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PublicProfileOut(BaseModel):
    user: PublicUserCard
    stats: ProfileStats
    ratings: list[ProfileRatingOut]
    public_collections: list[CollectionSummaryOut] = Field(default_factory=list)
    user_rank: dict[str, Any] = Field(default_factory=dict)
    season_stats: dict[str, Any] = Field(default_factory=dict)
    trophies: list[dict[str, Any]] = Field(default_factory=list)
    achievements: list[dict[str, Any]] = Field(default_factory=list)
    unlocked_rewards: dict[str, Any] = Field(default_factory=dict)
    recap: dict[str, Any] | None = None
    compatibility: dict[str, Any] | None = None
    followers_count: int = 0
    following_count: int = 0
    is_following: bool = False


class FollowToggleOut(BaseModel):
    username: str
    is_following: bool
    followers_count: int


class NotificationOut(BaseModel):
    id: str
    kind: str
    title: str
    body: str
    link: str | None = None
    is_read: bool
    created_at: datetime


class NotificationsResponse(BaseModel):
    unread_count: int
    items: list[NotificationOut]
