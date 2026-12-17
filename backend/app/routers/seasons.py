from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_optional_user, require_admin
from app.models.progression import SeasonPick, SeasonTrophy
from app.models.user import User
from app.services.progression import get_user_season_stats_summary
from app.services.seasons import (
    finalize_season,
    get_current_season_info,
    get_season_leaderboard,
    get_season_meta,
    get_season_picks,
    get_visible_season_catalog,
)

router = APIRouter(prefix="/api/v1/seasons", tags=["Seasons"])


def _is_season_finalized(db: Session, season_code: str) -> bool:
    has_pick = db.scalar(
        select(SeasonPick.id).where(SeasonPick.season_code == season_code).limit(1)
    )
    if has_pick is not None:
        return True
    has_trophy = db.scalar(
        select(SeasonTrophy.id).where(SeasonTrophy.season_code == season_code).limit(1)
    )
    return has_trophy is not None


@router.get("/current")
def get_current_season(
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return metadata for the currently active season."""
    info = get_current_season_info()
    info["is_finalized"] = _is_season_finalized(db, info["season_code"])
    info["user_progress"] = (
        get_user_season_stats_summary(db, current_user.id, info["season_code"])
        if current_user is not None
        else None
    )
    return info


@router.get("/catalog")
def get_seasons_catalog(
    include_future: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return current and past seasons ordered from current to oldest."""
    current = get_current_season_info()
    catalog = get_visible_season_catalog(include_future=include_future)
    finalized_codes = set(
        db.scalars(select(SeasonPick.season_code).distinct()).all()
    ) | set(db.scalars(select(SeasonTrophy.season_code).distinct()).all())
    for entry in catalog:
        entry["is_finalized"] = entry["season_code"] in finalized_codes
    current["is_finalized"] = current["season_code"] in finalized_codes
    current_entry = next(
        (entry for entry in catalog if entry["is_current"]), current
    )
    past_seasons = [entry for entry in catalog if entry["is_past"]]
    return {
        "current_season_code": current["season_code"],
        "current_season": current_entry,
        "past_seasons": past_seasons,
        "total": len(catalog),
        "seasons": catalog,
    }


@router.get("/{season_code}/leaderboard")
def season_leaderboard(
    season_code: str,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return seasonal KXP leaderboard sorted by season KXP and quality reviews."""
    try:
        meta = get_season_meta(season_code)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc

    canonical = meta["season_code"]
    entries = get_season_leaderboard(db, canonical, limit=limit)
    return {
        "season": meta,
        "is_finalized": _is_season_finalized(db, canonical),
        "entries": entries,
    }


@router.get("/{season_code}/picks")
def season_picks(
    season_code: str,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return finalized SeasonPick winners or live Bayesian candidates per category."""
    try:
        meta = get_season_meta(season_code)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc

    canonical = meta["season_code"]
    picks = get_season_picks(db, canonical)
    return {
        "season": meta,
        "is_finalized": _is_season_finalized(db, canonical),
        "picks": picks,
    }


@router.post("/{season_code}/finalize")
def finalize_season_endpoint(
    season_code: str,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Finalize a season, awarding trophies and permanent category picks (admin only)."""
    try:
        get_season_meta(season_code)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    return finalize_season(db, season_code)
