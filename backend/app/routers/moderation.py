from datetime import datetime, timedelta, timezone
import json
from typing import Any, Literal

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
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies import require_admin, require_moderator
from app.models.catalog import Category, Item, ItemSubgenre, Photo, Subcategory
from app.models.moderation import AuditLog, AutoFlag, EditRequest, Report
from app.models.rating import Favorite, Rating
from app.models.social import CollectionItem, RatingComment
from app.models.user import User
from app.schemas.catalog import ItemOut
from app.schemas.moderation import (
    ChangeRoleRequest,
    EditRequestOut,
    EditRequestRejectRequest,
    FreezeUserRequest,
    MergeItemsRequest,
    ModerationActionRequest,
    ProfileClearRequest,
    ProfileFieldLockRequest,
    RejectRegistrationRequest,
    ShadowbanRequest,
    WarnUserRequest,
)
from app.services.cache import cache_invalidate_prefix
from app.services.catalog_presenter import build_items_out
from app.services.item_deletion import delete_item_cascade
from app.services.edit_requests import (
    build_edit_requests_out,
    get_edit_target_entity,
    get_entity_label,
    get_entity_link,
)
from app.services.mailer import send_registration_approved, send_registration_rejected
from app.services.media import delete_avatar_file, delete_photo_files, save_uploaded_photo
from app.services.metadata_lookup import download_remote_photo
from app.services.notifications import create_notification

router = APIRouter(prefix="/api/v1/moderation", tags=["Moderation"])


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _assert_can_moderate_user(actor: User, target: User) -> None:
    if target.id == actor.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot moderate yourself",
        )
    if actor.role != "admin" and target.role in ("admin", "moderator"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient privileges to moderate a staff account",
        )


def _log_audit(
    db: Session,
    actor: User,
    action: str,
    target_type: str,
    target_id: str,
    reason: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_id=actor.id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            reason=reason,
            details_json=json.dumps(details, ensure_ascii=False) if details else None,
        )
    )


def _target_preview(db: Session, target_type: str, target_id: str) -> str | None:
    if target_type == "item":
        it = db.get(Item, target_id)
        return it.title if it else None
    if target_type == "rating":
        r = db.get(Rating, target_id)
        if not r:
            return None
        return (r.description or f"Score {r.result:.2f}")[:120]
    if target_type == "comment":
        c = db.get(RatingComment, target_id)
        return c.content[:120] if c else None
    if target_type == "user":
        u = db.get(User, target_id)
        return f"@{u.username}" if u else None
    if target_type == "category":
        cat = db.get(Category, target_id)
        return cat.name if cat else None
    if target_type == "subcategory":
        sub = db.get(Subcategory, target_id)
        return sub.name if sub else None
    return None


