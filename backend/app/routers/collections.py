from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database import get_db
from app.dependencies import (
    ensure_not_frozen,
    get_current_user,
    get_optional_user,
)
from app.models.catalog import Item, Subcategory
from app.models.social import Collection, CollectionItem
from app.models.user import User
from app.schemas.auth import UserBrief
from app.schemas.social import (
    CollectionCreate,
    CollectionDetailOut,
    CollectionEntryAdd,
    CollectionEntryOut,
    CollectionEntryUpdate,
    CollectionSummaryOut,
    CollectionUpdate,
)
from app.services.catalog_presenter import build_items_out
from app.services.media import resolve_media_url

router = APIRouter(prefix="/api/v1/collections", tags=["Collections"])


def _summary(
    c: Collection, *, include_hidden: bool = False
) -> CollectionSummaryOut:
    visible_entries = [
        entry
        for entry in sorted(c.entries, key=lambda e: e.position)
        if entry.item is not None and (include_hidden or not entry.item.is_hidden)
    ]
    covers: list[str] = []
    for entry in visible_entries:
        if entry.item and entry.item.photo and len(covers) < 4:
            thumb_url = resolve_media_url(entry.item.photo.thumbnail_path)
            if thumb_url:
                covers.append(thumb_url)
    return CollectionSummaryOut(
        id=c.id,
        user_id=c.user_id,
        title=c.title,
        description=c.description,
        is_public=c.is_public,
        kind=c.kind,
        items_count=len(visible_entries),
        cover_urls=covers,
        created_at=c.created_at,
        updated_at=c.updated_at,
        user=UserBrief(
            id=c.user.id,
            username=c.user.username,
            avatar_url=c.user.avatar_url,
            role=c.user.role,
        ),
    )


def _detail(
    db: Session, c: Collection, current_user: User | None
) -> CollectionDetailOut:
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    sorted_entries = sorted(c.entries, key=lambda e: (e.position, e.created_at))
    visible_entries = [
        e
        for e in sorted_entries
        if e.item is not None and (is_mod or not e.item.is_hidden)
    ]
    items = [e.item for e in visible_entries if e.item is not None]
    items_out = build_items_out(db, items, current_user)
    items_map = {it.id: it for it in items_out}

    entries_out = [
        CollectionEntryOut(
            id=e.id,
            item_id=e.item_id,
            position=e.position,
            tier_label=e.tier_label,
            note=e.note,
            created_at=e.created_at,
            item=items_map[e.item_id],
        )
        for e in visible_entries
        if e.item_id in items_map
    ]
    base = _summary(c, include_hidden=is_mod)
    return CollectionDetailOut(**base.model_dump(), entries=entries_out)


