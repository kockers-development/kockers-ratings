from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import case, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import get_optional_user
from app.models.catalog import Category, Creator, Item, Subcategory
from app.models.user import User
from app.schemas.catalog import (
    VALID_CREATOR_KINDS,
    CreatorBrief,
    CreatorDetailOut,
)
from app.services.catalog_presenter import build_items_out

router = APIRouter(prefix="/api/v1/creators", tags=["Creators"])


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.get("", response_model=list[CreatorBrief])
def list_creators(
    q: str | None = Query(default=None, max_length=160),
    kind: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[CreatorBrief]:
    """Search or list creators (artists, directors, studios, brands)."""
    stmt = select(Creator).order_by(Creator.name.asc())

    if q is not None and q.strip():
        pattern = f"%{_escape_like(q.strip())}%"
        stmt = stmt.where(Creator.name.ilike(pattern, escape="\\"))

    if kind is not None and kind.strip():
        clean_kind = kind.strip().lower()
        if clean_kind not in VALID_CREATOR_KINDS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid creator kind",
            )
        stmt = stmt.where(Creator.kind == clean_kind)

    creators = db.scalars(stmt.limit(limit)).all()
    return [CreatorBrief.model_validate(c) for c in creators]


@router.get("/{creator_id}", response_model=CreatorDetailOut)
def get_creator_detail(
    creator_id: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CreatorDetailOut:
    """Return creator profile and all visible items associated with this creator."""
    creator = db.get(Creator, creator_id)
    if creator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Creator not found"
        )

    is_mod = current_user is not None and current_user.role in ("admin", "moderator")
    stmt = (
        select(Item)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .join(Category, Subcategory.category_id == Category.id)
        .where(Item.creator_id == creator.id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
        .order_by(
            case((Item.parent_id.is_(None), 0), else_=1).asc(),
            Item.created_at.desc(),
        )
    )
    if not is_mod:
        stmt = stmt.where(
            Item.is_hidden.is_(False),
            Subcategory.status == "approved",
            Subcategory.is_hidden.is_(False),
            Category.status == "approved",
            Category.is_hidden.is_(False),
        )

    items = db.scalars(stmt).unique().all()
    items_out = build_items_out(db, items, current_user)
    return CreatorDetailOut(
        id=creator.id,
        name=creator.name,
        kind=creator.kind,
        items_count=len(items_out),
        items=items_out,
    )
