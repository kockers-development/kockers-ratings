from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Category, Item, Subcategory
from app.models.moderation import EditRequest
from app.models.user import User
from app.schemas.moderation import EditRequestOut
from app.services.media import resolve_media_url

VALID_EDIT_ENTITY_TYPES = {"item", "category", "subcategory"}


def get_edit_target_entity(
    db: Session, entity_type: str, entity_id: str
) -> Item | Category | Subcategory | None:
    """Fetch the target catalog entity for an edit request."""
    if entity_type == "item":
        return db.scalar(
            select(Item)
            .where(Item.id == entity_id)
            .options(
                joinedload(Item.photo),
                joinedload(Item.subcategory).joinedload(Subcategory.category),
            )
        )
    if entity_type == "category":
        return db.get(Category, entity_id)
    if entity_type == "subcategory":
        return db.scalar(
            select(Subcategory)
            .where(Subcategory.id == entity_id)
            .options(joinedload(Subcategory.category))
        )
    return None


def get_entity_label(
    entity_type: str, entity: Item | Category | Subcategory | None
) -> str:
    """Return a human-readable title/name for a catalog entity."""
    if entity is None:
        return "запись"
    if entity_type == "item":
        return entity.title
    return entity.name


def get_entity_link(
    entity_type: str, entity: Item | Category | Subcategory | None
) -> str:
    """Return the frontend route for a catalog entity, falling back to /profile."""
    if entity is None:
        return "/profile"
    if entity_type == "category":
        return f"/categories/{entity.id}"
    if entity_type == "subcategory":
        return f"/categories/{entity.category_id}/{entity.id}"
    if entity_type == "item" and entity.subcategory is not None:
        return f"/categories/{entity.subcategory.category_id}/{entity.subcategory_id}/{entity.id}/rate"
    return "/profile"


def build_edit_requests_out(
    db: Session, requests: Sequence[EditRequest]
) -> list[EditRequestOut]:
    """Serialize EditRequest rows in bulk with current entity snapshots and requester usernames."""
    if not requests:
        return []

    item_ids = {r.entity_id for r in requests if r.entity_type == "item"}
    category_ids = {r.entity_id for r in requests if r.entity_type == "category"}
    subcategory_ids = {r.entity_id for r in requests if r.entity_type == "subcategory"}

    items_map: dict[str, Item] = {}
    if item_ids:
        items = (
            db.scalars(
                select(Item)
                .where(Item.id.in_(item_ids))
                .options(joinedload(Item.photo))
            )
            .unique()
            .all()
        )
        items_map = {item.id: item for item in items}

    categories_map: dict[str, Category] = {}
    if category_ids:
        cats = db.scalars(
            select(Category).where(Category.id.in_(category_ids))
        ).all()
        categories_map = {cat.id: cat for cat in cats}

    subcategories_map: dict[str, Subcategory] = {}
    if subcategory_ids:
        subs = db.scalars(
            select(Subcategory).where(Subcategory.id.in_(subcategory_ids))
        ).all()
        subcategories_map = {sub.id: sub for sub in subs}

    missing_user_ids = {
        r.requester_id for r in requests if r.requester is None
    }
    users_map: dict[str, User] = {}
    if missing_user_ids:
        users = db.scalars(
            select(User).where(User.id.in_(missing_user_ids))
        ).all()
        users_map = {u.id: u for u in users}

    result: list[EditRequestOut] = []
    for req in requests:
        current_name: str | None = None
        current_description: str | None = None
        current_thumbnail_url: str | None = None

        if req.entity_type == "item":
            item = items_map.get(req.entity_id)
            if item is not None:
                current_name = item.title
                current_description = item.description
                if item.photo is not None:
                    current_thumbnail_url = resolve_media_url(
                        item.photo.thumbnail_path
                    )
        elif req.entity_type == "category":
            cat = categories_map.get(req.entity_id)
            if cat is not None:
                current_name = cat.name
        elif req.entity_type == "subcategory":
            sub = subcategories_map.get(req.entity_id)
            if sub is not None:
                current_name = sub.name

        requester = req.requester or users_map.get(req.requester_id)
        result.append(
            EditRequestOut(
                id=req.id,
                entity_type=req.entity_type,
                entity_id=req.entity_id,
                requester_id=req.requester_id,
                requester_username=requester.username if requester else None,
                status=req.status,
                proposed_name=req.proposed_name,
                proposed_description=req.proposed_description,
                proposed_photo_url=resolve_media_url(req.proposed_photo_path),
                proposed_thumbnail_url=resolve_media_url(
                    req.proposed_thumbnail_path
                ),
                current_name=current_name,
                current_description=current_description,
                current_thumbnail_url=current_thumbnail_url,
                reason=req.reason,
                reviewer_id=req.reviewer_id,
                review_comment=req.review_comment,
                created_at=req.created_at,
                reviewed_at=req.reviewed_at,
            )
        )
    return result
