from fastapi import APIRouter, Depends, Query

from app.dependencies import get_current_user
from app.models.user import User
from app.services.metadata_lookup import lookup_metadata
from app.services.rate_limit import check_rate_limit_window

router = APIRouter(prefix="/api/v1/metadata", tags=["Metadata"])


@router.get("/lookup")
async def search_external_metadata(
    q: str = Query(..., min_length=2, max_length=120),
    source: str = Query(default="jikan", pattern="^(jikan|tmdb)$"),
    _current_user: User = Depends(get_current_user),
):
    """Fetch title/description/cover suggestions from Jikan (Anime) or TMDB (Films/TV)."""
    check_rate_limit_window(
        f"metadata:lookup:user:{_current_user.id}", limit=20, window_seconds=60
    )
    return {"results": await lookup_metadata(source, q)}
