from datetime import datetime, timezone
import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import ensure_not_frozen, get_current_user, get_optional_user
from app.models.catalog import Item, Subcategory
from app.models.moderation import RatingHistory
from app.models.rating import Rating
from app.models.social import RatingComment, RatingReaction
from app.models.user import User
from app.schemas.auth import UserBrief
from app.schemas.rating import (
    AlreadyRatedOut,
    ProfileRatingOut,
    RatingCommentCreate,
    RatingCommentOut,
    RatingCreate,
    RatingHistoryOut,
    RatingOut,
    RatingReactionOut,
    RatingReactionRequest,
    RatingUpdate,
)
from app.services.antispam import check_rating_antispam
from app.services.cache import cache_invalidate_prefix
from app.services.catalog_presenter import (
    build_profile_rating_out,
    build_rating_out,
    build_ratings_out_bulk,
)
from app.services.notifications import create_notification
from app.services.progression import (
    handle_rating_created,
    handle_rating_reaction,
    handle_rating_updated,
)
from app.services.ranking import calculate_score_breakdown

router = APIRouter(prefix="/api/v1", tags=["Ratings"])


def _scores_dict(r: Rating) -> dict[str, int | None]:
    return {
        k: (val if (val := getattr(r, k)) is not None and val > 0 else None)
        for k in (
            "idea",
            "quality",
            "emotion",
            "structure",
            "meaning",
            "re_experience",
            "impression",
        )
    }


@router.get("/items/{item_id}/ratings", response_model=list[RatingOut])
def list_item_ratings(
    item_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[RatingOut]:
    """List ratings for an item ordered newest first (hiding shadowbanned/hidden from others)."""
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    item = db.get(Item, item_id)
    if item is None or (item.is_hidden and not is_mod):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    stmt = (
        select(Rating)
        .join(User, Rating.user_id == User.id)
        .where(Rating.item_id == item_id)
        .options(joinedload(Rating.user))
        .order_by(Rating.created_at.desc())
    )
    if not is_mod:
        if current_user is not None:
            stmt = stmt.where(
                (Rating.user_id == current_user.id)
                | (Rating.is_hidden.is_(False) & User.is_shadowbanned.is_(False))
            )
        else:
            stmt = stmt.where(
                Rating.is_hidden.is_(False),
                User.is_shadowbanned.is_(False),
            )

    visible = db.scalars(stmt.offset(offset).limit(limit)).unique().all()
    return build_ratings_out_bulk(db, visible, current_user)


@router.get("/ratings/{rating_id}", response_model=ProfileRatingOut)
def get_rating_detail(
    rating_id: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ProfileRatingOut:
    """Get a single public rating with item metadata (used for share links)."""
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(
            joinedload(Rating.user),
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
        )
    )
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )

    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    is_owner = current_user is not None and rating.user_id == current_user.id
    if not is_mod and not is_owner:
        if (
            rating.is_hidden
            or (rating.user and rating.user.is_shadowbanned)
            or (rating.item and rating.item.is_hidden)
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
            )

    out = build_profile_rating_out(rating)
    enriched = build_ratings_out_bulk(db, [rating], current_user)[0]
    out.likes_count = enriched.likes_count
    out.dislikes_count = enriched.dislikes_count
    out.user_reaction = enriched.user_reaction
    out.comments_count = enriched.comments_count
    return out


