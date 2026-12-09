from datetime import datetime, timedelta, timezone
from io import BytesIO

from PIL import Image, ImageDraw
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import BACKEND_DIR
from app.models.catalog import Category, Item, Photo, Subcategory
from app.models.rating import Favorite, Rating
from app.models.user import User
from app.services.media import _process_and_store_bytes, import_seed_image
from app.services.ranking import calculate_result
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

DEMO_USERS: list[tuple[str, str, str, str]] = [
    ("street_kocker", "demo@kockers.dev", "password123", "user"),
    ("zine_critic", "critic@kockers.dev", "password123", "user"),
    ("kockers_admin", "admin@kockers.dev", "admin12345", "admin"),
]


def _generate_fallback_poster(palette: tuple[str, str, str]) -> tuple[str, str]:
    """Fallback geometric street-art poster generator if a seed file is missing."""
    img = Image.new("RGB", (800, 1400), palette[0])
    draw = ImageDraw.Draw(img)
    draw.rectangle((48, 48, 752, 1352), outline=palette[1], width=16)
    draw.polygon([(80, 1100), (720, 260), (720, 1300), (80, 1300)], fill=palette[2])
    draw.ellipse((140, 220, 660, 740), fill=palette[1])
    for y in range(180, 1260, 48):
        for x in range(120, 680, 48):
            draw.ellipse((x, y, x + 10, y + 10), fill=palette[0])
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return _process_and_store_bytes(buf.getvalue())


def _load_seed_poster(filename: str, fallback_palette: tuple[str, str, str]) -> tuple[str, str]:
    seed_file = BACKEND_DIR / "storage" / "seed" / filename
    if seed_file.is_file():
        return import_seed_image(seed_file)
    return _generate_fallback_poster(fallback_palette)


