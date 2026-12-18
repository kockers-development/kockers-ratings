from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models.catalog import Item, ItemSubgenre, Photo
from app.models.moderation import RatingHistory
from app.models.progression import SeasonPick
from app.models.rating import Favorite, Rating
from app.models.social import CollectionItem, RatingComment, RatingReaction


def delete_item_cascade(
    db: Session,
    item_id: str,
    *,
    delete_children: bool = True,
) -> tuple[str | None, str, int, int, list[tuple[str, str]]] | None:
    """Delete an item and all dependent ratings, reactions, comments, history, favorites, collections, children, and orphan photos.

    Returns `(created_by, title, deleted_ratings_count, deleted_children_count, orphan_photo_files)`
    or `None` if the item does not exist. Caller commits and deletes `orphan_photo_files` after commit.
    """
    row = db.execute(
        select(Item.id, Item.title, Item.created_by).where(Item.id == item_id)
    ).first()
    if row is None:
        return None

    _, item_title, item_created_by = row
    child_ids = list(
        db.scalars(select(Item.id).where(Item.parent_id == item_id)).all()
    )

    if delete_children:
        deleted_children_count = len(child_ids)
        target_item_ids = [item_id, *child_ids]
    else:
        deleted_children_count = 0
        target_item_ids = [item_id]

    candidate_photo_ids = set(
        db.scalars(
            select(Item.photo_id).where(
                Item.id.in_(target_item_ids),
                Item.photo_id.is_not(None),
            )
        ).all()
    )

    rating_ids = list(
        db.scalars(
            select(Rating.id).where(Rating.item_id.in_(target_item_ids))
        ).all()
    )
    deleted_ratings_count = len(rating_ids)

    if rating_ids:
        db.execute(
            delete(RatingReaction)
            .where(RatingReaction.rating_id.in_(rating_ids))
            .execution_options(synchronize_session=False)
        )
        db.execute(
            update(RatingComment)
            .where(
                RatingComment.rating_id.in_(rating_ids),
                RatingComment.parent_id.is_not(None),
            )
            .values(parent_id=None)
            .execution_options(synchronize_session=False)
        )
        db.execute(
            delete(RatingComment)
            .where(RatingComment.rating_id.in_(rating_ids))
            .execution_options(synchronize_session=False)
        )
        db.execute(
            delete(RatingHistory)
            .where(RatingHistory.rating_id.in_(rating_ids))
            .execution_options(synchronize_session=False)
        )
        db.execute(
            delete(Rating)
            .where(Rating.id.in_(rating_ids))
            .execution_options(synchronize_session=False)
        )

    db.execute(
        delete(Favorite)
        .where(Favorite.item_id.in_(target_item_ids))
        .execution_options(synchronize_session=False)
    )
    db.execute(
        delete(CollectionItem)
        .where(CollectionItem.item_id.in_(target_item_ids))
        .execution_options(synchronize_session=False)
    )
    db.execute(
        delete(SeasonPick)
        .where(SeasonPick.item_id.in_(target_item_ids))
        .execution_options(synchronize_session=False)
    )
    db.execute(
        delete(ItemSubgenre)
        .where(ItemSubgenre.item_id.in_(target_item_ids))
        .execution_options(synchronize_session=False)
    )

    if delete_children and child_ids:
        db.execute(
            delete(Item)
            .where(Item.id.in_(child_ids))
            .execution_options(synchronize_session=False)
        )
    elif child_ids:
        db.execute(
            update(Item)
            .where(Item.parent_id == item_id)
            .values(parent_id=None)
            .execution_options(synchronize_session=False)
        )

    db.execute(
        delete(Item)
        .where(Item.id == item_id)
        .execution_options(synchronize_session=False)
    )
    db.flush()

    orphan_photo_files: list[tuple[str, str]] = []
    if candidate_photo_ids:
        still_used_photo_ids = set(
            db.scalars(
                select(Item.photo_id).where(Item.photo_id.in_(candidate_photo_ids))
            ).all()
        )
        orphan_photo_ids = candidate_photo_ids - still_used_photo_ids
        if orphan_photo_ids:
            orphan_photos = db.scalars(
                select(Photo).where(Photo.id.in_(orphan_photo_ids))
            ).all()
            orphan_photo_files = [
                (p.path, p.thumbnail_path) for p in orphan_photos
            ]
            db.execute(
                delete(Photo)
                .where(Photo.id.in_(orphan_photo_ids))
                .execution_options(synchronize_session=False)
            )
            db.flush()

    return (
        item_created_by,
        item_title,
        deleted_ratings_count,
        deleted_children_count,
        orphan_photo_files,
    )
