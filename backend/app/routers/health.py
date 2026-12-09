from fastapi import APIRouter

root_health_router = APIRouter(tags=["Health"])
api_health_router = APIRouter(prefix="/api/v1", tags=["Health"])


@root_health_router.get("/up")
@api_health_router.get("/health")
def health_check() -> dict[str, str]:
    """Liveness probe endpoint."""
    return {"status": "ok", "service": "kockers-ratings-api"}