@router.get("/items/{item_id}/already-rated", response_model=AlreadyRatedOut)
def check_already_rated(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AlreadyRatedOut:
    """Check whether the authenticated user has already rated the item."""
    if db.get(Item, item_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    rating = db.scalar(
        select(Rating)
        .where(Rating.user_id == current_user.id, Rating.item_id == item_id)
        .options(joinedload(Rating.user))
    )
    return AlreadyRatedOut(
        already_rated=rating is not None,
        rating=build_rating_out(rating) if rating is not None else None,
    )


@router.post(
    "/items/{item_id}/ratings",
    response_model=RatingOut,
    status_code=status.HTTP_201_CREATED,
)
def create_rating(
    item_id: str,
    payload: RatingCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> RatingOut:
    """Create a rating for an item with server-side weighted score computation and anti-spam checks."""
    item = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(joinedload(Item.subcategory))
    )
    is_mod = current_user.role in ("admin", "moderator")
    if item is None or (item.is_hidden and not is_mod):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    existing = db.scalar(
        select(Rating).where(
            Rating.user_id == current_user.id, Rating.item_id == item_id
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already rated this item",
        )

    try:
        computed_result, raw_result, penalty = calculate_score_breakdown(
            idea=payload.idea,
            quality=payload.quality,
            emotion=payload.emotion,
            structure=payload.structure,
            meaning=payload.meaning,
            re_experience=payload.re_experience,
            impression=payload.impression,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    rating = Rating(
        user_id=current_user.id,
        item_id=item_id,
        description=payload.description,
        idea=payload.idea if payload.idea is not None else 0,
        quality=payload.quality if payload.quality is not None else 0,
        emotion=payload.emotion if payload.emotion is not None else 0,
        structure=payload.structure if payload.structure is not None else 0,
        meaning=payload.meaning if payload.meaning is not None else 0,
        re_experience=(
            payload.re_experience if payload.re_experience is not None else 0
        ),
        impression=payload.impression if payload.impression is not None else 0,
        result=computed_result,
        raw_result=raw_result,
        penalty=penalty,
    )
    db.add(rating)
    try:
        db.flush()
        check_rating_antispam(db, current_user, item_id, rating)
        handle_rating_created(db, current_user, item, rating)

        # Milestone notification: item reached 10 ratings
        if item.created_by and item.created_by != current_user.id:
            total_count = (
                db.scalar(
                    select(func.count(Rating.id))
                    .join(User, Rating.user_id == User.id)
                    .where(
                        Rating.item_id == item_id,
                        Rating.is_hidden.is_(False),
                        User.is_shadowbanned.is_(False),
                    )
                )
                or 0
            )
            if total_count == 10:
                cat_id = item.subcategory.category_id if item.subcategory else ""
                create_notification(
                    db,
                    user_id=item.created_by,
                    kind="item_milestone",
                    title="Ваш объект набрал 10 оценок",
                    body=f"«{item.title}» собрал уже 10 оценок от комьюнити.",
                    link=f"/categories/{cat_id}/{item.subcategory_id}/{item.id}/rate",
                )

        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already rated this item",
        ) from exc

    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("items:popular:")

    loaded = db.scalar(
        select(Rating)
        .where(Rating.id == rating.id)
        .options(joinedload(Rating.user))
    )
    return build_rating_out(loaded)


@router.patch("/ratings/{rating_id}", response_model=RatingOut)
def update_rating(
    rating_id: str,
    payload: RatingUpdate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> RatingOut:
    """Edit own rating and record a snapshot into RatingHistory."""
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(joinedload(Rating.user), joinedload(Rating.item))
    )
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )
    if rating.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own rating",
        )

    old_scores = _scores_dict(rating)
    old_result = float(rating.result)
    old_description = rating.description

    fields_set = payload.model_fields_set
    for key in (
        "idea",
        "quality",
        "emotion",
        "structure",
        "meaning",
        "re_experience",
        "impression",
    ):
        if key in fields_set:
            val = getattr(payload, key)
            setattr(rating, key, val if val is not None else 0)

    if "description" in fields_set:
        rating.description = payload.description

    try:
        new_result, new_raw_result, new_penalty = calculate_score_breakdown(
            idea=rating.idea,
            quality=rating.quality,
            emotion=rating.emotion,
            structure=rating.structure,
            meaning=rating.meaning,
            re_experience=rating.re_experience,
            impression=rating.impression,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    new_scores = _scores_dict(rating)

    if (
        old_scores != new_scores
        or old_description != rating.description
        or abs(old_result - new_result) > 0.001
    ):
        rating.result = new_result
        rating.raw_result = new_raw_result
        rating.penalty = new_penalty
        rating.updated_at = datetime.now(timezone.utc)
        db.add(
            RatingHistory(
                rating_id=rating.id,
                user_id=current_user.id,
                item_id=rating.item_id,
                old_result=old_result,
                new_result=new_result,
                old_description=old_description,
                new_description=rating.description,
                old_scores_json=json.dumps(old_scores),
                new_scores_json=json.dumps(new_scores),
            )
        )
        check_rating_antispam(db, current_user, rating.item_id, rating)
        handle_rating_updated(db, current_user, rating.item, rating)
        db.commit()
        db.refresh(rating)
        cache_invalidate_prefix("categories:")
        cache_invalidate_prefix("items:popular:")

    return build_ratings_out_bulk(db, [rating], current_user)[0]


@router.get("/ratings/{rating_id}/history", response_model=list[RatingHistoryOut])
def get_rating_history(
    rating_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[RatingHistoryOut]:
    """Return edit history for a specific rating."""
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(joinedload(Rating.user), joinedload(Rating.item))
    )
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    is_owner = current_user is not None and rating.user_id == current_user.id
    if not is_mod and not is_owner:
        if (
            rating.is_hidden
            or (rating.user and rating.user.is_shadowbanned)
            or (rating.item and rating.item.is_hidden)
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
            )

    entries = db.scalars(
        select(RatingHistory)
        .where(RatingHistory.rating_id == rating_id)
        .order_by(RatingHistory.edited_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return [
        RatingHistoryOut(
            id=e.id,
            rating_id=e.rating_id,
            old_result=round(float(e.old_result), 2),
            new_result=round(float(e.new_result), 2),
            old_description=e.old_description,
            new_description=e.new_description,
            old_scores=json.loads(e.old_scores_json),
            new_scores=json.loads(e.new_scores_json),
            edited_at=e.edited_at,
        )
        for e in entries
    ]


@router.post("/ratings/{rating_id}/react", response_model=RatingReactionOut)
def react_to_rating(
    rating_id: str,
    payload: RatingReactionRequest,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> RatingReactionOut:
    """Like (+1), dislike (-1), or clear (0) reaction on a review."""
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(joinedload(Rating.item).joinedload(Item.subcategory))
    )
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )

    existing = db.scalar(
        select(RatingReaction).where(
            RatingReaction.rating_id == rating_id,
            RatingReaction.user_id == current_user.id,
        )
    )
    if payload.value == 0:
        if existing is not None:
            db.delete(existing)
    elif existing is None:
        db.add(
            RatingReaction(
                rating_id=rating_id,
                user_id=current_user.id,
                value=payload.value,
            )
        )
        if payload.value == 1 and rating.user_id != current_user.id:
            item_title = rating.item.title if rating.item else "объект"
            create_notification(
                db,
                user_id=rating.user_id,
                kind="review_like",
                title="Ваш отзыв отметили полезным",
                body=f"Отзыв на «{item_title}» понравился @{current_user.username}.",
                link=f"/share/rating/{rating.id}",
            )
    else:
        existing.value = payload.value

    if payload.value == 1:
        handle_rating_reaction(db, current_user.id, rating, payload.value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_row = db.scalar(
            select(RatingReaction).where(
                RatingReaction.rating_id == rating_id,
                RatingReaction.user_id == current_user.id,
            )
        )
        if payload.value == 0:
            if existing_row is not None:
                db.delete(existing_row)
                db.commit()
        elif existing_row is not None and existing_row.value != payload.value:
            existing_row.value = payload.value
            db.commit()

    likes = (
        db.scalar(
            select(func.count(RatingReaction.id)).where(
                RatingReaction.rating_id == rating_id, RatingReaction.value == 1
            )
        )
        or 0
    )
    dislikes = (
        db.scalar(
            select(func.count(RatingReaction.id)).where(
                RatingReaction.rating_id == rating_id, RatingReaction.value == -1
            )
        )
        or 0
    )
    return RatingReactionOut(
        rating_id=rating_id,
        likes_count=int(likes),
        dislikes_count=int(dislikes),
        user_reaction=payload.value,
    )


@router.get("/ratings/{rating_id}/comments", response_model=list[RatingCommentOut])
def list_rating_comments(
    rating_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[RatingCommentOut]:
    """List discussion comments under a review."""
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(joinedload(Rating.user), joinedload(Rating.item))
    )
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    is_rating_owner = current_user is not None and rating.user_id == current_user.id
    if not is_mod and not is_rating_owner:
        if (
            rating.is_hidden
            or (rating.user and rating.user.is_shadowbanned)
            or (rating.item and rating.item.is_hidden)
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
            )

    stmt = (
        select(RatingComment)
        .join(User, RatingComment.user_id == User.id)
        .where(RatingComment.rating_id == rating_id)
        .options(joinedload(RatingComment.user))
        .order_by(RatingComment.created_at.asc())
    )
    if not is_mod:
        if current_user is not None:
            stmt = stmt.where(
                (RatingComment.user_id == current_user.id)
                | (
                    RatingComment.is_hidden.is_(False)
                    & User.is_shadowbanned.is_(False)
                )
            )
        else:
            stmt = stmt.where(
                RatingComment.is_hidden.is_(False),
                User.is_shadowbanned.is_(False),
            )

    comments = db.scalars(stmt.offset(offset).limit(limit)).unique().all()

    return [
        RatingCommentOut(
            id=c.id,
            rating_id=c.rating_id,
            user_id=c.user_id,
            parent_id=c.parent_id,
            content=c.content,
            created_at=c.created_at,
            user=UserBrief(
                id=c.user.id,
                username=c.user.username,
                avatar_url=c.user.avatar_url,
                role=c.user.role,
            ),
        )
        for c in comments
    ]


@router.post(
    "/ratings/{rating_id}/comments",
    response_model=RatingCommentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_rating_comment(
    rating_id: str,
    payload: RatingCommentCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> RatingCommentOut:
    """Add a comment or reply under a review."""
    rating = db.scalar(
        select(Rating)
        .where(Rating.id == rating_id)
        .options(joinedload(Rating.item))
    )
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )

    parent_comment = None
    if payload.parent_id:
        parent_comment = db.get(RatingComment, payload.parent_id)
        if parent_comment is None or parent_comment.rating_id != rating_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent comment not found",
            )

    comment = RatingComment(
        rating_id=rating_id,
        user_id=current_user.id,
        parent_id=payload.parent_id,
        content=payload.content,
    )
    db.add(comment)
    db.flush()

    notified_users: set[str] = {current_user.id}
    item_title = rating.item.title if rating.item else "объект"
    if rating.user_id not in notified_users:
        create_notification(
            db,
            user_id=rating.user_id,
            kind="review_reply",
            title="На ваш отзыв ответили",
            body=f"Новый комментарий от @{current_user.username} к отзыву на «{item_title}».",
            link=f"/share/rating/{rating.id}",
        )
        notified_users.add(rating.user_id)

    if parent_comment and parent_comment.user_id not in notified_users:
        create_notification(
            db,
            user_id=parent_comment.user_id,
            kind="comment_reply",
            title="Ответ на ваш комментарий",
            body=f"Ответ от @{current_user.username} под отзывом на «{item_title}».",
            link=f"/share/rating/{rating.id}",
        )

    db.commit()
    db.refresh(comment)
    return RatingCommentOut(
        id=comment.id,
        rating_id=comment.rating_id,
        user_id=comment.user_id,
        parent_id=comment.parent_id,
        content=comment.content,
        created_at=comment.created_at,
        user=UserBrief(
            id=current_user.id,
            username=current_user.username,
            avatar_url=current_user.avatar_url,
            role=current_user.role,
        ),
    )


@router.delete("/comments/{comment_id}")
def delete_rating_comment(
    comment_id: str,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Delete a comment (author or moderator/admin)."""
    comment = db.get(RatingComment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found"
        )
    if comment.user_id != current_user.id and current_user.role not in (
        "admin",
        "moderator",
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this comment",
        )
    db.delete(comment)
    db.commit()
    return {"deleted": True}


@router.delete("/ratings/{rating_id}")
def delete_rating(
    rating_id: str,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Delete a rating (allowed for the rating owner, moderator, or admin)."""
    rating = db.get(Rating, rating_id)
    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Rating not found"
        )

    if rating.user_id != current_user.id and current_user.role not in (
        "admin",
        "moderator",
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this rating",
        )

    db.delete(rating)
    db.commit()
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("items:popular:")
    return {"deleted": True}
