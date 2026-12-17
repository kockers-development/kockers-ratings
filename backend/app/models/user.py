from datetime import datetime, timezone
import json
from typing import Any
import uuid

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _safe_json_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(x) for x in parsed]
    except (TypeError, ValueError):
        pass
    return []


def _safe_json_dict(raw: str | None) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except (TypeError, ValueError):
        pass
    return {}


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    username: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="user", nullable=False)
    bio: Mapped[str | None] = mapped_column(String(280), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    avatar_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    avatar_lock_reason: Mapped[str | None] = mapped_column(String(280), nullable=True)
    bio_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    bio_lock_reason: Mapped[str | None] = mapped_column(String(280), nullable=True)
    card_theme: Mapped[str] = mapped_column(
        String(20), default="diamond", nullable=False
    )
    is_shadowbanned: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    frozen_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    freeze_reason: Mapped[str | None] = mapped_column(String(280), nullable=True)
    warnings_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    low_fx_mode: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    total_kxp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_rating_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    uniform_rating_streak: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    profile_banner_theme: Mapped[str] = mapped_column(
        String(64), default="default", nullable=False
    )
    avatar_frame: Mapped[str] = mapped_column(
        String(64), default="none", nullable=False
    )
    equipped_title: Mapped[str | None] = mapped_column(String(80), nullable=True)
    profile_accent: Mapped[str] = mapped_column(
        String(32), default="auto", nullable=False
    )
    pinned_trophies_json: Mapped[str] = mapped_column(
        Text, default="[]", nullable=False
    )
    pinned_badges_json: Mapped[str] = mapped_column(
        Text, default="[]", nullable=False
    )
    profile_layout_json: Mapped[str] = mapped_column(
        Text, default="{}", nullable=False
    )
    token_valid_after: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    approval_status: Mapped[str] = mapped_column(
        String(20), default="approved", nullable=False
    )
    registration_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    approved_by_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    ratings = relationship(
        "Rating", back_populates="user", cascade="all, delete-orphan"
    )
    favorites = relationship(
        "Favorite", back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def pinned_trophies(self) -> list[str]:
        return _safe_json_list(self.pinned_trophies_json)

    @property
    def pinned_badges(self) -> list[str]:
        return _safe_json_list(self.pinned_badges_json)

    @property
    def profile_layout(self) -> dict[str, Any]:
        return _safe_json_dict(self.profile_layout_json)

    @property
    def user_rank(self) -> dict[str, Any]:
        from app.services.progression import get_user_rank_info

        return get_user_rank_info(int(self.total_kxp or 0))


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    jti: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    revoked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    token_hash: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user = relationship("User")
