from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

ALLOWED_CARD_THEMES = {"diamond", "platinum", "gold", "silver", "bronze", "dirt"}


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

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


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserBrief(BaseModel):
    id: str
    username: str

    model_config = ConfigDict(from_attributes=True)


class UserOut(BaseModel):
    id: str
    username: str
    email: str
    role: str
    bio: str | None = None
    avatar_url: str | None = None
    card_theme: str = "diamond"
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProfileUpdateRequest(BaseModel):
    username: str | None = None
    bio: str | None = None
    card_theme: str | None = None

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

    @model_validator(mode="after")
    def reject_explicit_nulls(self) -> "ProfileUpdateRequest":
        if "username" in self.model_fields_set and self.username is None:
            raise ValueError("Username cannot be null")
        if "card_theme" in self.model_fields_set and self.card_theme is None:
            raise ValueError("card_theme cannot be null")
        return self


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class AuthPayload(BaseModel):
    user: UserOut
    token: str
