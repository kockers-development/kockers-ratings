from app.routers.auth import router as auth_router
from app.routers.categories import router as categories_router
from app.routers.client_errors import router as client_errors_router
from app.routers.collections import router as collections_router
from app.routers.creators import router as creators_router
from app.routers.edit_requests import router as edit_requests_router
from app.routers.favorites import router as favorites_router
from app.routers.health import api_health_router, root_health_router
from app.routers.items import router as items_router
from app.routers.metadata import router as metadata_router
from app.routers.moderation import router as moderation_router
from app.routers.notifications import router as notifications_router
from app.routers.og import router as og_router
from app.routers.ratings import router as ratings_router
from app.routers.reports import router as reports_router
from app.routers.seasons import router as seasons_router
from app.routers.subcategories import router as subcategories_router
from app.routers.users import router as users_router
from app.routers.wrapped import router as wrapped_router

__all__ = [
    "api_health_router",
    "auth_router",
    "categories_router",
    "client_errors_router",
    "collections_router",
    "creators_router",
    "edit_requests_router",
    "favorites_router",
    "items_router",
    "metadata_router",
    "moderation_router",
    "notifications_router",
    "og_router",
    "ratings_router",
    "reports_router",
    "root_health_router",
    "seasons_router",
    "subcategories_router",
    "users_router",
    "wrapped_router",
]
