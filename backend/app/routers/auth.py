from collections import Counter
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import AuthContext, get_auth_context, get_current_user
from app.models.catalog import Item, Subcategory
from app.models.rating import Favorite, Rating
from app.models.user import User
from app.schemas.auth import (
    AuthPayload,
    LoginRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    UserOut,
)
from app.schemas.profile import ProfileOut, ProfileStats
from app.services.catalog_presenter import build_items_out, build_profile_rating_out
from app.services.media import delete_avatar_file, save_avatar_image
from app.services.ranking import get_rank_icon
from app.services.security import (
    create_access_token,
    hash_password,
    revoke_token,
    verify_password,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@router.post("/register", response_model=AuthPayload, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthPayload:
    """Register a new user account and immediately issue a Bearer JWT."""
    existing_email = db.scalar(
        select(User).where(func.lower(User.email) == payload.email.lower())
    )
    if existing_email is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    existing_username = db.scalar(
        select(User).where(func.lower(User.username) == payload.username.lower())
    )
    if existing_username is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already taken",
        )

    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token, _, _ = create_access_token(user)
    return AuthPayload(user=UserOut.model_validate(user), token=token)


@router.post("/login", response_model=AuthPayload)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthPayload:
    """Authenticate an existing user by email and password."""
    user = db.scalar(
        select(User).where(func.lower(User.email) == payload.email.lower())
    )
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token, _, _ = create_access_token(user)
    return AuthPayload(user=UserOut.model_validate(user), token=token)


@router.post("/logout")
def logout(
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Revoke the current token and invalidate earlier tokens for this user."""
    auth.user.token_valid_after = datetime.now(timezone.utc)
    revoke_token(db, auth.jti, auth.user.id, auth.expires_at, commit=False)
    db.commit()
    return {"success": True}


@router.post("/refresh", response_model=AuthPayload)
def refresh_token(
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> AuthPayload:
    """Rotate the current Bearer JWT by revoking the old JTI and issuing a fresh one."""
    revoke_token(db, auth.jti, auth.user.id, auth.expires_at, commit=False)
    db.commit()

    token, _, _ = create_access_token(auth.user)
    return AuthPayload(user=UserOut.model_validate(auth.user), token=token)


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

        avg_attributes = {
            key: round(sum(float(getattr(r, key)) for r in ratings) / len(ratings), 2)
            for key in attr_keys
        }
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
    )


@router.patch("/profile", response_model=UserOut)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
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
        current_user.bio = payload.bio

    if "card_theme" in fields_set and payload.card_theme is not None:
        current_user.card_theme = payload.card_theme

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


@router.post("/profile/avatar", response_model=UserOut)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserOut:
    """Upload and process a square 320x320 avatar image for the authenticated user."""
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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserOut:
    """Remove the authenticated user's custom avatar."""
    old_avatar_url = current_user.avatar_url
    current_user.avatar_url = None
    db.commit()
    db.refresh(current_user)
    delete_avatar_file(old_avatar_url)
    return UserOut.model_validate(current_user)


@router.post("/change-password", response_model=AuthPayload)
def change_password(
    payload: PasswordChangeRequest,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> AuthPayload:
    """Change the authenticated user's password and issue a fresh Bearer JWT."""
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

    token, _, _ = create_access_token(auth.user)
    return AuthPayload(user=UserOut.model_validate(auth.user), token=token)
