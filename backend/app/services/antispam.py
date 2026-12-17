from datetime import datetime, timedelta, timezone
import re

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.moderation import AutoFlag
from app.models.rating import Rating
from app.models.user import User

_LINK_RE = re.compile(
    r"(https?://|www\.|t\.me/|discord\.gg/|bit\.ly/|tinyurl\.com/)", re.IGNORECASE
)

_STOP_WORDS = (
    "бляд",
    "блять",
    "пизд",
    "хуй",
    "хуе",
    "хуя",
    "ебат",
    "ебан",
    "ёбан",
    "мудак",
    "сука",
    "пидор",
    "fuck",
    "shit",
    "bitch",
    "cunt",
    "nigger",
    "faggot",
)


def is_newcomer(db: Session, user: User) -> bool:
    """Return True if a regular user hasn't passed the Trust Level threshold yet."""
    if user.role in ("admin", "moderator"):
        return False

    hours = settings.TRUST_NEW_ACCOUNT_HOURS
    min_ratings = settings.TRUST_MIN_RATINGS
    if hours <= 0 and min_ratings <= 0:
        return False
    if hours <= 0 and getattr(user, "approval_status", "approved") == "approved":
        return False

    now = datetime.now(timezone.utc)
    created = user.created_at
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)

    too_new = hours > 0 and (now - created) < timedelta(hours=hours)
    if too_new:
        return True

    if min_ratings > 0:
        ratings_count = (
            db.scalar(select(func.count(Rating.id)).where(Rating.user_id == user.id))
            or 0
        )
        if ratings_count < min_ratings:
            return True

    return False


def contains_stop_words(text: str | None) -> bool:
    if not text:
        return False
    lowered = text.lower()
    return any(word in lowered for word in _STOP_WORDS)


def contains_links(text: str | None) -> bool:
    if not text:
        return False
    return bool(_LINK_RE.search(text))


def check_rating_antispam(
    db: Session,
    user: User,
    item_id: str,
    rating: Rating,
) -> list[str]:
    """Run soft anti-spam & raid checks on a rating, creating AutoFlags for moderation."""
    triggered: list[str] = []
    text = (rating.description or "").strip()

    # 1. Raid / extreme score spike detection (>=5 extreme ratings within 15 minutes)
    if float(rating.result) <= 5.0 or float(rating.result) >= 24.5:
        window_start = datetime.now(timezone.utc) - timedelta(minutes=15)
        recent_extremes = (
            db.scalar(
                select(func.count(Rating.id)).where(
                    Rating.item_id == item_id,
                    Rating.created_at >= window_start,
                    (Rating.result <= 5.0) | (Rating.result >= 24.5),
                )
            )
            or 0
        )
        if recent_extremes >= 5:
            existing_raid_flag = db.scalar(
                select(AutoFlag).where(
                    AutoFlag.flag_type == "raid_spike",
                    AutoFlag.target_type == "item",
                    AutoFlag.target_id == item_id,
                    AutoFlag.status == "open",
                )
            )
            if existing_raid_flag is None:
                db.add(
                    AutoFlag(
                        flag_type="raid_spike",
                        target_type="item",
                        target_id=item_id,
                        user_id=user.id,
                        details=f"Detected {recent_extremes} extreme ratings (<=5.0 or >=24.5) within 15 minutes",
                    )
                )
                triggered.append("raid_spike")

    # 2. Duplicate review text (>=25 chars) from same user
    if len(text) >= 25:
        dup = db.scalar(
            select(Rating).where(
                Rating.user_id == user.id,
                Rating.id != rating.id,
                func.lower(func.trim(Rating.description)) == text.lower(),
            )
        )
        if dup is not None:
            rating.needs_review = True
            rating.flagged_reason = "duplicate_text"
            db.add(
                AutoFlag(
                    flag_type="duplicate_text",
                    target_type="rating",
                    target_id=rating.id,
                    user_id=user.id,
                    details="User posted identical review text on multiple items",
                )
            )
            triggered.append("duplicate_text")

    # 3. Links in review
    if contains_links(text):
        rating.needs_review = True
        rating.flagged_reason = rating.flagged_reason or "review_link"
        db.add(
            AutoFlag(
                flag_type="review_link",
                target_type="rating",
                target_id=rating.id,
                user_id=user.id,
                details="Review contains external URL / invite link",
            )
        )
        triggered.append("review_link")

    # 4. Soft profanity / stop-word filter
    if contains_stop_words(text):
        rating.needs_review = True
        rating.flagged_reason = rating.flagged_reason or "profanity"
        db.add(
            AutoFlag(
                flag_type="profanity",
                target_type="rating",
                target_id=rating.id,
                user_id=user.id,
                details="Soft stop-word filter flagged review for moderator check",
            )
        )
        triggered.append("profanity")

    # 5. Newcomer review check (soft flag for fast moderation)
    if text and is_newcomer(db, user) and not triggered:
        rating.needs_review = True
        rating.flagged_reason = "newcomer_review"
        db.add(
            AutoFlag(
                flag_type="newcomer_review",
                target_type="rating",
                target_id=rating.id,
                user_id=user.id,
                details="Review posted by a new account (Trust Level check)",
            )
        )
        triggered.append("newcomer_review")

    return triggered
