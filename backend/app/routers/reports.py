from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import ensure_not_frozen
from app.models.catalog import Category, Item, Subcategory
from app.models.moderation import Report
from app.models.rating import Rating
from app.models.social import RatingComment
from app.models.user import User
from app.schemas.moderation import ReportCreate, ReportOut
from app.services.rate_limit import check_rate_limit_window

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])

_TARGET_MODELS = {
    "item": Item,
    "rating": Rating,
    "comment": RatingComment,
    "user": User,
    "category": Category,
    "subcategory": Subcategory,
}


@router.post("", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportCreate,
    current_user: User = Depends(ensure_not_frozen),
    db: Session = Depends(get_db),
) -> ReportOut:
    """Submit a user report about duplicate, broken cover, spam, or abuse."""
    check_rate_limit_window(
        f"reports:create:user:{current_user.id}", limit=10, window_seconds=300
    )
    model_cls = _TARGET_MODELS.get(payload.target_type)
    if model_cls is None or db.get(model_cls, payload.target_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Reported target not found"
        )

    existing_open = db.scalar(
        select(Report.id).where(
            Report.reporter_id == current_user.id,
            Report.target_type == payload.target_type,
            Report.target_id == payload.target_id,
            Report.status.in_(("open", "pending")),
        )
    )
    if existing_open is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an open report for this target",
        )

    report = Report(
        reporter_id=current_user.id,
        target_type=payload.target_type,
        target_id=payload.target_id,
        reason=payload.reason,
        details=payload.details,
        status="pending",
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return ReportOut(
        id=report.id,
        reporter_username=current_user.username,
        target_type=report.target_type,
        target_id=report.target_id,
        reason=report.reason,
        details=report.details,
        status=report.status,
        resolution_note=report.resolution_note,
        created_at=report.created_at,
        resolved_at=report.resolved_at,
    )
