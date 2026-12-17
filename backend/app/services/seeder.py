from sqlalchemy import func, select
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


def seed_database(db: Session) -> None:
    """Idempotently populate base catalog structure and optional initial admin from env."""
    need_catalog = False
    if settings.SEED_CATALOG_ON_START:
        categories_count = db.scalar(select(func.count(Category.id))) or 0
        need_catalog = categories_count < len(CATALOG_SEED)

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

    if not need_catalog and not need_admin:
        return

    if need_catalog:
        for cat_name, sub_names in CATALOG_SEED.items():
            category = db.scalar(select(Category).where(Category.name == cat_name))
            if category is None:
                category = Category(name=cat_name, status="approved")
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
