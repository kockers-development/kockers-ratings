from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.wrapped import build_yearly_wrapped, get_wrapped_status

router = APIRouter(prefix="/api/v1/wrapped", tags=["Wrapped"])


@router.get("/status")
def wrapped_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return Yearly Wrapped unlock status and available years (starts Dec 2027)."""
    return get_wrapped_status(db, current_user)


@router.get("/{year}")
def get_yearly_wrapped(
    year: int,
    preview: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return 12-screen Yearly Wrapped recap for `year` (or locked state before Dec 1)."""
    effective_preview = bool(preview) and current_user.role == "admin"
    try:
        return build_yearly_wrapped(db, current_user, year, preview=effective_preview)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
