from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import AuthContext, get_auth_context, get_current_user
from app.models.catalog import Item, Subcategory
from app.models.rating import Favorite, Rating
from app.models.user import User
from app.schemas.auth import AuthPayload, LoginRequest, RegisterRequest, UserOut
from app.schemas.profile import ProfileOut, ProfileStats
from app.services.catalog_presenter import build_items_out, build_profile_rating_out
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
    """Return the authenticated user's profile, rating history, and favorites."""
    ratings = db.scalars(
        select(Rating)
        .where(Rating.user_id == current_user.id)
        .options(
            joinedload(Rating.user),
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item).joinedload(Item.subcategory),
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

    avg_given = (
        round(sum(float(r.result) for r in ratings) / len(ratings), 2)
        if ratings
        else 0.0
    )

    return ProfileOut(
        user=UserOut.model_validate(current_user),
        stats=ProfileStats(
            ratings_count=len(ratings),
            avg_score_given=avg_given,
            favorites_count=len(favorite_items),
        ),
        ratings=[build_profile_rating_out(r) for r in ratings],
        favorites=build_items_out(db, favorite_items, current_user),
    )