def seed_database(db: Session) -> None:
    """Idempotently populate base categories, subcategories, demo users, and flagship items."""
    category_map: dict[str, Category] = {}
    subcategory_map: dict[tuple[str, str], Subcategory] = {}

    for cat_name, sub_names in CATALOG_SEED.items():
        category = db.scalar(select(Category).where(Category.name == cat_name))
        if category is None:
            category = Category(name=cat_name)
            db.add(category)
            db.flush()
        category_map[cat_name] = category

        for sub_name in sub_names:
            subcat = db.scalar(
                select(Subcategory).where(
                    Subcategory.category_id == category.id,
                    Subcategory.name == sub_name,
                )
            )
            if subcat is None:
                subcat = Subcategory(name=sub_name, category_id=category.id)
                db.add(subcat)
                db.flush()
            subcategory_map[(cat_name, sub_name)] = subcat

    user_map: dict[str, User] = {}
    for username, email, password, role in DEMO_USERS:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            user = db.scalar(select(User).where(User.username == username))
        if user is None:
            user = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                role=role,
            )
            db.add(user)
            db.flush()
        user_map[username] = user

    items_count = db.scalar(select(func.count(Item.id))) or 0
    if items_count == 0:
        now = datetime.now(timezone.utc)
        street_kocker = user_map["street_kocker"]
        zine_critic = user_map["zine_critic"]

        flagship_specs = [
            {
                "title": "Neon Concrete",
                "description": (
                    "Rain-slicked midnight brutalism, razor-sharp synth tension, "
                    "and an unforgettable third-act subway pursuit."
                ),
                "cat": "Films",
                "sub": "Thriller",
                "poster": "film_neon_concrete.jpg",
                "fallback": ("#121216", "#A3D842", "#2C2E3A"),
                "created_at": now - timedelta(hours=1),
                "ratings": [
                    (
                        street_kocker,
                        "Relentless pacing and towering concrete cinematography. Instant classic.",
                        (5, 5, 5, 5, 5, 4, 10),
                    ),
                    (
                        zine_critic,
                        "Sound design hits like a freight train. Minor lull mid-act, still razor sharp.",
                        (5, 5, 4, 5, 4, 5, 9),
                    ),
                ],
            },
            {
                "title": "Chrome Ronin",
                "description": (
                    "Hand-inked cyberpunk swordplay cutting across orbital slums "
                    "with visceral frame-by-frame choreography."
                ),
                "cat": "Anime",
                "sub": "Action",
                "poster": "anime_chrome_ronin.jpg",
                "fallback": ("#0F172A", "#38BDF8", "#E11D48"),
                "created_at": now - timedelta(hours=2),
                "ratings": [
                    (
                        street_kocker,
                        "Every blade clash feels kinetic and tactile. Top-tier sakuga showcase.",
                        (4, 5, 4, 4, 4, 4, 8),
                    ),
                    (
                        zine_critic,
                        "Bold color scripts and crisp mech silhouettes with real emotional weight.",
                        (4, 4, 5, 4, 4, 4, 9),
                    ),
                ],
            },
            {
                "title": "Acid Tape",
                "description": (
                    "Analog 303 basslines, blown-out cassette saturation, and "
                    "warehouse breakbeats pressed straight from underground sessions."
                ),
                "cat": "Music",
                "sub": "EDM",
                "poster": "music_acid_tape.jpg",
                "fallback": ("#18181B", "#D9F99D", "#F97316"),
                "created_at": now - timedelta(hours=3),
                "ratings": [
                    (
                        street_kocker,
                        "Dirty sub-bass groove that refuses to sit still. Built for late-night transit.",
                        (4, 4, 3, 4, 3, 3, 7),
                    ),
                    (
                        zine_critic,
                        "Raw tape grit elevates familiar rave motifs into something distinct.",
                        (3, 4, 4, 3, 4, 3, 8),
                    ),
                ],
            },
            {
                "title": "Alley Riot",
                "description": (
                    "Graffiti-splattered Saturday-morning chaos following a rebel "
                    "skate crew outsmarting corporate street sweepers."
                ),
                "cat": "Cartoon",
                "sub": "Action",
                "poster": "cartoon_alley_riot.jpg",
                "fallback": ("#1C1917", "#FACC15", "#EF4444"),
                "created_at": now - timedelta(hours=4),
                "ratings": [
                    (
                        street_kocker,
                        "Punchy zine energy and snappy slapstick timing, even if the plot stays light.",
                        (3, 3, 3, 3, 2, 2, 5),
                    ),
                    (
                        zine_critic,
                        "Playful background gags and vibrant ink outlines carry the whole run.",
                        (2, 3, 3, 3, 3, 2, 6),
                    ),
                ],
            },
        ]

        created_items: list[Item] = []
        for idx, spec in enumerate(flagship_specs):
            rel_path, rel_thumb = _load_seed_poster(
                spec["poster"], spec["fallback"]
            )
            photo = Photo(path=rel_path, thumbnail_path=rel_thumb)
            db.add(photo)
            db.flush()

            subcat = subcategory_map[(spec["cat"], spec["sub"])]
            item = Item(
                title=spec["title"],
                description=spec["description"],
                subcategory_id=subcat.id,
                photo_id=photo.id,
                created_by=street_kocker.id,
                created_at=spec["created_at"],
            )
            db.add(item)
            db.flush()
            created_items.append(item)

            for r_idx, (author, comment, scores) in enumerate(spec["ratings"]):
                idea, quality, emotion, structure, meaning, re_exp, impression = scores
                db.add(
                    Rating(
                        user_id=author.id,
                        item_id=item.id,
                        description=comment,
                        idea=idea,
                        quality=quality,
                        emotion=emotion,
                        structure=structure,
                        meaning=meaning,
                        re_experience=re_exp,
                        impression=impression,
                        result=calculate_result(
                            idea, quality, emotion, structure, meaning, re_exp, impression
                        ),
                        created_at=spec["created_at"] + timedelta(minutes=10 + r_idx * 5 + idx),
                    )
                )

        if created_items:
            db.add(Favorite(user_id=street_kocker.id, item_id=created_items[0].id))
            db.add(Favorite(user_id=street_kocker.id, item_id=created_items[1].id))

    db.commit()
