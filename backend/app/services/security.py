from datetime import datetime, timedelta, timezone
import threading
from typing import Any
import uuid

import bcrypt
import jwt
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import RevokedToken, User

ALGORITHM = "HS256"
MAX_BCRYPT_PASSWORD_BYTES = 72
_PURGE_INTERVAL = 25
_revoke_lock = threading.Lock()
_revoke_calls = 0


def ensure_utc(dt: datetime) -> datetime:
    """Ensure a datetime object is timezone-aware in UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt after validating the 72-byte limit."""
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > MAX_BCRYPT_PASSWORD_BYTES:
        raise ValueError("Password must not exceed 72 bytes")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        plain_bytes = plain_password.encode("utf-8")
        if len(plain_bytes) > MAX_BCRYPT_PASSWORD_BYTES:
            return False
        return bcrypt.checkpw(plain_bytes, password_hash.encode("utf-8"))
    except ValueError:
        return False


def create_access_token(user: User) -> tuple[str, str, datetime]:
    """Create a short-lived signed JWT access token returning `(token, jti, expires_at)`."""
    now = datetime.now(timezone.utc)
    jti = str(uuid.uuid4())
    expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload: dict[str, Any] = {
        "sub": user.id,
        "jti": jti,
        "role": user.role,
        "type": "access",
        "iat": now.timestamp(),
        "exp": int(expires_at.timestamp()),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    return token, jti, expires_at


def create_refresh_token(user: User) -> tuple[str, str, datetime]:
    """Create a long-lived signed JWT refresh token returning `(token, jti, expires_at)`."""
    now = datetime.now(timezone.utc)
    jti = str(uuid.uuid4())
    expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload: dict[str, Any] = {
        "sub": user.id,
        "jti": jti,
        "role": user.role,
        "type": "refresh",
        "iat": now.timestamp(),
        "exp": int(expires_at.timestamp()),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    return token, jti, expires_at


def decode_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT access or refresh token."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])


def purge_expired_revoked_tokens(db: Session, *, commit: bool = True) -> int:
    """Delete expired rows from `revoked_tokens` and return deleted row count."""
    now = datetime.now(timezone.utc)
    result = db.execute(delete(RevokedToken).where(RevokedToken.expires_at < now))
    if commit:
        db.commit()
    else:
        db.flush()
    return int(result.rowcount or 0)


def revoke_token(
    db: Session,
    jti: str,
    user_id: str,
    expires_at: datetime,
    *,
    commit: bool = True,
) -> None:
    """Persist a revoked token JTI in the revocation table and periodically purge expired rows."""
    global _revoke_calls
    should_purge = False
    with _revoke_lock:
        _revoke_calls += 1
        if _revoke_calls >= _PURGE_INTERVAL:
            _revoke_calls = 0
            should_purge = True

    if should_purge:
        purge_expired_revoked_tokens(db, commit=False)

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