@router.get("", response_model=list[CollectionSummaryOut])
def list_collections(
    mine: bool = Query(default=False),
    username: str | None = Query(default=None),
    limit: int = Query(default=40, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[CollectionSummaryOut]:
    """List public collections, or authenticated user's own collections when `mine=true`."""
    stmt = (
        select(Collection)
        .options(
            joinedload(Collection.user),
            selectinload(Collection.entries)
            .joinedload(CollectionItem.item)
            .joinedload(Item.photo),
        )
        .order_by(Collection.updated_at.desc())
    )

    if mine:
        if current_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
            )
        stmt = stmt.where(Collection.user_id == current_user.id)
    elif username:
        target = db.scalar(
            select(User).where(func.lower(User.username) == username.strip().lower())
        )
        if target is None:
            return []
        stmt = stmt.where(Collection.user_id == target.id)
        if current_user is None or current_user.id != target.id:
            stmt = stmt.where(Collection.is_public.is_(True))
    else:
        stmt = stmt.where(Collection.is_public.is_(True))

    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    cols = db.scalars(stmt.offset(offset).limit(limit)).all()
    return [_summary(c, include_hidden=is_mod) for c in cols]


@router.post("", response_model=CollectionDetailOut, status_code=status.HTTP_201_CREATED)
def create_collection(
    payload: CollectionCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> CollectionDetailOut:
    col = Collection(
        user_id=current_user.id,
        title=payload.title,
        description=payload.description.strip() if payload.description else None,
        is_public=payload.is_public,
        kind=payload.kind,
    )
    db.add(col)
    db.commit()
    loaded = db.scalar(
        select(Collection)
        .where(Collection.id == col.id)
        .options(joinedload(Collection.user), joinedload(Collection.entries))
    )
    return _detail(db, loaded, current_user)


@router.get("/{collection_id}", response_model=CollectionDetailOut)
def get_collection(
    collection_id: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CollectionDetailOut:
    col = db.scalar(
        select(Collection)
        .where(Collection.id == collection_id)
        .options(
            joinedload(Collection.user),
            joinedload(Collection.entries)
            .joinedload(CollectionItem.item)
            .joinedload(Item.photo),
            joinedload(Collection.entries)
            .joinedload(CollectionItem.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
        )
    )
    if col is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found"
        )
    is_owner = current_user is not None and col.user_id == current_user.id
    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    if not col.is_public and not is_owner and not is_mod:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="This collection is private"
        )
    return _detail(db, col, current_user)


@router.patch("/{collection_id}", response_model=CollectionDetailOut)
def update_collection(
    collection_id: str,
    payload: CollectionUpdate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> CollectionDetailOut:
    col = db.get(Collection, collection_id)
    if col is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found"
        )
    if col.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the collection owner can edit it",
        )

    fields_set = payload.model_fields_set
    if "title" in fields_set and payload.title is not None:
        col.title = payload.title.strip()
    if "description" in fields_set:
        col.description = payload.description.strip() if payload.description else None
    if "is_public" in fields_set and payload.is_public is not None:
        col.is_public = payload.is_public
    if "kind" in fields_set and payload.kind is not None:
        col.kind = payload.kind
    col.updated_at = datetime.now(timezone.utc)
    db.commit()
    return get_collection(collection_id, current_user, db)


@router.delete("/{collection_id}")
def delete_collection(
    collection_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    col = db.get(Collection, collection_id)
    if col is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found"
        )
    if col.user_id != current_user.id and current_user.role not in (
        "admin",
        "moderator",
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to delete this collection",
        )
    db.delete(col)
    db.commit()
    return {"deleted": True}


@router.post("/{collection_id}/items", response_model=CollectionDetailOut)
def add_item_to_collection(
    collection_id: str,
    payload: CollectionEntryAdd,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> CollectionDetailOut:
    col = db.get(Collection, collection_id)
    if col is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found"
        )
    if col.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can modify this collection",
        )
    item = db.get(Item, payload.item_id)
    if item is None or item.is_hidden:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    entry = CollectionItem(
        collection_id=collection_id,
        item_id=payload.item_id,
        position=payload.position,
        tier_label=payload.tier_label,
        note=payload.note.strip() if payload.note else None,
    )
    db.add(entry)
    col.updated_at = datetime.now(timezone.utc)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Item is already in this collection",
        ) from exc
    return get_collection(collection_id, current_user, db)


@router.patch("/{collection_id}/items/{item_id}", response_model=CollectionDetailOut)
def update_collection_item(
    collection_id: str,
    item_id: str,
    payload: CollectionEntryUpdate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> CollectionDetailOut:
    col = db.get(Collection, collection_id)
    if col is None or col.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can modify this collection",
        )
    entry = db.scalar(
        select(CollectionItem).where(
            CollectionItem.collection_id == collection_id,
            CollectionItem.item_id == item_id,
        )
    )
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not in collection",
        )
    fields_set = payload.model_fields_set
    if "position" in fields_set and payload.position is not None:
        entry.position = payload.position
    if "tier_label" in fields_set:
        entry.tier_label = payload.tier_label
    if "note" in fields_set:
        entry.note = payload.note.strip() if payload.note else None
    col.updated_at = datetime.now(timezone.utc)
    db.commit()
    return get_collection(collection_id, current_user, db)


@router.delete("/{collection_id}/items/{item_id}")
def remove_item_from_collection(
    collection_id: str,
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    col = db.get(Collection, collection_id)
    if col is None or col.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can modify this collection",
        )
    entry = db.scalar(
        select(CollectionItem).where(
            CollectionItem.collection_id == collection_id,
            CollectionItem.item_id == item_id,
        )
    )
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not in collection",
        )
    db.delete(entry)
    col.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"deleted": True}
