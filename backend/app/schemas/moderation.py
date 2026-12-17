from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ReportCreate(BaseModel):
    target_type: Literal["item", "rating", "comment", "user", "category", "subcategory"]
    target_id: str = Field(min_length=1, max_length=36)
    reason: Literal["duplicate", "broken_cover", "spam", "abuse", "nsfw", "other"]
    details: str | None = Field(default=None, max_length=1000)

    @field_validator("details")
    @classmethod
    def clean_details(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class ModerationActionRequest(BaseModel):
    action: Literal["approve", "hide", "delete", "warn", "dismiss", "resolve"]
    note: str | None = Field(default=None, max_length=500)


class MergeItemsRequest(BaseModel):
    source_item_id: str
    target_item_id: str
    reason: str | None = Field(default=None, max_length=500)


class ShadowbanRequest(BaseModel):
    enabled: bool
    reason: str | None = Field(default=None, max_length=500)


class FreezeUserRequest(BaseModel):
    days: int = Field(ge=0, le=365)
    reason: str | None = Field(default=None, max_length=280)


class WarnUserRequest(BaseModel):
    reason: str = Field(min_length=2, max_length=500)


class ChangeRoleRequest(BaseModel):
    role: Literal["user", "moderator", "admin"]
    reason: str | None = Field(default=None, max_length=500)


class RejectRegistrationRequest(BaseModel):
    reason: str = Field(min_length=5, max_length=1000)

    @field_validator("reason")
    @classmethod
    def clean_reason(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise ValueError("Укажите причину отказа (минимум 5 символов)")
        return cleaned


class ProfileClearRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=280)


class ProfileFieldLockRequest(BaseModel):
    locked: bool
    reason: str | None = Field(default=None, max_length=280)


class ReportOut(BaseModel):
    id: str
    reporter_username: str | None = None
    target_type: str
    target_id: str
    target_preview: str | None = None
    reason: str
    details: str | None = None
    status: str
    resolution_note: str | None = None
    created_at: datetime
    resolved_at: datetime | None = None


class EditRequestRejectRequest(BaseModel):
    comment: str

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3 or len(cleaned) > 500:
            raise ValueError("Comment must be between 3 and 500 characters")
        return cleaned


class EditRequestOut(BaseModel):
    id: str
    entity_type: str
    entity_id: str
    requester_id: str
    requester_username: str | None = None
    status: str
    proposed_name: str | None = None
    proposed_description: str | None = None
    proposed_photo_url: str | None = None
    proposed_thumbnail_url: str | None = None
    current_name: str | None = None
    current_description: str | None = None
    current_thumbnail_url: str | None = None
    reason: str
    reviewer_id: str | None = None
    review_comment: str | None = None
    created_at: datetime
    reviewed_at: datetime | None = None
