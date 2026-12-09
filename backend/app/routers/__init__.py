from app.routers.auth import router as auth_router
from app.routers.categories import router as categories_router
from app.routers.favorites import router as favorites_router
from app.routers.health import api_health_router, root_health_router
from app.routers.items import router as items_router
from app.routers.ratings import router as ratings_router
from app.routers.subcategories import router as subcategories_router

__all__ = [
    "root_health_router",
    "api_health_router",
    "auth_router",
    "categories_router",
    "subcategories_router",
    "items_router",
    "ratings_router",
    "favorites_router",
]
