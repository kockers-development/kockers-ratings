from datetime import datetime
import json
import re
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

ALLOWED_CARD_THEMES = {"diamond", "platinum", "gold", "silver", "bronze", "dirt"}
ALLOWED_ACCENTS = {
    "auto",
    "lime",
    "cobalt",
    "diamond",
    "platinum",
    "gold",
    "silver",
    "bronze",
    "dirt",
}
_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
MAX_PASSWORD_BYTES = 72


def _check_password_bytes(value: str) -> str:
    if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError("Password must not exceed 72 bytes")
    return value


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    registration_reason: str | None = Field(default=None, max_length=1000)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Username must be at least 2 characters long")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)

    @field_validator("registration_reason")
    @classmethod
    def clean_registration_reason(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)


class UserBrief(BaseModel):
    id: str
    username: str
    avatar_url: str | None = None
    avatar_frame: str = "none"
    role: str = "user"

    model_config = ConfigDict(from_attributes=True)


class UserOut(BaseModel):
    id: str
    username: str
    email: str
    role: str
    bio: str | None = None
    avatar_url: str | None = None
    avatar_locked: bool = False
    avatar_lock_reason: str | None = None
    bio_locked: bool = False
    bio_lock_reason: str | None = None
    card_theme: str = "diamond"
    low_fx_mode: bool = False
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
    frozen_until: datetime | None = None
    freeze_reason: str | None = None
    warnings_count: int = 0
    approval_status: str = "approved"
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProfileUpdateRequest(BaseModel):
    username: str | None = None
    bio: str | None = None
    card_theme: str | None = None
    low_fx_mode: bool | None = None
    profile_banner_theme: str | None = None
    avatar_frame: str | None = None
    equipped_title: str | None = None
    profile_accent: str | None = None
    pinned_trophies: list[str] | None = None
    pinned_badges: list[str] | None = None
    profile_layout: dict[str, Any] | None = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2 or len(cleaned) > 64:
            raise ValueError("Username must be between 2 and 64 characters long")
        return cleaned

    @field_validator("bio")
    @classmethod
    def validate_bio(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        if len(cleaned) > 280:
            raise ValueError("Bio must be at most 280 characters long")
        return cleaned

    @field_validator("card_theme")
    @classmethod
    def validate_card_theme(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        if cleaned not in ALLOWED_CARD_THEMES:
            allowed = ", ".join(sorted(ALLOWED_CARD_THEMES))
            raise ValueError(f"card_theme must be one of: {allowed}")
        return cleaned

    @field_validator("profile_banner_theme", "avatar_frame")
    @classmethod
    def validate_reward_slug(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned or len(cleaned) > 64:
            raise ValueError("Customization ID must be between 1 and 64 characters")
        return cleaned

    @field_validator("equipped_title")
    @classmethod
    def validate_equipped_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        if len(cleaned) > 80:
            raise ValueError("equipped_title must be at most 80 characters")
        return cleaned

    @field_validator("profile_accent")
    @classmethod
    def validate_profile_accent(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if cleaned.lower() in ALLOWED_ACCENTS:
            return cleaned.lower()
        if _HEX_COLOR_RE.match(cleaned):
            return cleaned.upper()
        raise ValueError("Invalid profile_accent value")

    @field_validator("pinned_trophies")
    @classmethod
    def validate_pinned_trophies(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        deduped = list(dict.fromkeys(str(v).strip() for v in value if str(v).strip()))
        if len(deduped) > 4:
            raise ValueError("At most 4 trophies can be pinned")
        return deduped

    @field_validator("pinned_badges")
    @classmethod
    def validate_pinned_badges(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        deduped = list(dict.fromkeys(str(v).strip() for v in value if str(v).strip()))
        if len(deduped) > 6:
            raise ValueError("At most 6 badges can be pinned")
        return deduped

    @field_validator("profile_layout")
    @classmethod
    def validate_profile_layout(cls, value: dict[str, Any] | None) -> dict[str, Any] | None:
        if value is None:
            return None
        serialized = json.dumps(value, ensure_ascii=False)
        if len(serialized) > 4000:
            raise ValueError("profile_layout payload is too large")
        return value

    @model_validator(mode="after")
    def reject_explicit_nulls(self) -> "ProfileUpdateRequest":
        for field_name in (
            "username",
            "card_theme",
            "profile_banner_theme",
            "avatar_frame",
            "profile_accent",
            "pinned_trophies",
            "pinned_badges",
            "profile_layout",
        ):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("current_password", "new_password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=16, max_length=256)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("token")
    @classmethod
    def strip_token(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 16:
            raise ValueError("Invalid reset token")
        return cleaned

    @field_validator("new_password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)


class AuthPayload(BaseModel):
    user: UserOut
    token: str
