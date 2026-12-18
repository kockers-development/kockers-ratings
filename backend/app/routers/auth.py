from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
import hashlib
from io import StringIO
import json
import os
import secrets
from typing import Any

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.database import get_db
from app.dependencies import (
    AuthContext,
    ensure_not_frozen,
    get_auth_context,
    get_current_user,
)
from app.models.catalog import Item, Subcategory
from app.models.rating import Favorite, Rating
from app.models.social import Follow
from app.models.user import PasswordResetToken, User
from app.schemas.auth import (
    AuthPayload,
    ForgotPasswordRequest,
    LoginRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserOut,
)
from app.schemas.profile import ProfileOut, ProfileStats
from app.services.achievements import (
    get_user_unlocked_rewards,
    sync_user_achievements,
)
from app.services.analytics import compute_user_recap
from app.services.catalog_presenter import build_items_out, build_profile_rating_out
from app.services.mailer import send_password_reset
from app.services.media import delete_avatar_file, save_avatar_image
from app.services.progression import (
    get_user_rank_info,
    get_user_season_stats_summary,
    get_user_trophies_list,
)
from app.services.ranking import get_rank_icon
from app.services.rate_limit import check_rate_limit_window, get_client_ip
from app.services.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    ensure_utc,
    hash_password,
    is_token_revoked,
    revoke_token,
    verify_password,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])

REFRESH_COOKIE_NAME = "kockers_refresh_token"
_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
_optional_bearer = HTTPBearer(auto_error=False)


def set_refresh_cookie(response: Response, token: str) -> None:
    """Attach the long-lived refresh JWT as an HttpOnly cookie scoped to `/api/v1/auth`."""
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=(settings.APP_ENV.lower() == "production"),
        path="/api/v1/auth",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )


def clear_refresh_cookie(response: Response) -> None:
    """Delete the refresh JWT cookie."""
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path="/api/v1/auth",
        httponly=True,
        samesite="lax",
        secure=(settings.APP_ENV.lower() == "production"),
    )


def _sanitize_csv_cell(value: Any) -> Any:
    if isinstance(value, str) and value.startswith(_CSV_FORMULA_PREFIXES):
        return f"'{value}"
    return value


def _resolve_public_base_url(request: Request) -> str:
    if settings.PUBLIC_BASE_URL and settings.PUBLIC_BASE_URL.strip():
        return settings.PUBLIC_BASE_URL.strip().rstrip("/")
    for env_key in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL"):
        raw = os.environ.get(env_key, "").strip()
        if raw:
            return raw.rstrip("/") if "://" in raw else f"https://{raw.rstrip('/')}"
    return str(request.base_url).rstrip("/")


def _issue_session_tokens(response: Response, user: User) -> AuthPayload:
    access_token, _, _ = create_access_token(user)
    refresh_token, _, _ = create_refresh_token(user)
    set_refresh_cookie(response, refresh_token)
    return AuthPayload(user=UserOut.model_validate(user), token=access_token)


@router.post("/register", response_model=None, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthPayload | JSONResponse:
    """Register a new user account, requiring moderator approval when configured."""
    check_rate_limit_window(
        f"auth:register:ip:{get_client_ip(request)}", limit=5, window_seconds=300
    )

    cleaned_reason = (payload.registration_reason or "").strip()
    if settings.REQUIRE_REGISTRATION_APPROVAL and len(cleaned_reason) < 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Укажите причину регистрации (минимум 10 символов).",
        )

    existing_user = db.scalar(
        select(User).where(
            (func.lower(User.email) == payload.email.lower())
            | (func.lower(User.username) == payload.username.lower())
        )
    )
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email or username already exists.",
        )

    approval_status = "pending" if settings.REQUIRE_REGISTRATION_APPROVAL else "approved"
    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="user",
        approval_status=approval_status,
        registration_reason=cleaned_reason or None,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email or username already exists.",
        ) from exc
    db.refresh(user)

    if settings.REQUIRE_REGISTRATION_APPROVAL:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content={
                "status": "pending_approval",
                "message": "Заявка отправлена на проверку администратору. Решение придёт на указанную почту.",
                "email": user.email,
            },
        )

    return _issue_session_tokens(response, user)


