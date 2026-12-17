from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import ensure_not_frozen, get_current_user
from app.models.catalog import Category, Item, Subcategory
from app.models.moderation import EditRequest
from app.models.user import User
from app.schemas.moderation import EditRequestOut
from app.services.edit_requests import (
    VALID_EDIT_ENTITY_TYPES,
    build_edit_requests_out,
    get_edit_target_entity,
)
from app.services.media import delete_photo_files, save_uploaded_photo
from app.services.rate_limit import check_rate_limit_window
from app.services.smart_unique import ensure_smart_unique_title

router = APIRouter(prefix="/api/v1/edit-requests", tags=["Edit Requests"])


@router.post("", response_model=EditRequestOut, status_code=status.HTTP_201_CREATED)
async def create_edit_request(
    entity_type: str = Form(...),
    entity_id: str = Form(...),
    proposed_name: str | None = Form(default=None),
    proposed_description: str | None = Form(default=None),
    reason: str = Form(...),
    photo: UploadFile | None = File(default=None),
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> EditRequestOut:
    """Submit an edit request for a category, subcategory, or item created by the user."""
    if entity_type not in VALID_EDIT_ENTITY_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid entity_type. Allowed: item, category, subcategory",
        )

    clean_reason = reason.strip()
    if len(clean_reason) < 3 or len(clean_reason) > 500:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Reason must be between 3 and 500 characters",
        )

    if photo is not None and entity_type != "item":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Photo upload is only supported for items",
        )

    entity = get_edit_target_entity(db, entity_type, entity_id)
    if entity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{entity_type.capitalize()} not found",
        )

    is_staff = current_user.role in ("admin", "moderator")
    if not is_staff and entity.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the creator can request edits",
        )

    existing_pending = db.scalar(
        select(EditRequest.id).where(
            EditRequest.requester_id == current_user.id,
            EditRequest.entity_type == entity_type,
            EditRequest.entity_id == entity_id,
            EditRequest.status == "pending",
        )
    )
    if existing_pending is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An edit request for this entry is already pending",
        )

    current_name = entity.title if entity_type == "item" else entity.name
    current_description = entity.description if entity_type == "item" else None

    final_name: str | None = None
    if proposed_name is not None:
        clean_name = proposed_name.strip()
        if clean_name:
            if entity_type == "item":
                if len(clean_name) > 200:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Title must be between 1 and 200 characters",
                    )
            else:
                if len(clean_name) < 2 or len(clean_name) > 120:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Name must be between 2 and 120 characters",
                    )

            if clean_name != current_name:
                if entity_type == "category":
                    ensure_smart_unique_title(
                        db,
                        Category,
                        Category.name,
                        clean_name,
                        exclude_id=entity.id,
                    )
                elif entity_type == "subcategory":
                    ensure_smart_unique_title(
                        db,
                        Subcategory,
                        Subcategory.name,
                        clean_name,
                        filters={"category_id": entity.category_id},
                        exclude_id=entity.id,
                    )
                else:
                    ensure_smart_unique_title(
                        db,
                        Item,
                        Item.title,
                        clean_name,
                        filters={"subcategory_id": entity.subcategory_id},
                        exclude_id=entity.id,
                    )
                final_name = clean_name

    final_description: str | None = None
    if entity_type == "item" and proposed_description is not None:
        clean_description = proposed_description.strip()
        if clean_description:
            if len(clean_description) > 5000:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Description must be between 1 and 5000 characters",
                )
            if clean_description != current_description:
                final_description = clean_description

    if final_name is None and final_description is None and photo is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No changes specified",
        )

    check_rate_limit_window(
        f"edit_req:user:{current_user.id}", limit=10, window_seconds=3600
    )

    proposed_photo_path: str | None = None
    proposed_thumbnail_path: str | None = None
    if photo is not None:
        proposed_photo_path, proposed_thumbnail_path = await save_uploaded_photo(photo)

    edit_request = EditRequest(
        entity_type=entity_type,
        entity_id=entity_id,
        requester_id=current_user.id,
        status="pending",
        proposed_name=final_name,
        proposed_description=final_description,
        proposed_photo_path=proposed_photo_path,
        proposed_thumbnail_path=proposed_thumbnail_path,
        reason=clean_reason,
    )
    try:
        db.add(edit_request)
        db.commit()
        db.refresh(edit_request)
    except Exception:
        db.rollback()
        if proposed_photo_path or proposed_thumbnail_path:
            delete_photo_files(proposed_photo_path, proposed_thumbnail_path)
        raise

    return build_edit_requests_out(db, [edit_request])[0]


@router.get("/mine", response_model=list[EditRequestOut])
def list_my_edit_requests(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[EditRequestOut]:
    """List edit requests submitted by the current user, newest first."""
    requests = (
        db.scalars(
            select(EditRequest)
            .where(EditRequest.requester_id == current_user.id)
            .options(joinedload(EditRequest.requester))
            .order_by(EditRequest.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        .unique()
        .all()
    )
    return build_edit_requests_out(db, requests)