@router.get("/inbox")
def get_moderation_inbox(
    _mod: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Unified moderation queue: pending reports, open auto-flags, pending categories/subcategories."""
    reports = db.scalars(
        select(Report)
        .where(Report.status == "pending")
        .options(joinedload(Report.reporter))
        .order_by(Report.created_at.desc())
        .limit(100)
    ).unique().all()

    flags = db.scalars(
        select(AutoFlag)
        .where(AutoFlag.status == "open")
        .options(joinedload(AutoFlag.user))
        .order_by(AutoFlag.created_at.desc())
        .limit(100)
    ).unique().all()

    pending_categories = db.scalars(
        select(Category)
        .where(Category.status == "pending")
        .order_by(Category.created_at.desc())
    ).all()

    pending_subcategories = db.scalars(
        select(Subcategory)
        .where(Subcategory.status == "pending")
        .options(joinedload(Subcategory.category))
        .order_by(Subcategory.created_at.desc())
    ).unique().all()

    pending_registrations = db.scalars(
        select(User)
        .where(User.approval_status == "pending")
        .order_by(User.created_at.asc())
        .limit(100)
    ).all()

    pending_edit_requests_count = (
        db.scalar(
            select(func.count(EditRequest.id)).where(EditRequest.status == "pending")
        )
        or 0
    )

    return {
        "counts": {
            "reports": len(reports),
            "auto_flags": len(flags),
            "pending_categories": len(pending_categories),
            "pending_subcategories": len(pending_subcategories),
            "pending_registrations": len(pending_registrations),
            "pending_edit_requests": int(pending_edit_requests_count),
        },
        "reports": [
            {
                "id": r.id,
                "reporter_username": r.reporter.username if r.reporter else None,
                "target_type": r.target_type,
                "target_id": r.target_id,
                "target_preview": _target_preview(db, r.target_type, r.target_id),
                "reason": r.reason,
                "details": r.details,
                "status": r.status,
                "created_at": r.created_at,
            }
            for r in reports
        ],
        "auto_flags": [
            {
                "id": f.id,
                "flag_type": f.flag_type,
                "target_type": f.target_type,
                "target_id": f.target_id,
                "target_preview": _target_preview(db, f.target_type, f.target_id),
                "username": f.user.username if f.user else None,
                "user_id": f.user_id,
                "details": f.details,
                "status": f.status,
                "created_at": f.created_at,
            }
            for f in flags
        ],
        "pending_categories": [
            {
                "id": c.id,
                "name": c.name,
                "status": c.status,
                "created_at": c.created_at,
            }
            for c in pending_categories
        ],
        "pending_subcategories": [
            {
                "id": s.id,
                "name": s.name,
                "category_id": s.category_id,
                "category_name": s.category.name if s.category else None,
                "status": s.status,
                "created_at": s.created_at,
            }
            for s in pending_subcategories
        ],
        "pending_registrations": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "registration_reason": u.registration_reason,
                "created_at": u.created_at,
            }
            for u in pending_registrations
        ],
    }


def _invalidate_catalog_caches() -> None:
    cache_invalidate_prefix("categories:")
    cache_invalidate_prefix("subcategories:")
    cache_invalidate_prefix("items:popular:")


@router.get("/edit-requests", response_model=list[EditRequestOut])
def list_edit_requests(
    status_filter: Literal["pending", "approved", "rejected", "all"] = Query(
        default="pending", alias="status"
    ),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _mod: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> list[EditRequestOut]:
    """List user edit requests for moderation filtered by status."""
    stmt = (
        select(EditRequest)
        .options(joinedload(EditRequest.requester))
        .order_by(EditRequest.created_at.desc())
    )
    if status_filter != "all":
        stmt = stmt.where(EditRequest.status == status_filter)
    requests = db.scalars(stmt.offset(offset).limit(limit)).unique().all()
    return build_edit_requests_out(db, requests)


@router.post("/edit-requests/{request_id}/approve", response_model=EditRequestOut)
def approve_edit_request(
    request_id: str,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> EditRequestOut:
    """Approve a pending edit request, apply changes to the catalog entity, and notify the requester."""
    edit_req = db.scalar(
        select(EditRequest)
        .where(EditRequest.id == request_id)
        .options(joinedload(EditRequest.requester))
    )
    if edit_req is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Edit request not found"
        )
    if edit_req.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Edit request has already been reviewed",
        )

    entity = get_edit_target_entity(db, edit_req.entity_type, edit_req.entity_id)
    if entity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{edit_req.entity_type.capitalize()} not found",
        )

    applied_changes: dict[str, Any] = {}
    if edit_req.proposed_name is not None:
        if edit_req.entity_type == "category":
            existing_id = db.scalar(
                select(Category.id).where(
                    Category.name == edit_req.proposed_name,
                    Category.id != entity.id,
                )
            )
            if existing_id is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Category with this name already exists",
                )
            applied_changes["name"] = {
                "old": entity.name,
                "new": edit_req.proposed_name,
            }
            entity.name = edit_req.proposed_name
        elif edit_req.entity_type == "subcategory":
            applied_changes["name"] = {
                "old": entity.name,
                "new": edit_req.proposed_name,
            }
            entity.name = edit_req.proposed_name
        elif edit_req.entity_type == "item":
            applied_changes["title"] = {
                "old": entity.title,
                "new": edit_req.proposed_name,
            }
            entity.title = edit_req.proposed_name

    if edit_req.entity_type == "item" and edit_req.proposed_description is not None:
        applied_changes["description_updated"] = True
        entity.description = edit_req.proposed_description

    old_photo_id: str | None = None
    old_files: tuple[str | None, str | None] = (None, None)
    if edit_req.entity_type == "item" and edit_req.proposed_photo_path:
        if entity.photo is not None:
            old_photo_id = entity.photo.id
            old_files = (entity.photo.path, entity.photo.thumbnail_path)
        new_photo = Photo(
            path=edit_req.proposed_photo_path,
            thumbnail_path=edit_req.proposed_thumbnail_path
            or edit_req.proposed_photo_path,
        )
        db.add(new_photo)
        db.flush()
        entity.photo_id = new_photo.id
        applied_changes["cover_replaced"] = True

    edit_req.status = "approved"
    edit_req.reviewer_id = moderator.id
    edit_req.reviewed_at = datetime.now(timezone.utc)

    entity_label = get_entity_label(edit_req.entity_type, entity)
    create_notification(
        db,
        user_id=edit_req.requester_id,
        kind="moderation_edit_approved",
        title="Заявка на правку одобрена",
        body=f"Правки для «{entity_label}» приняты модератором.",
        link=get_entity_link(edit_req.entity_type, entity),
    )
    _log_audit(
        db,
        moderator,
        action="edit_request:approve",
        target_type=edit_req.entity_type,
        target_id=edit_req.entity_id,
        reason=edit_req.reason,
        details={"request_id": edit_req.id, **applied_changes},
    )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists",
        ) from exc

    if old_photo_id is not None:
        still_used = db.scalar(
            select(Item.id).where(Item.photo_id == old_photo_id).limit(1)
        )
        if still_used is None:
            old_photo = db.get(Photo, old_photo_id)
            if old_photo is not None:
                db.delete(old_photo)
                db.commit()
            delete_photo_files(*old_files)

    _invalidate_catalog_caches()

    refreshed = db.scalar(
        select(EditRequest)
        .where(EditRequest.id == request_id)
        .options(joinedload(EditRequest.requester))
    )
    return build_edit_requests_out(db, [refreshed])[0]


@router.post("/edit-requests/{request_id}/reject", response_model=EditRequestOut)
def reject_edit_request(
    request_id: str,
    payload: EditRequestRejectRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> EditRequestOut:
    """Reject a pending edit request with a mandatory comment and clean up draft files."""
    edit_req = db.scalar(
        select(EditRequest)
        .where(EditRequest.id == request_id)
        .options(joinedload(EditRequest.requester))
    )
    if edit_req is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Edit request not found"
        )
    if edit_req.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Edit request has already been reviewed",
        )

    draft_files = (edit_req.proposed_photo_path, edit_req.proposed_thumbnail_path)
    edit_req.status = "rejected"
    edit_req.reviewer_id = moderator.id
    edit_req.review_comment = payload.comment
    edit_req.reviewed_at = datetime.now(timezone.utc)

    entity = get_edit_target_entity(db, edit_req.entity_type, edit_req.entity_id)
    entity_label = get_entity_label(edit_req.entity_type, entity)
    body_text = (
        f"Заявка на правку «{entity_label}» отклонена. Комментарий: {payload.comment}"
        if entity is not None
        else f"Заявка на правку отклонена. Комментарий: {payload.comment}"
    )
    create_notification(
        db,
        user_id=edit_req.requester_id,
        kind="moderation_edit_rejected",
        title="Заявка на правку отклонена",
        body=body_text,
        link=get_entity_link(edit_req.entity_type, entity),
    )
    _log_audit(
        db,
        moderator,
        action="edit_request:reject",
        target_type=edit_req.entity_type,
        target_id=edit_req.entity_id,
        reason=payload.comment,
        details={"request_id": edit_req.id},
    )
    db.commit()

    delete_photo_files(*draft_files)

    refreshed = db.scalar(
        select(EditRequest)
        .where(EditRequest.id == request_id)
        .options(joinedload(EditRequest.requester))
    )
    return build_edit_requests_out(db, [refreshed])[0]


@router.get("/registrations")
def list_registrations(
    approval_status: Literal["pending", "approved", "rejected"] = Query(
        default="pending", alias="status"
    ),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _mod: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """List user registrations filtered by approval status."""
    order_col = (
        User.created_at.asc()
        if approval_status == "pending"
        else User.created_at.desc()
    )
    stmt = (
        select(User)
        .where(User.approval_status == approval_status)
        .order_by(order_col)
    )
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    users = db.scalars(stmt.offset(offset).limit(limit)).all()
    return {
        "total": int(total),
        "status": approval_status,
        "registrations": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "role": u.role,
                "approval_status": u.approval_status,
                "registration_reason": u.registration_reason,
                "rejection_reason": u.rejection_reason,
                "approved_at": u.approved_at,
                "approved_by_id": u.approved_by_id,
                "created_at": u.created_at,
            }
            for u in users
        ],
    }


@router.post("/users/{user_id}/approve")
def approve_user_registration(
    user_id: str,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Approve a pending user registration and notify the user by email."""
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    target.approval_status = "approved"
    target.rejection_reason = None
    target.approved_at = datetime.now(timezone.utc)
    target.approved_by_id = moderator.id
    _log_audit(
        db,
        moderator,
        action="approve_user",
        target_type="user",
        target_id=target.id,
        reason=None,
        details={"username": target.username, "email": target.email},
    )
    db.commit()

    email_sent = send_registration_approved(target.email, target.username)
    return {
        "status": "ok",
        "approval_status": "approved",
        "email_sent": email_sent,
    }


@router.post("/users/{user_id}/reject")
def reject_user_registration(
    user_id: str,
    payload: RejectRegistrationRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Reject a user registration with a mandatory reason and email notification."""
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    _assert_can_moderate_user(moderator, target)

    now = datetime.now(timezone.utc)
    target.approval_status = "rejected"
    target.rejection_reason = payload.reason
    target.token_valid_after = now
    _log_audit(
        db,
        moderator,
        action="reject_user",
        target_type="user",
        target_id=target.id,
        reason=payload.reason,
        details={"username": target.username, "email": target.email},
    )
    db.commit()

    email_sent = send_registration_rejected(target.email, target.username, payload.reason)
    return {
        "status": "ok",
        "approval_status": "rejected",
        "email_sent": email_sent,
    }


def _apply_target_action(
    db: Session,
    actor: User,
    target_type: str,
    target_id: str,
    action: str,
    note: str | None,
) -> list[tuple[str, str]]:
    target_user_id: str | None = None
    orphan_photo_files: list[tuple[str, str]] = []
    if target_type == "item":
        if action == "delete":
            deleted = delete_item_cascade(db, target_id, delete_children=True)
            if deleted is not None:
                target_user_id, _, _, _, orphan_photo_files = deleted
        else:
            obj = db.get(Item, target_id)
            if obj is not None:
                target_user_id = obj.created_by
                if action == "hide":
                    obj.is_hidden = True
                elif action == "approve":
                    obj.is_hidden = False
    elif target_type == "rating":
        obj = db.get(Rating, target_id)
        if obj is not None:
            target_user_id = obj.user_id
            if action == "hide":
                obj.is_hidden = True
                obj.needs_review = False
            elif action == "approve":
                obj.is_hidden = False
                obj.needs_review = False
            elif action == "delete":
                db.delete(obj)
    elif target_type == "comment":
        obj = db.get(RatingComment, target_id)
        if obj is not None:
            target_user_id = obj.user_id
            if action == "hide":
                obj.is_hidden = True
            elif action == "approve":
                obj.is_hidden = False
            elif action == "delete":
                db.delete(obj)
    elif target_type == "user":
        obj = db.get(User, target_id)
        if obj is not None:
            target_user_id = obj.id
    elif target_type == "category":
        obj = db.get(Category, target_id)
        if obj is not None:
            target_user_id = obj.created_by
            if action == "approve":
                obj.status = "approved"
                obj.is_hidden = False
            elif action == "hide":
                obj.status = "hidden"
                obj.is_hidden = True
            elif action == "delete":
                db.delete(obj)
    elif target_type == "subcategory":
        obj = db.get(Subcategory, target_id)
        if obj is not None:
            target_user_id = obj.created_by
            if action == "approve":
                obj.status = "approved"
                obj.is_hidden = False
            elif action == "hide":
                obj.status = "hidden"
                obj.is_hidden = True
            elif action == "delete":
                db.delete(obj)

    if action == "warn" and target_user_id:
        u = db.get(User, target_user_id)
        if u is not None:
            _assert_can_moderate_user(actor, u)
            u.warnings_count = int(u.warnings_count or 0) + 1
            create_notification(
                db,
                user_id=u.id,
                kind="moderation_warning",
                title="Предупреждение от модератора",
                body=note or "Ваш контент нарушает правила площадки.",
                link="/profile",
            )
    return orphan_photo_files


@router.post("/reports/{report_id}/action")
def handle_report_action(
    report_id: str,
    payload: ModerationActionRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """One-click moderation action on a user report."""
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Report not found"
        )

    orphan_photo_files = _apply_target_action(
        db,
        moderator,
        report.target_type,
        report.target_id,
        payload.action,
        payload.note,
    )
    report.status = "rejected" if payload.action == "dismiss" else "resolved"
    report.resolved_by = moderator.id
    report.resolution_note = payload.note
    report.resolved_at = datetime.now(timezone.utc)

    _log_audit(
        db,
        moderator,
        action=f"report:{payload.action}",
        target_type=report.target_type,
        target_id=report.target_id,
        reason=payload.note or report.reason,
        details={"report_id": report.id},
    )

    if report.reporter_id and report.reporter_id != moderator.id:
        status_text = (
            "отклонена" if payload.action == "dismiss" else "рассмотрена и обработана"
        )
        create_notification(
            db,
            user_id=report.reporter_id,
            kind="moderation_report",
            title="Решение по вашей жалобе",
            body=f"Ваша жалоба {status_text} модератором.",
            link="/profile",
        )

    db.commit()
    for path, thumb_path in orphan_photo_files:
        delete_photo_files(path, thumb_path)
    _invalidate_catalog_caches()
    return {"id": report.id, "status": report.status, "action": payload.action}


@router.post("/flags/{flag_id}/action")
def handle_flag_action(
    flag_id: str,
    payload: ModerationActionRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Resolve or dismiss an automatic anti-spam flag."""
    flag = db.get(AutoFlag, flag_id)
    if flag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Auto-flag not found"
        )

    orphan_photo_files: list[tuple[str, str]] = []
    if payload.action in ("approve", "hide", "delete", "warn"):
        orphan_photo_files = _apply_target_action(
            db,
            moderator,
            flag.target_type,
            flag.target_id,
            payload.action,
            payload.note,
        )

    flag.status = "dismissed" if payload.action == "dismiss" else "resolved"
    flag.resolved_by = moderator.id
    flag.resolved_at = datetime.now(timezone.utc)

    _log_audit(
        db,
        moderator,
        action=f"flag:{payload.action}",
        target_type=flag.target_type,
        target_id=flag.target_id,
        reason=payload.note or flag.flag_type,
        details={"flag_id": flag.id, "flag_type": flag.flag_type},
    )
    db.commit()
    for path, thumb_path in orphan_photo_files:
        delete_photo_files(path, thumb_path)
    _invalidate_catalog_caches()
    return {"id": flag.id, "status": flag.status, "action": payload.action}


@router.post("/categories/{category_id}/moderate")
def moderate_category(
    category_id: str,
    payload: ModerationActionRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    cat = db.get(Category, category_id)
    if cat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    _apply_target_action(
        db, moderator, "category", category_id, payload.action, payload.note
    )
    _log_audit(
        db,
        moderator,
        action=f"category:{payload.action}",
        target_type="category",
        target_id=category_id,
        reason=payload.note,
    )
    db.commit()
    _invalidate_catalog_caches()
    return {"id": category_id, "action": payload.action}


@router.post("/subcategories/{subcategory_id}/moderate")
def moderate_subcategory(
    subcategory_id: str,
    payload: ModerationActionRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    sub = db.get(Subcategory, subcategory_id)
    if sub is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found"
        )
    _apply_target_action(
        db, moderator, "subcategory", subcategory_id, payload.action, payload.note
    )
    _log_audit(
        db,
        moderator,
        action=f"subcategory:{payload.action}",
        target_type="subcategory",
        target_id=subcategory_id,
        reason=payload.note,
    )
    db.commit()
    _invalidate_catalog_caches()
    return {"id": subcategory_id, "action": payload.action}


@router.patch("/items/{item_id}", response_model=ItemOut)
async def moderate_edit_item(
    item_id: str,
    title: str | None = Form(default=None),
    description: str | None = Form(default=None),
    subcategory_id: str | None = Form(default=None),
    is_hidden: bool | None = Form(default=None),
    reason: str | None = Form(default=None),
    photo: UploadFile | None = File(default=None),
    photo_url: str | None = Form(default=None),
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> ItemOut:
    """Edit an item's title/description, move to another subcategory, hide/unhide, or replace cover."""
    item = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    changes: dict[str, Any] = {}
    if title is not None and title.strip():
        changes["title"] = {"old": item.title, "new": title.strip()[:200]}
        item.title = title.strip()[:200]
    if description is not None and description.strip():
        changes["description_updated"] = True
        item.description = description.strip()[:5000]
    clean_subcat_id = subcategory_id.strip() if subcategory_id else None
    if clean_subcat_id and clean_subcat_id != item.subcategory_id:
        if db.get(Subcategory, clean_subcat_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target subcategory not found",
            )
        changes["subcategory_id"] = {"old": item.subcategory_id, "new": clean_subcat_id}
        item.subcategory_id = clean_subcat_id
    if is_hidden is not None:
        changes["is_hidden"] = is_hidden
        item.is_hidden = is_hidden

    old_photo_id = item.photo.id if item.photo is not None else None
    old_files = (
        (item.photo.path, item.photo.thumbnail_path) if item.photo is not None else (None, None)
    )
    new_photo_files: tuple[str | None, str | None] = (None, None)
    if photo is not None:
        new_photo_files = await save_uploaded_photo(photo)
    elif photo_url and photo_url.strip():
        new_photo_files = await download_remote_photo(photo_url)

    if new_photo_files[0] is not None:
        new_photo = Photo(path=new_photo_files[0], thumbnail_path=new_photo_files[1])
        db.add(new_photo)
        db.flush()
        item.photo_id = new_photo.id
        changes["cover_replaced"] = True

    _log_audit(
        db,
        moderator,
        action="item:edit",
        target_type="item",
        target_id=item.id,
        reason=reason,
        details=changes,
    )
    db.commit()

    if new_photo_files[0] is not None and old_photo_id is not None:
        still_used = db.scalar(
            select(Item.id).where(Item.photo_id == old_photo_id).limit(1)
        )
        if still_used is None:
            old_photo = db.get(Photo, old_photo_id)
            if old_photo is not None:
                db.delete(old_photo)
                db.commit()
            delete_photo_files(*old_files)

    _invalidate_catalog_caches()
    updated = db.scalar(
        select(Item)
        .where(Item.id == item_id)
        .options(
            joinedload(Item.photo),
            joinedload(Item.subcategory).joinedload(Subcategory.category),
        )
    )
    return build_items_out(db, [updated], moderator)[0]


@router.post("/items/merge")
def merge_duplicate_items(
    payload: MergeItemsRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Merge duplicate source_item into target_item, moving ratings, favorites, and collections."""
    if payload.source_item_id == payload.target_item_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and target items must be different",
        )

    source = db.scalar(
        select(Item)
        .where(Item.id == payload.source_item_id)
        .options(joinedload(Item.photo), joinedload(Item.subcategory))
    )
    target = db.scalar(
        select(Item)
        .where(Item.id == payload.target_item_id)
        .options(joinedload(Item.subcategory))
    )
    if source is None or target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source or target item not found",
        )

    # 1. Move non-conflicting ratings
    target_rating_users = set(
        db.scalars(
            select(Rating.user_id).where(Rating.item_id == target.id)
        ).all()
    )
    source_ratings = db.scalars(
        select(Rating).where(Rating.item_id == source.id)
    ).all()
    moved_ratings = 0
    skipped_ratings = 0
    for r in source_ratings:
        if r.user_id in target_rating_users:
            db.delete(r)
            skipped_ratings += 1
        else:
            r.item_id = target.id
            target_rating_users.add(r.user_id)
            moved_ratings += 1

    # 2. Move non-conflicting favorites
    target_fav_users = set(
        db.scalars(
            select(Favorite.user_id).where(Favorite.item_id == target.id)
        ).all()
    )
    source_favs = db.scalars(
        select(Favorite).where(Favorite.item_id == source.id)
    ).all()
    moved_favorites = 0
    for f in source_favs:
        if f.user_id in target_fav_users:
            db.delete(f)
        else:
            f.item_id = target.id
            target_fav_users.add(f.user_id)
            moved_favorites += 1

    # 3. Move non-conflicting collection entries
    target_col_ids = set(
        db.scalars(
            select(CollectionItem.collection_id).where(
                CollectionItem.item_id == target.id
            )
        ).all()
    )
    source_col_entries = db.scalars(
        select(CollectionItem).where(CollectionItem.item_id == source.id)
    ).all()
    moved_collections = 0
    for ce in source_col_entries:
        if ce.collection_id in target_col_ids:
            db.delete(ce)
        else:
            ce.item_id = target.id
            target_col_ids.add(ce.collection_id)
            moved_collections += 1

    # 4. Move non-conflicting secondary subgenres within the same category
    target_category_id = target.subcategory.category_id if target.subcategory else None
    target_subgenre_ids = set(
        db.scalars(
            select(ItemSubgenre.subcategory_id).where(
                ItemSubgenre.item_id == target.id
            )
        ).all()
    )
    source_subgenre_rows = db.execute(
        select(ItemSubgenre, Subcategory.category_id)
        .join(Subcategory, ItemSubgenre.subcategory_id == Subcategory.id)
        .where(ItemSubgenre.item_id == source.id)
    ).all()
    for link, subcat_cat_id in source_subgenre_rows:
        if (
            target_category_id is not None
            and subcat_cat_id == target_category_id
            and link.subcategory_id != target.subcategory_id
            and link.subcategory_id not in target_subgenre_ids
        ):
            db.add(
                ItemSubgenre(
                    item_id=target.id,
                    subcategory_id=link.subcategory_id,
                )
            )
            target_subgenre_ids.add(link.subcategory_id)
        db.delete(link)

    source_title = source.title
    photo_record = source.photo
    photo_id = photo_record.id if photo_record is not None else None
    photo_files = (
        (photo_record.path, photo_record.thumbnail_path)
        if photo_record is not None
        else (None, None)
    )

    db.flush()
    db.delete(source)
    db.flush()
    deleted_photo = False
    if photo_record is not None and photo_id is not None:
        still_used = db.scalar(
            select(Item.id).where(Item.photo_id == photo_id).limit(1)
        )
        if still_used is None:
            db.delete(photo_record)
            deleted_photo = True

    _log_audit(
        db,
        moderator,
        action="item:merge",
        target_type="item",
        target_id=target.id,
        reason=payload.reason,
        details={
            "source_item_id": payload.source_item_id,
            "source_title": source_title,
            "target_title": target.title,
            "moved_ratings": moved_ratings,
            "skipped_ratings": skipped_ratings,
            "moved_favorites": moved_favorites,
            "moved_collections": moved_collections,
        },
    )
    db.commit()
    _invalidate_catalog_caches()
    if deleted_photo:
        delete_photo_files(*photo_files)

    return {
        "merged": True,
        "target_item_id": target.id,
        "moved_ratings": moved_ratings,
        "skipped_ratings": skipped_ratings,
        "moved_favorites": moved_favorites,
        "moved_collections": moved_collections,
    }


@router.get("/users")
def list_users_for_moderation(
    q: str | None = Query(default=None, max_length=120),
    role: str | None = Query(default=None),
    limit: int = Query(default=40, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _mod: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    stmt = select(User).order_by(User.created_at.desc())
    if q and q.strip():
        term = f"%{_escape_like(q.strip())}%"
        stmt = stmt.where(
            User.username.ilike(term, escape="\\") | User.email.ilike(term, escape="\\")
        )
    if role:
        stmt = stmt.where(User.role == role)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    users = db.scalars(stmt.offset(offset).limit(limit)).all()
    return {
        "total": int(total),
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "role": u.role,
                "bio": u.bio,
                "avatar_url": u.avatar_url,
                "avatar_locked": u.avatar_locked,
                "avatar_lock_reason": u.avatar_lock_reason,
                "bio_locked": u.bio_locked,
                "bio_lock_reason": u.bio_lock_reason,
                "is_shadowbanned": u.is_shadowbanned,
                "frozen_until": u.frozen_until,
                "freeze_reason": u.freeze_reason,
                "warnings_count": u.warnings_count,
                "approval_status": u.approval_status,
                "registration_reason": u.registration_reason,
                "rejection_reason": u.rejection_reason,
                "created_at": u.created_at,
            }
            for u in users
        ],
    }


@router.post("/users/{user_id}/shadowban")
def set_user_shadowban(
    user_id: str,
    payload: ShadowbanRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    _assert_can_moderate_user(moderator, target)
    target.is_shadowbanned = payload.enabled
    _log_audit(
        db,
        moderator,
        action="user:shadowban" if payload.enabled else "user:unshadowban",
        target_type="user",
        target_id=target.id,
        reason=payload.reason,
        details={"username": target.username},
    )
    db.commit()
    _invalidate_catalog_caches()
    return {"user_id": target.id, "is_shadowbanned": target.is_shadowbanned}


@router.post("/users/{user_id}/freeze")
def freeze_user_account(
    user_id: str,
    payload: FreezeUserRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    _assert_can_moderate_user(moderator, target)

    if payload.days == 0:
        target.frozen_until = None
        target.freeze_reason = None
        action = "user:unfreeze"
    else:
        target.frozen_until = datetime.now(timezone.utc) + timedelta(days=payload.days)
        target.freeze_reason = payload.reason
        action = "user:freeze"
        create_notification(
            db,
            user_id=target.id,
            kind="moderation_freeze",
            title=f"Режим только чтение на {payload.days} дн.",
            body=payload.reason or "Доступ к публикации временно ограничен модератором.",
            link="/profile",
        )

    _log_audit(
        db,
        moderator,
        action=action,
        target_type="user",
        target_id=target.id,
        reason=payload.reason,
        details={"username": target.username, "days": payload.days},
    )
    db.commit()
    return {
        "user_id": target.id,
        "frozen_until": target.frozen_until,
        "freeze_reason": target.freeze_reason,
    }


@router.post("/users/{user_id}/warn")
def warn_user(
    user_id: str,
    payload: WarnUserRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    _assert_can_moderate_user(moderator, target)
    target.warnings_count = int(target.warnings_count or 0) + 1
    create_notification(
        db,
        user_id=target.id,
        kind="moderation_warning",
        title="Предупреждение от модератора",
        body=payload.reason,
        link="/profile",
    )
    _log_audit(
        db,
        moderator,
        action="user:warn",
        target_type="user",
        target_id=target.id,
        reason=payload.reason,
        details={"username": target.username, "warnings_count": target.warnings_count},
    )
    db.commit()
    return {"user_id": target.id, "warnings_count": target.warnings_count}


def _get_moderatable_user(db: Session, moderator: User, user_id: str) -> User:
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    _assert_can_moderate_user(moderator, target)
    return target


def _apply_profile_field_lock(
    db: Session,
    moderator: User,
    user_id: str,
    *,
    field: str,
    payload: ProfileFieldLockRequest,
    lock_title: str,
    unlock_title: str,
    unlock_body: str,
) -> User:
    target = _get_moderatable_user(db, moderator, user_id)
    locked_attr = f"{field}_locked"
    reason_attr = f"{field}_lock_reason"
    clean_reason = (payload.reason or "").strip()

    if payload.locked:
        if not clean_reason:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Lock reason is required",
            )
        setattr(target, locked_attr, True)
        setattr(target, reason_attr, clean_reason)
        action = f"user:{field}_lock"
        audit_reason: str | None = clean_reason
        create_notification(
            db,
            user_id=target.id,
            kind="moderation",
            title=lock_title,
            body=f"Причина: {clean_reason}",
            link="/profile",
        )
    else:
        setattr(target, locked_attr, False)
        setattr(target, reason_attr, None)
        action = f"user:{field}_unlock"
        audit_reason = clean_reason or None
        create_notification(
            db,
            user_id=target.id,
            kind="moderation",
            title=unlock_title,
            body=unlock_body,
            link="/profile",
        )

    _log_audit(
        db,
        moderator,
        action=action,
        target_type="user",
        target_id=target.id,
        reason=audit_reason,
        details={"username": target.username},
    )
    db.commit()
    return target


@router.post("/users/{user_id}/avatar/clear")
def clear_user_avatar(
    user_id: str,
    payload: ProfileClearRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = _get_moderatable_user(db, moderator, user_id)
    clean_reason = (payload.reason or "").strip() or None
    old_avatar_url = target.avatar_url
    target.avatar_url = None
    _log_audit(
        db,
        moderator,
        action="user:avatar_clear",
        target_type="user",
        target_id=target.id,
        reason=clean_reason,
        details={"username": target.username},
    )
    create_notification(
        db,
        user_id=target.id,
        kind="moderation",
        title="Аватар удалён модератором",
        body=(
            f"Причина: {clean_reason}"
            if clean_reason
            else "Аватар удалён модератором."
        ),
        link="/profile",
    )
    db.commit()
    if old_avatar_url:
        delete_avatar_file(old_avatar_url)
    return {"id": target.id, "avatar_url": None}


@router.post("/users/{user_id}/bio/clear")
def clear_user_bio(
    user_id: str,
    payload: ProfileClearRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = _get_moderatable_user(db, moderator, user_id)
    clean_reason = (payload.reason or "").strip() or None
    target.bio = None
    _log_audit(
        db,
        moderator,
        action="user:bio_clear",
        target_type="user",
        target_id=target.id,
        reason=clean_reason,
        details={"username": target.username},
    )
    create_notification(
        db,
        user_id=target.id,
        kind="moderation",
        title="Описание профиля удалено модератором",
        body=(
            f"Причина: {clean_reason}"
            if clean_reason
            else "Описание профиля удалено модератором."
        ),
        link="/profile",
    )
    db.commit()
    return {"id": target.id, "bio": None}


@router.post("/users/{user_id}/avatar/lock")
def lock_user_avatar(
    user_id: str,
    payload: ProfileFieldLockRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = _apply_profile_field_lock(
        db,
        moderator,
        user_id,
        field="avatar",
        payload=payload,
        lock_title="Редактирование аватара заблокировано",
        unlock_title="Редактирование аватара разблокировано",
        unlock_body="Ограничение на смену аватара снято.",
    )
    return {
        "id": target.id,
        "avatar_locked": target.avatar_locked,
        "avatar_lock_reason": target.avatar_lock_reason,
    }


@router.post("/users/{user_id}/bio/lock")
def lock_user_bio(
    user_id: str,
    payload: ProfileFieldLockRequest,
    moderator: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target = _apply_profile_field_lock(
        db,
        moderator,
        user_id,
        field="bio",
        payload=payload,
        lock_title="Редактирование описания заблокировано",
        unlock_title="Редактирование описания разблокировано",
        unlock_body="Ограничение на редактирование описания профиля снято.",
    )
    return {
        "id": target.id,
        "bio_locked": target.bio_locked,
        "bio_lock_reason": target.bio_lock_reason,
    }


@router.patch("/users/{user_id}/role")
def change_user_role(
    user_id: str,
    payload: ChangeRoleRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Admin-only role assignment (user / moderator / admin)."""
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    old_role = target.role
    if old_role == "admin" and payload.role != "admin":
        admins_count = (
            db.scalar(select(func.count(User.id)).where(User.role == "admin")) or 0
        )
        if admins_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot demote the last remaining administrator",
            )

    if payload.role != old_role:
        target.role = payload.role
        target.token_valid_after = datetime.now(timezone.utc)
    _log_audit(
        db,
        admin,
        action="user:role_change",
        target_type="user",
        target_id=target.id,
        reason=payload.reason,
        details={"username": target.username, "old_role": old_role, "new_role": payload.role},
    )
    db.commit()
    return {"user_id": target.id, "role": target.role}


@router.get("/audit-logs")
def list_audit_logs(
    action: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _mod: User = Depends(require_moderator),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    stmt = (
        select(AuditLog)
        .options(joinedload(AuditLog.actor))
        .order_by(AuditLog.created_at.desc())
    )
    if action and action.strip():
        stmt = stmt.where(AuditLog.action.ilike(f"%{_escape_like(action.strip())}%", escape="\\"))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    logs = db.scalars(stmt.offset(offset).limit(limit)).unique().all()
    return {
        "total": int(total),
        "logs": [
            {
                "id": entry.id,
                "actor_id": entry.actor_id,
                "actor_username": entry.actor.username if entry.actor else "system",
                "action": entry.action,
                "target_type": entry.target_type,
                "target_id": entry.target_id,
                "reason": entry.reason,
                "details": json.loads(entry.details_json) if entry.details_json else None,
                "created_at": entry.created_at,
            }
            for entry in logs
        ],
    }
