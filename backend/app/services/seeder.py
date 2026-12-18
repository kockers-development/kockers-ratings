from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.catalog import Category, Subcategory
from app.models.user import User
from app.services.security import hash_password

CATALOG_SEED: dict[str, list[str]] = {
    "Films": ["Horror", "Thriller", "Drama", "Comedy", "Fantasy", "Action"],
    "Music": [
        "Rock",
        "Hip-hop",
        "R&B",
        "EDM",
        "Pop",
        "Reggae",
        "Chanson",
        "Mixed",
    ],
    "Anime": [
        "Romance",
        "Fantasy",
        "Action",
        "Drama",
        "Horror",
        "Mystery",
        "Comedy",
        "Isekai",
    ],
    "Cartoon": [
        "Comedy",
        "Drama",
        "Adventure",
        "Fantasy",
        "Horror",
        "Science",
        "Action",
        "Musical",
        "Childrens",
    ],
}


BASE_CATEGORY_DEFAULTS: dict[str, tuple[str, str]] = {
    "Films": ("media", "film"),
    "Music": ("music", "music"),
    "Anime": ("media", "anime"),
    "Cartoon": ("media", "anime"),
}


def seed_database(db: Session) -> None:
    """Idempotently populate base catalog structure, defaults, and optional initial admin from env."""
    need_backfill_expr = (
        ((Category.name == "Films") & (Category.meta_template == "none"))
        | (
            (Category.name == "Music")
            & (
                (Category.meta_template == "none")
                | (Category.rubric_preset == "media")
            )
        )
        | ((Category.name == "Anime") & (Category.meta_template == "none"))
        | ((Category.name == "Cartoon") & (Category.meta_template == "none"))
    )

    need_catalog = False
    need_backfill = False
    if settings.SEED_CATALOG_ON_START:
        # Single scalar query checks both missing catalog categories and un-backfilled defaults.
        status_flags = (
            db.scalar(
                select(
                    func.coalesce(func.sum(case((need_backfill_expr, 1), else_=0)), 0)
                    * 2
                    + case(
                        (func.count(Category.id) < len(CATALOG_SEED), 1), else_=0
                    )
                )
            )
            or 0
        )
        need_catalog = bool(status_flags & 1)
        need_backfill = status_flags >= 2
    else:
        need_backfill = bool(
            db.scalar(select(func.count(Category.id)).where(need_backfill_expr)) or 0
        )

    admin_email = (
        settings.ADMIN_EMAIL.strip().lower()
        if (settings.ADMIN_EMAIL and settings.ADMIN_PASSWORD)
        else None
    )
    need_admin = False
    if admin_email:
        existing_admin_id = db.scalar(
            select(User.id).where(func.lower(User.email) == admin_email)
        )
        need_admin = existing_admin_id is None

    if not need_catalog and not need_backfill and not need_admin:
        return

    if need_catalog:
        for cat_name, sub_names in CATALOG_SEED.items():
            default_preset, default_meta = BASE_CATEGORY_DEFAULTS.get(
                cat_name, ("media", "none")
            )
            category = db.scalar(select(Category).where(Category.name == cat_name))
            if category is None:
                category = Category(
                    name=cat_name,
                    status="approved",
                    rubric_preset=default_preset,
                    meta_template=default_meta,
                )
                db.add(category)
                db.flush()

            for sub_name in sub_names:
                subcat = db.scalar(
                    select(Subcategory).where(
                        Subcategory.category_id == category.id,
                        Subcategory.name == sub_name,
                    )
                )
                if subcat is None:
                    subcat = Subcategory(
                        name=sub_name,
                        category_id=category.id,
                        status="approved",
                    )
                    db.add(subcat)
                    db.flush()

    if need_backfill:
        base_categories = db.scalars(
            select(Category).where(
                Category.name.in_(list(BASE_CATEGORY_DEFAULTS.keys()))
            )
        ).all()
        for category in base_categories:
            default_preset, default_meta = BASE_CATEGORY_DEFAULTS[category.name]
            if category.meta_template == "none":
                category.meta_template = default_meta
            if category.name == "Music" and category.rubric_preset == "media":
                category.rubric_preset = default_preset

    if need_admin and admin_email:
        admin_username = (settings.ADMIN_USERNAME or "admin").strip() or "admin"
        username_taken = db.scalar(
            select(User.id).where(func.lower(User.username) == admin_username.lower())
        )
        if username_taken is None:
            db.add(
                User(
                    username=admin_username,
                    email=admin_email,
                    password_hash=hash_password(settings.ADMIN_PASSWORD),
                    role="admin",
                    approval_status="approved",
                )
            )

    db.commit()
