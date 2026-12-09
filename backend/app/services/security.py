import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import RevokedToken, User

ALGORITHM = "HS256"


def ensure_utc(dt: datetime) -> datetime:
    """Ensure a datetime object is timezone-aware in UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), password_hash.encode("utf-8")
        )
    except ValueError:
        return False


def create_access_token(user: User) -> tuple[str, str, datetime]:
    """Create a signed JWT access token returning `(token, jti, expires_at)`."""
    now = datetime.now(timezone.utc)
    jti = str(uuid.uuid4())
    expires_at = now + timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    payload: dict[str, Any] = {
        "sub": user.id,
        "jti": jti,
        "role": user.role,
        "iat": now.timestamp(),
        "exp": int(expires_at.timestamp()),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    return token, jti, expires_at


def decode_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT access token."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])


def revoke_token(
    db: Session,
    jti: str,
    user_id: str,
    expires_at: datetime,
    *,
    commit: bool = True,
) -> None:
    """Persist a revoked token JTI in the revocation table."""
    existing = db.get(RevokedToken, jti)
    if existing is None:
        db.add(
            RevokedToken(
                jti=jti,
                user_id=user_id,
                expires_at=ensure_utc(expires_at),
            )
        )
        if commit:
            db.commit()
        else:
            db.flush()


def is_token_revoked(
    db: Session,
    jti: str | None,
    iat: datetime | float | int | None,
    user: User,
) -> bool:
    """Check whether a token has been revoked by JTI or user-wide invalidation."""
    if not jti:
        return True
    if db.get(RevokedToken, jti) is not None:
        return True

    if user.token_valid_after is not None:
        if iat is None:
            return True
        if isinstance(iat, (int, float)):
            iat_dt = datetime.fromtimestamp(float(iat), tz=timezone.utc)
        else:
            iat_dt = ensure_utc(iat)
        if iat_dt < ensure_utc(user.token_valid_after):
            return True

    return False