@router.post("/login", response_model=AuthPayload)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthPayload:
    """Authenticate an existing approved user by email and password."""
    client_ip = get_client_ip(request)
    check_rate_limit_window(f"auth:login:ip:{client_ip}", limit=10, window_seconds=60)
    check_rate_limit_window(
        f"auth:login:email:{payload.email.lower()}", limit=10, window_seconds=60
    )

    user = db.scalar(
        select(User).where(func.lower(User.email) == payload.email.lower())
    )
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    approval_status = getattr(user, "approval_status", "approved")
    if approval_status == "pending":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт находится на проверке у администратора. После одобрения мы пришлём письмо на почту.",
        )
    if approval_status == "rejected":
        reason = (getattr(user, "rejection_reason", None) or "").strip()
        detail = (
            f"Заявка на регистрацию отклонена. Причина: {reason}"
            if reason
            else "Заявка на регистрацию отклонена администратором."
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )
    if approval_status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт не подтверждён администратором.",
        )

    return _issue_session_tokens(response, user)


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(_optional_bearer),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Revoke provided access/refresh tokens, invalidate earlier sessions, and clear cookie."""
    now = datetime.now(timezone.utc)
    invalidated_users: set[str] = set()
    did_revoke = False

    if credentials is not None and credentials.credentials:
        try:
            payload = decode_token(credentials.credentials)
        except jwt.InvalidTokenError:
            payload = None
        if payload and payload.get("type") == "access":
            user_id = payload.get("sub")
            jti = payload.get("jti")
            iat = payload.get("iat")
            exp = payload.get("exp")
            if user_id and jti and exp is not None:
                user = db.get(User, str(user_id))
                if user is not None and not is_token_revoked(db, str(jti), iat, user):
                    user.token_valid_after = now
                    invalidated_users.add(user.id)
                    revoke_token(
                        db,
                        str(jti),
                        user.id,
                        datetime.fromtimestamp(float(exp), tz=timezone.utc),
                        commit=False,
                    )
                    did_revoke = True

    raw_refresh = request.cookies.get(REFRESH_COOKIE_NAME)
    if raw_refresh:
        try:
            r_payload = decode_token(raw_refresh)
        except jwt.InvalidTokenError:
            r_payload = None
        if r_payload and r_payload.get("type") == "refresh":
            user_id = r_payload.get("sub")
            jti = r_payload.get("jti")
            iat = r_payload.get("iat")
            exp = r_payload.get("exp")
            if user_id and jti and exp is not None:
                user = db.get(User, str(user_id))
                if user is not None and not is_token_revoked(db, str(jti), iat, user):
                    if user.id not in invalidated_users:
                        user.token_valid_after = now
                        invalidated_users.add(user.id)
                    revoke_token(
                        db,
                        str(jti),
                        user.id,
                        datetime.fromtimestamp(float(exp), tz=timezone.utc),
                        commit=False,
                    )
                    did_revoke = True

    if did_revoke:
        db.commit()
    clear_refresh_cookie(response)
    return {"success": True}


@router.post("/refresh", response_model=AuthPayload)
def refresh_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthPayload:
    """Rotate refresh cookie JWT by revoking old refresh JTI and issuing new access + refresh tokens."""
    check_rate_limit_window(
        f"auth:refresh:ip:{get_client_ip(request)}", limit=30, window_seconds=60
    )
    raw_refresh = request.cookies.get(REFRESH_COOKIE_NAME)
    if not raw_refresh:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_token(raw_refresh)
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token type",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    jti = payload.get("jti")
    iat = payload.get("iat")
    exp = payload.get("exp")
    if not user_id or not jti or exp is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.get(User, str(user_id))
    if user is None or is_token_revoked(db, str(jti), iat, user):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked or user not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if getattr(user, "approval_status", "approved") != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт не подтверждён администратором",
        )

    expires_at = datetime.fromtimestamp(float(exp), tz=timezone.utc)
    revoke_token(db, str(jti), user.id, expires_at, commit=False)
    db.commit()

    return _issue_session_tokens(response, user)


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    """Return the authenticated user's profile info."""
    return UserOut.model_validate(current_user)


