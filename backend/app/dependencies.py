from dataclasses import dataclass
from datetime import datetime, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.security import decode_token, ensure_utc, is_token_revoked

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(slots=True)
class AuthContext:
    user: User
    jti: str
    expires_at: datetime


def _resolve_auth_context(token: str, db: Session) -> AuthContext:
    try:
        payload = decode_token(token)
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token type",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    jti = payload.get("jti")
    iat = payload.get("iat")
    exp = payload.get("exp")

    if not user_id or not jti or exp is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.get(User, str(user_id))
    if user is None or is_token_revoked(db, str(jti), iat, user):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has been revoked or user not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    expires_at = datetime.fromtimestamp(float(exp), tz=timezone.utc)
    return AuthContext(user=user, jti=str(jti), expires_at=expires_at)


def get_auth_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthContext:
    """Require a valid, non-revoked Bearer JWT and return user + token metadata."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _resolve_auth_context(credentials.credentials, db)


def get_current_user(
    auth: AuthContext = Depends(get_auth_context),
) -> User:
    """Return the authenticated approved User or raise HTTP 401/403."""
    if getattr(auth.user, "approval_status", "approved") != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт не подтверждён администратором",
        )
    return auth.user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    """Return the authenticated approved User if a valid Bearer token is provided, else None."""
    if credentials is None or not credentials.credentials:
        return None
    try:
        user = _resolve_auth_context(credentials.credentials, db).user
        if getattr(user, "approval_status", "approved") != "approved":
            return None
        return user
    except HTTPException:
        return None


def require_moderator(
    current_user: User = Depends(get_current_user),
) -> User:
    """Require admin or moderator role, otherwise raise HTTP 403."""
    if current_user.role not in ("admin", "moderator"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Moderator or admin privileges required",
        )
    return current_user


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """Require admin role, otherwise raise HTTP 403."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user


def ensure_not_frozen(
    current_user: User = Depends(get_current_user),
) -> User:
    """Block write actions for users in temporary read-only freeze."""
    if current_user.frozen_until is not None:
        frozen_until = ensure_utc(current_user.frozen_until)
        now = datetime.now(timezone.utc)
        if frozen_until > now:
            reason_part = (
                f" ({current_user.freeze_reason})"
                if current_user.freeze_reason
                else ""
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Account is in read-only mode until "
                    f"{frozen_until.strftime('%Y-%m-%d %H:%M UTC')}{reason_part}"
                ),
            )
    return current_user