@router.get("/profile", response_model=ProfileOut)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileOut:
    """Return the authenticated user's profile, extended stats, ratings, favorites, and created items."""
    ratings = db.scalars(
        select(Rating)
        .where(Rating.user_id == current_user.id)
        .options(
            joinedload(Rating.user),
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
        )
        .order_by(Rating.created_at.desc())
    ).unique().all()

    favorite_items = db.scalars(
        select(Item)
        .join(Favorite, Favorite.item_id == Item.id)
        .where(Favorite.user_id == current_user.id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Favorite.created_at.desc())
    ).unique().all()

    created_items = db.scalars(
        select(Item)
        .where(Item.created_by == current_user.id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(Item.created_at.desc())
    ).unique().all()

    tier_distribution = {
        "diamond": 0,
        "platinum": 0,
        "gold": 0,
        "silver": 0,
        "bronze": 0,
        "dirt": 0,
    }
    attr_keys = (
        "idea",
        "quality",
        "emotion",
        "structure",
        "meaning",
        "re_experience",
        "impression",
    )

    if ratings:
        scores = [float(r.result) for r in ratings]
        avg_given = round(sum(scores) / len(scores), 2)
        highest_score = round(max(scores), 2)
        lowest_score = round(min(scores), 2)
        reviews_written_count = sum(
            1 for r in ratings if r.description and r.description.strip()
        )
        category_counts: Counter[str] = Counter()
        for r in ratings:
            tier = getattr(r, "icon", None)
            if tier not in tier_distribution:
                tier = get_rank_icon(float(r.result))
            tier_distribution[tier] += 1
            if r.item and r.item.subcategory and r.item.subcategory.category:
                category_counts[r.item.subcategory.category.name] += 1

        avg_attributes = {}
        for key in attr_keys:
            vals = [float(getattr(r, key)) for r in ratings if (getattr(r, key) or 0) > 0]
            avg_attributes[key] = round(sum(vals) / len(vals), 2) if vals else 0.0
        top_category = (
            category_counts.most_common(1)[0][0] if category_counts else None
        )
    else:
        avg_given = 0.0
        highest_score = None
        lowest_score = None
        reviews_written_count = 0
        avg_attributes = {key: 0.0 for key in attr_keys}
        top_category = None

    followers_count = (
        db.scalar(
            select(func.count(Follow.id)).where(Follow.following_id == current_user.id)
        )
        or 0
    )
    following_count = (
        db.scalar(
            select(func.count(Follow.id)).where(Follow.follower_id == current_user.id)
        )
        or 0
    )

    achievements = sync_user_achievements(db, current_user)
    if db.new or db.dirty:
        db.commit()
        db.refresh(current_user)

    return ProfileOut(
        user=UserOut.model_validate(current_user),
        stats=ProfileStats(
            ratings_count=len(ratings),
            avg_score_given=avg_given,
            favorites_count=len(favorite_items),
            created_items_count=len(created_items),
            reviews_written_count=reviews_written_count,
            highest_score=highest_score,
            lowest_score=lowest_score,
            tier_distribution=tier_distribution,
            avg_attributes=avg_attributes,
            top_category=top_category,
        ),
        ratings=[build_profile_rating_out(r) for r in ratings],
        favorites=build_items_out(db, favorite_items, current_user),
        created_items=build_items_out(db, created_items, current_user),
        user_rank=get_user_rank_info(int(current_user.total_kxp or 0)),
        season_stats=get_user_season_stats_summary(db, current_user.id),
        trophies=get_user_trophies_list(db, current_user.id),
        achievements=achievements,
        unlocked_rewards=get_user_unlocked_rewards(db, current_user),
        recap=compute_user_recap(db, current_user.id, "month"),
        followers_count=int(followers_count),
        following_count=int(following_count),
    )


@router.get("/profile/recap")
def get_profile_recap(
    period: str = Query(default="month", pattern="^(month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return personal rating recap for the last month or year."""
    return compute_user_recap(db, current_user.id, period)


@router.get("/profile/export")
def export_profile_ratings(
    format: str = Query(default="json", pattern="^(json|csv)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Export all ratings and reviews of the authenticated user as JSON or CSV."""
    ratings = db.scalars(
        select(Rating)
        .where(Rating.user_id == current_user.id)
        .options(
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category)
        )
        .order_by(Rating.created_at.desc())
    ).unique().all()

    rows = []
    for r in ratings:
        item = r.item
        subcat = item.subcategory if item else None
        cat = subcat.category if subcat else None
        rows.append(
            {
                "rating_id": r.id,
                "item_id": r.item_id,
                "item_title": item.title if item else "",
                "category": cat.name if cat else "",
                "subcategory": subcat.name if subcat else "",
                "result": round(float(r.result), 2),
                "rank": get_rank_icon(float(r.result)),
                "idea": r.idea if r.idea and r.idea > 0 else None,
                "quality": r.quality if r.quality and r.quality > 0 else None,
                "emotion": r.emotion if r.emotion and r.emotion > 0 else None,
                "structure": r.structure if r.structure and r.structure > 0 else None,
                "meaning": r.meaning if r.meaning and r.meaning > 0 else None,
                "re_experience": (
                    r.re_experience if r.re_experience and r.re_experience > 0 else None
                ),
                "impression": (
                    r.impression if r.impression and r.impression > 0 else None
                ),
                "review": r.description or "",
                "created_at": ensure_utc(r.created_at).isoformat() if r.created_at else "",
            }
        )

    if format == "csv":
        buf = StringIO()
        fieldnames = [
            "rating_id",
            "item_id",
            "item_title",
            "category",
            "subcategory",
            "result",
            "rank",
            "idea",
            "quality",
            "emotion",
            "structure",
            "meaning",
            "re_experience",
            "impression",
            "review",
            "created_at",
        ]
        writer = csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        csv_rows = [
            {k: _sanitize_csv_cell(v) for k, v in row.items()}
            for row in rows
        ]
        writer.writerows(csv_rows)
        return Response(
            content="\ufeff" + buf.getvalue(),
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": 'attachment; filename="kockers-ratings-export.csv"'
            },
        )

    payload = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "username": current_user.username,
        "count": len(rows),
        "ratings": rows,
    }
    return Response(
        content=json.dumps(payload, ensure_ascii=False, indent=2),
        media_type="application/json; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="kockers-ratings-export.json"'
        },
    )


@router.patch("/profile", response_model=UserOut)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> UserOut:
    """Update the authenticated user's profile fields (username, bio, card_theme)."""
    fields_set = payload.model_fields_set

    if "username" in fields_set and payload.username is not None:
        existing_username = db.scalar(
            select(User).where(
                func.lower(User.username) == payload.username.lower(),
                User.id != current_user.id,
            )
        )
        if existing_username is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username is already taken",
            )
        current_user.username = payload.username

    if "bio" in fields_set:
        if current_user.bio_locked:
            if (payload.bio or None) != (current_user.bio or None):
                detail = (
                    f"Profile bio editing is locked: {current_user.bio_lock_reason}"
                    if current_user.bio_lock_reason
                    else "Profile bio editing is locked"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=detail,
                )
        else:
            current_user.bio = payload.bio

    if "card_theme" in fields_set and payload.card_theme is not None:
        current_user.card_theme = payload.card_theme

    if "low_fx_mode" in fields_set and payload.low_fx_mode is not None:
        current_user.low_fx_mode = bool(payload.low_fx_mode)

    needs_reward_check = any(
        f in fields_set
        for f in (
            "profile_banner_theme",
            "avatar_frame",
            "equipped_title",
            "pinned_trophies",
            "pinned_badges",
        )
    )
    if needs_reward_check:
        sync_user_achievements(db, current_user)
        unlocked = get_user_unlocked_rewards(db, current_user)

        if "profile_banner_theme" in fields_set and payload.profile_banner_theme is not None:
            allowed_banners = {"default"} | {
                b["id"] for b in unlocked["banner_themes"] if b["id"] is not None
            }
            if payload.profile_banner_theme not in allowed_banners:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected profile_banner_theme is not unlocked",
                )
            current_user.profile_banner_theme = payload.profile_banner_theme

        if "avatar_frame" in fields_set and payload.avatar_frame is not None:
            allowed_frames = {"none"} | {
                f["id"] for f in unlocked["avatar_frames"] if f["id"] is not None
            }
            if payload.avatar_frame not in allowed_frames:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected avatar_frame is not unlocked",
                )
            current_user.avatar_frame = payload.avatar_frame

        if "equipped_title" in fields_set:
            if payload.equipped_title is None:
                current_user.equipped_title = None
            else:
                allowed_titles = {
                    t["id"] for t in unlocked["titles"] if t["id"] is not None
                }
                if payload.equipped_title not in allowed_titles:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Selected equipped_title is not unlocked",
                    )
                current_user.equipped_title = payload.equipped_title

        if "pinned_trophies" in fields_set and payload.pinned_trophies is not None:
            trophies = get_user_trophies_list(db, current_user.id)
            allowed_trophies = {t["id"] for t in trophies} | {
                f"{t['season_code']}:{t['tier']}" for t in trophies
            }
            for trophy_ref in payload.pinned_trophies:
                if trophy_ref not in allowed_trophies:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Selected trophy is not unlocked",
                    )
            current_user.pinned_trophies_json = json.dumps(
                payload.pinned_trophies, ensure_ascii=False
            )

        if "pinned_badges" in fields_set and payload.pinned_badges is not None:
            allowed_badges = {
                b["id"] for b in unlocked["badge_stickers"] if b["id"] is not None
            }
            for badge_ref in payload.pinned_badges:
                if badge_ref not in allowed_badges:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Selected badge sticker is not unlocked",
                    )
            current_user.pinned_badges_json = json.dumps(
                payload.pinned_badges, ensure_ascii=False
            )

    if "profile_accent" in fields_set and payload.profile_accent is not None:
        current_user.profile_accent = payload.profile_accent

    if "profile_layout" in fields_set and payload.profile_layout is not None:
        current_user.profile_layout_json = json.dumps(
            payload.profile_layout, ensure_ascii=False
        )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already taken",
        ) from exc

    db.refresh(current_user)
    return UserOut.model_validate(current_user)


def _assert_avatar_not_locked(user: User) -> None:
    if user.avatar_locked:
        detail = (
            f"Avatar editing is locked: {user.avatar_lock_reason}"
            if user.avatar_lock_reason
            else "Avatar editing is locked"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


@router.post("/profile/avatar", response_model=UserOut)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> UserOut:
    """Upload and process a square 320x320 avatar image for the authenticated user."""
    _assert_avatar_not_locked(current_user)
    check_rate_limit_window(
        f"auth:avatar:user:{current_user.id}", limit=10, window_seconds=300
    )
    new_avatar_url = await save_avatar_image(file)
    old_avatar_url = current_user.avatar_url
    current_user.avatar_url = new_avatar_url
    try:
        db.commit()
    except Exception:
        db.rollback()
        delete_avatar_file(new_avatar_url)
        raise

    db.refresh(current_user)
    if old_avatar_url and old_avatar_url != new_avatar_url:
        delete_avatar_file(old_avatar_url)
    return UserOut.model_validate(current_user)


@router.delete("/profile/avatar", response_model=UserOut)
def delete_avatar(
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> UserOut:
    """Remove the authenticated user's custom avatar."""
    _assert_avatar_not_locked(current_user)
    old_avatar_url = current_user.avatar_url
    current_user.avatar_url = None
    db.commit()
    db.refresh(current_user)
    delete_avatar_file(old_avatar_url)
    return UserOut.model_validate(current_user)


@router.post("/change-password", response_model=AuthPayload)
def change_password(
    payload: PasswordChangeRequest,
    response: Response,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> AuthPayload:
    """Change the authenticated user's password and issue fresh access + refresh tokens."""
    if getattr(auth.user, "approval_status", "approved") != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт не подтверждён администратором",
        )
    check_rate_limit_window(
        f"auth:change_password:user:{auth.user.id}", limit=5, window_seconds=300
    )
    if not verify_password(payload.current_password, auth.user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    if verify_password(payload.new_password, auth.user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password",
        )

    auth.user.token_valid_after = datetime.now(timezone.utc)
    revoke_token(db, auth.jti, auth.user.id, auth.expires_at, commit=False)
    auth.user.password_hash = hash_password(payload.new_password)
    db.commit()
    db.refresh(auth.user)

    return _issue_session_tokens(response, auth.user)


def _create_password_reset_token(db: Session, user: User) -> str:
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
    )
    db.commit()
    return raw_token


@router.post("/forgot-password")
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Request a password reset email (always returns generic 200 without leaking account existence)."""
    client_ip = get_client_ip(request)
    check_rate_limit_window(f"auth:forgot:ip:{client_ip}", limit=5, window_seconds=300)
    check_rate_limit_window(
        f"auth:forgot:email:{payload.email.lower()}", limit=3, window_seconds=300
    )

    user = db.scalar(
        select(User).where(func.lower(User.email) == payload.email.lower())
    )
    if user is not None and getattr(user, "approval_status", "approved") != "rejected":
        raw_token = _create_password_reset_token(db, user)
        reset_url = f"{_resolve_public_base_url(request)}/reset-password?token={raw_token}"
        send_password_reset(user.email, user.username, reset_url)

    return {
        "message": "Если аккаунт с такой почтой существует, мы отправили письмо со ссылкой для смены пароля."
    }


@router.post("/reset-password")
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Validate one-time password reset token and update password."""
    check_rate_limit_window(
        f"auth:reset:ip:{get_client_ip(request)}", limit=10, window_seconds=300
    )
    token_hash = hashlib.sha256(payload.token.encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc)

    reset_token = db.scalar(
        select(PasswordResetToken)
        .where(PasswordResetToken.token_hash == token_hash)
        .options(joinedload(PasswordResetToken.user))
    )
    if (
        reset_token is None
        or reset_token.used_at is not None
        or ensure_utc(reset_token.expires_at) <= now
        or reset_token.user is None
        or getattr(reset_token.user, "approval_status", "approved") == "rejected"
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ссылка для сброса пароля недействительна или устарела.",
        )

    user = reset_token.user
    user.password_hash = hash_password(payload.new_password)
    user.token_valid_after = now
    reset_token.used_at = now
    db.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.id != reset_token.id,
        )
        .values(used_at=now)
    )
    db.commit()

    return {"message": "Пароль обновлён. Теперь можно войти с новым паролем."}


@router.post("/request-password-reset")
def request_password_reset_authenticated(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Send a password reset link to the authenticated user's own email."""
    check_rate_limit_window(
        f"auth:request_reset:user:{current_user.id}", limit=3, window_seconds=300
    )
    raw_token = _create_password_reset_token(db, current_user)
    reset_url = f"{_resolve_public_base_url(request)}/reset-password?token={raw_token}"
    sent = send_password_reset(current_user.email, current_user.username, reset_url)
    return {
        "message": "Письмо со ссылкой для смены пароля отправлено на вашу почту.",
        "email_sent": sent,
    }
