import calendar
from collections import defaultdict
from datetime import datetime, timezone
import math
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Category, Item, Subcategory
from app.models.progression import SeasonPick, SeasonTrophy, UserSeasonStats
from app.models.rating import Rating
from app.models.user import User
from app.services.media import resolve_media_url
from app.services.ranking import get_rank_icon

SEASON_ORDER = ("WINTER", "SPRING", "SUMMER", "AUTUMN")
VALID_SEASONS = set(SEASON_ORDER)

_YEAR_THEMES: dict[int, dict[str, tuple[str, str, dict[str, str]]]] = {
    2027: {
        "WINTER": (
            "Неоновый иней",
            "Ледяной монолит '27",
            {"primary": "#38BDF8", "secondary": "#0B1536", "accent": "#32E05B", "surface": "#E0F2FE"},
        ),
        "SPRING": (
            "Кислотный росток",
            "Прорыв весны '27",
            {"primary": "#32E05B", "secondary": "#0B1536", "accent": "#1646CE", "surface": "#DCFCE7"},
        ),
        "SUMMER": (
            "Бетонное солнце",
            "Солнечный штамп '27",
            {"primary": "#FACC15", "secondary": "#0B1536", "accent": "#FB923C", "surface": "#FEF9C3"},
        ),
        "AUTUMN": (
            "Медный зин",
            "Осенний пресс '27",
            {"primary": "#FB923C", "secondary": "#0B1536", "accent": "#FACC15", "surface": "#FFEDD5"},
        ),
    },
    2028: {
        "WINTER": (
            "Високосный хром",
            "Хромированный пик '28",
            {"primary": "#CBD5E1", "secondary": "#0B1536", "accent": "#38BDF8", "surface": "#F1F5F9"},
        ),
        "SPRING": (
            "Уличный пульс",
            "Зелёный маркер '28",
            {"primary": "#4ADE80", "secondary": "#0B1536", "accent": "#22D3EE", "surface": "#DCFCE7"},
        ),
        "SUMMER": (
            "Ультрамарин",
            "Жаркий кобальт '28",
            {"primary": "#1646CE", "secondary": "#0B1536", "accent": "#FACC15", "surface": "#E6EEFF"},
        ),
        "AUTUMN": (
            "Ржавая плёнка",
            "Октябрьский тираж '28",
            {"primary": "#D97706", "secondary": "#0B1536", "accent": "#FB923C", "surface": "#FEF3C7"},
        ),
    },
    2029: {
        "WINTER": (
            "Холодный трафарет",
            "Арктический срез '29",
            {"primary": "#60A5FA", "secondary": "#0B1536", "accent": "#CBD5E1", "surface": "#DBEAFE"},
        ),
        "SPRING": (
            "Свежий оттиск",
            "Весенний тир '29",
            {"primary": "#34D399", "secondary": "#0B1536", "accent": "#32E05B", "surface": "#D1FAE5"},
        ),
        "SUMMER": (
            "Двойная экспозиция",
            "Летний триумф '29",
            {"primary": "#FBBF24", "secondary": "#0B1536", "accent": "#1646CE", "surface": "#FEF3C7"},
        ),
        "AUTUMN": (
            "Ночная смена",
            "Индиго-штамп '29",
            {"primary": "#818CF8", "secondary": "#0B1536", "accent": "#FB923C", "surface": "#E0E7FF"},
        ),
    },
    2030: {
        "WINTER": (
            "Нулевой меридиан",
            "Кристалл декады '30",
            {"primary": "#22D3EE", "secondary": "#0B1536", "accent": "#FACC15", "surface": "#CFFAFE"},
        ),
        "SPRING": (
            "Цифровой граффити-залп",
            "Лаймовый залп '30",
            {"primary": "#32E05B", "secondary": "#0B1536", "accent": "#A3E635", "surface": "#ECFCCB"},
        ),
        "SUMMER": (
            "Асфальтовый мираж",
            "Золотой кубок '30",
            {"primary": "#F59E0B", "secondary": "#0B1536", "accent": "#38BDF8", "surface": "#FEF3C7"},
        ),
        "AUTUMN": (
            "Тёмная бумага",
            "Осенняя печать '30",
            {"primary": "#94A3B8", "secondary": "#0B1536", "accent": "#F97316", "surface": "#F1F5F9"},
        ),
    },
    2031: {
        "WINTER": (
            "Полярный глянец",
            "Ледокол вкуса '31",
            {"primary": "#7DD3FC", "secondary": "#0B1536", "accent": "#1646CE", "surface": "#E0F2FE"},
        ),
        "SPRING": (
            "Неоновый переулок",
            "Искра мая '31",
            {"primary": "#10B981", "secondary": "#0B1536", "accent": "#FACC15", "surface": "#D1FAE5"},
        ),
        "SUMMER": (
            "Солнечный растр",
            "Знойный приз '31",
            {"primary": "#FB7185", "secondary": "#0B1536", "accent": "#FACC15", "surface": "#FFE4E6"},
        ),
        "AUTUMN": (
            "Сухой лист",
            "Бронзовый зин '31",
            {"primary": "#EA580C", "secondary": "#0B1536", "accent": "#CBD5E1", "surface": "#FFEDD5"},
        ),
    },
    2032: {
        "WINTER": (
            "Призма финала",
            "Бриллиантовый пик '32",
            {"primary": "#38BDF8", "secondary": "#0B1536", "accent": "#FACC15", "surface": "#E0F2FE"},
        ),
        "SPRING": (
            "Высокое напряжение",
            "Импульс весны '32",
            {"primary": "#32E05B", "secondary": "#0B1536", "accent": "#38BDF8", "surface": "#DCFCE7"},
        ),
        "SUMMER": (
            "Зенит пятой волны",
            "Абсолют лета '32",
            {"primary": "#FACC15", "secondary": "#0B1536", "accent": "#1646CE", "surface": "#FEF9C3"},
        ),
        "AUTUMN": (
            "Пятилетний архив",
            "Финальный слиток '32",
            {"primary": "#C084FC", "secondary": "#0B1536", "accent": "#32E05B", "surface": "#F3E8FF"},
        ),
    },
}

_SEASON_RU_NAMES = {
    "WINTER": "Зима",
    "SPRING": "Весна",
    "SUMMER": "Лето",
    "AUTUMN": "Осень",
}


def ensure_utc(dt: datetime | None = None) -> datetime:
    """Normalize a naive or timezone-aware datetime to UTC."""
    ref = dt or datetime.now(timezone.utc)
    if ref.tzinfo is None:
        return ref.replace(tzinfo=timezone.utc)
    return ref.astimezone(timezone.utc)


def parse_season_code(season_code: str) -> tuple[str, int]:
    """Parse and validate a season code like `WINTER_2027` -> `('WINTER', 2027)`."""
    cleaned = (season_code or "").strip().upper()
    parts = cleaned.split("_")
    if len(parts) != 2 or parts[0] not in VALID_SEASONS:
        raise ValueError(f"Invalid season_code: {season_code}")
    try:
        year = int(parts[1])
    except ValueError as exc:
        raise ValueError(f"Invalid season year in {season_code}") from exc
    if year < 2020 or year > 2100:
        raise ValueError(f"Season year out of range: {year}")
    return parts[0], year


def get_season_bounds(season_code: str) -> tuple[datetime, datetime]:
    """Return `[start_utc, exclusive_end_utc)` boundaries for a season."""
    season_name, year = parse_season_code(season_code)
    if season_name == "WINTER":
        start = datetime(year - 1, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(year, 3, 1, 0, 0, 0, tzinfo=timezone.utc)
    elif season_name == "SPRING":
        start = datetime(year, 3, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(year, 6, 1, 0, 0, 0, tzinfo=timezone.utc)
    elif season_name == "SUMMER":
        start = datetime(year, 6, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(year, 9, 1, 0, 0, 0, tzinfo=timezone.utc)
    else:  # AUTUMN
        start = datetime(year, 9, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(year, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
    return start, end


def _period_ru_for_season(season_name: str, year: int) -> str:
    if season_name == "WINTER":
        feb_days = calendar.monthrange(year, 2)[1]
        return f"1 дек {year - 1} — {feb_days} фев {year}"
    if season_name == "SPRING":
        return f"1 мар — 31 май {year}"
    if season_name == "SUMMER":
        return f"1 июн — 31 авг {year}"
    return f"1 сен — 30 ноя {year}"


def get_season_meta(season_code: str, now: datetime | None = None) -> dict[str, Any]:
    """Build full metadata dictionary for any valid season code."""
    season_name, year = parse_season_code(season_code)
    canonical_code = f"{season_name}_{year}"
    label = f"{season_name} '{str(year)[-2:]}"
    start, end = get_season_bounds(canonical_code)

    ref_now = ensure_utc(now)

    if ref_now < start:
        status_val = "upcoming"
    elif ref_now >= end:
        status_val = "past"
    else:
        status_val = "current"

    theme_entry = _YEAR_THEMES.get(year, {}).get(season_name)
    if theme_entry is not None:
        theme_name_ru, trophy_name_ru, palette = theme_entry
    else:
        theme_name_ru = f"{_SEASON_RU_NAMES[season_name]} {year}"
        trophy_name_ru = f"Трофей {_SEASON_RU_NAMES[season_name].lower()} '{str(year)[-2:]}"
        palette = {
            "primary": "#32E05B",
            "secondary": "#0B1536",
            "accent": "#1646CE",
            "surface": "#F3F6FF",
        }

    days_remaining = max(0, math.ceil((end - ref_now).total_seconds() / 86400)) if status_val == "current" else 0

    return {
        "season_code": canonical_code,
        "year": year,
        "season_name": season_name,
        "season_name_ru": _SEASON_RU_NAMES[season_name],
        "label": label,
        "period_ru": _period_ru_for_season(season_name, year),
        "theme_name_ru": theme_name_ru,
        "trophy_name_ru": trophy_name_ru,
        "sticker_name_ru": f"#1 {label}",
        "palette": palette,
        "starts_at": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ends_at": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "is_current": status_val == "current",
        "is_past": status_val == "past",
        "status": status_val,
        "days_remaining": days_remaining,
    }


def get_season_info_for_date(dt: datetime | None = None) -> dict[str, Any]:
    """Resolve the active season metadata for a given UTC datetime."""
    ref_utc = ensure_utc(dt)
    month = ref_utc.month
    year = ref_utc.year

    if month == 12:
        season_name = "WINTER"
        season_year = year + 1
    elif month in (1, 2):
        season_name = "WINTER"
        season_year = year
    elif month in (3, 4, 5):
        season_name = "SPRING"
        season_year = year
    elif month in (6, 7, 8):
        season_name = "SUMMER"
        season_year = year
    else:
        season_name = "AUTUMN"
        season_year = year

    return get_season_meta(f"{season_name}_{season_year}", now=ref_utc)


def get_current_season_info() -> dict[str, Any]:
    """Return metadata for the current active season."""
    return get_season_info_for_date(datetime.now(timezone.utc))


def get_5year_season_catalog(now: datetime | None = None) -> list[dict[str, Any]]:
    """Return full internal catalog of 24 unique seasons with trophies and stickers."""
    ref_now = ensure_utc(now)
    catalog: list[dict[str, Any]] = []
    for year in range(2027, 2033):
        for season_name in SEASON_ORDER:
            catalog.append(get_season_meta(f"{season_name}_{year}", now=ref_now))
    return catalog


def get_visible_season_catalog(
    now: datetime | None = None,
    include_future: bool = False,
) -> list[dict[str, Any]]:
    """Return visible seasons: current and past ordered newest-first (or full if include_future=True)."""
    ref_now = ensure_utc(now)
    full_catalog = get_5year_season_catalog(now=ref_now)
    if include_future:
        return full_catalog

    visible = [
        entry for entry in full_catalog if entry["is_current"] or entry["is_past"]
    ]
    visible.reverse()

    current = get_season_info_for_date(ref_now)
    if not any(entry["season_code"] == current["season_code"] for entry in visible):
        visible.insert(0, current)

    return visible


def calculate_season_category_score(
    item_avg: float,
    item_votes: int,
    category_avg: float,
    min_votes: int = 3,
) -> float:
    """Compute Bayesian weighted season score `(v*R + m*C)/(v+m)`."""
    denom = item_votes + min_votes
    if denom <= 0:
        return 0.0
    score = (item_votes * item_avg + min_votes * category_avg) / denom
    return round(score, 2)


def get_season_leaderboard(
    db: Session, season_code: str, limit: int = 50
) -> list[dict[str, Any]]:
    """Fetch season leaderboard sorted by `season_kxp DESC`, `quality_reviews_count DESC`."""
    canonical = f"{parse_season_code(season_code)[0]}_{parse_season_code(season_code)[1]}"
    from app.services.progression import get_user_rank_info

    rows = db.scalars(
        select(UserSeasonStats)
        .join(User, UserSeasonStats.user_id == User.id)
        .where(
            UserSeasonStats.season_code == canonical,
            User.is_shadowbanned.is_(False),
            (UserSeasonStats.season_kxp > 0) | (UserSeasonStats.ratings_count > 0),
        )
        .options(joinedload(UserSeasonStats.user))
        .order_by(
            UserSeasonStats.season_kxp.desc(),
            UserSeasonStats.quality_reviews_count.desc(),
            UserSeasonStats.ratings_count.desc(),
            UserSeasonStats.updated_at.asc(),
        )
        .limit(limit)
    ).unique().all()

    entries: list[dict[str, Any]] = []
    for pos, row in enumerate(rows, start=1):
        u = row.user
        if u is None:
            continue
        entries.append(
            {
                "rank_position": pos,
                "user_id": u.id,
                "username": u.username,
                "avatar_url": u.avatar_url,
                "avatar_frame": u.avatar_frame,
                "equipped_title": u.equipped_title,
                "total_kxp": int(u.total_kxp or 0),
                "user_rank": get_user_rank_info(int(u.total_kxp or 0)),
                "season_kxp": int(row.season_kxp or 0),
                "ratings_count": int(row.ratings_count or 0),
                "quality_reviews_count": int(row.quality_reviews_count or 0),
            }
        )
    return entries


def _compute_live_season_picks(
    db: Session, season_code: str, min_votes: int = 3
) -> list[dict[str, Any]]:
    """Compute live category winners for a season using Bayesian rating aggregation."""
    meta = get_season_meta(season_code)
    canonical = meta["season_code"]
    start, end = get_season_bounds(canonical)

    ratings = db.scalars(
        select(Rating)
        .join(User, Rating.user_id == User.id)
        .join(Item, Rating.item_id == Item.id)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .join(Category, Subcategory.category_id == Category.id)
        .where(
            Rating.created_at >= start,
            Rating.created_at < end,
            Rating.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
            Item.is_hidden.is_(False),
            Category.status == "approved",
            Category.is_hidden.is_(False),
        )
        .options(
            joinedload(Rating.item).joinedload(Item.photo),
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category),
        )
    ).unique().all()

    if not ratings:
        return []

    cat_scores: dict[str, list[float]] = defaultdict(list)
    item_buckets: dict[str, dict[str, list[Rating]]] = defaultdict(lambda: defaultdict(list))
    item_refs: dict[str, Item] = {}
    cat_names: dict[str, str] = {}

    for r in ratings:
        if r.item is None or r.item.subcategory is None or r.item.subcategory.category is None:
            continue
        cat = r.item.subcategory.category
        cat_names[cat.id] = cat.name
        item_refs[r.item.id] = r.item
        cat_scores[cat.id].append(float(r.result))
        item_buckets[cat.id][r.item.id].append(r)

    picks: list[dict[str, Any]] = []
    for cat_id, items_map in item_buckets.items():
        all_cat_vals = cat_scores[cat_id]
        category_avg = sum(all_cat_vals) / len(all_cat_vals)
        candidates: list[dict[str, Any]] = []
        for item_id, item_ratings in items_map.items():
            votes = len(item_ratings)
            if votes < min_votes:
                continue
            item_avg = round(sum(float(x.result) for x in item_ratings) / votes, 2)
            season_score = calculate_season_category_score(
                item_avg=item_avg,
                item_votes=votes,
                category_avg=category_avg,
                min_votes=min_votes,
            )
            it = item_refs[item_id]
            candidates.append(
                {
                    "season_code": canonical,
                    "category_id": cat_id,
                    "category_name": cat_names[cat_id],
                    "item_id": item_id,
                    "item_title": it.title,
                    "subcategory_id": it.subcategory_id,
                    "subcategory_name": it.subcategory.name if it.subcategory else None,
                    "thumbnail_url": resolve_media_url(it.photo.thumbnail_path) if it.photo else None,
                    "season_score": season_score,
                    "avg_score": item_avg,
                    "votes_count": votes,
                    "rank": get_rank_icon(item_avg),
                    "badge_label": f"#1 {meta['label']}",
                    "is_finalized": False,
                }
            )
        if candidates:
            candidates.sort(
                key=lambda c: (c["season_score"], c["votes_count"], c["avg_score"]),
                reverse=True,
            )
            picks.append(candidates[0])

    picks.sort(key=lambda p: (p["season_score"], p["votes_count"]), reverse=True)
    return picks


def get_season_picks(db: Session, season_code: str) -> list[dict[str, Any]]:
    """Return persisted SeasonPick records if finalized, otherwise live category picks."""
    meta = get_season_meta(season_code)
    canonical = meta["season_code"]

    persisted = db.scalars(
        select(SeasonPick)
        .where(SeasonPick.season_code == canonical)
        .options(
            joinedload(SeasonPick.category),
            joinedload(SeasonPick.item).joinedload(Item.photo),
            joinedload(SeasonPick.item).joinedload(Item.subcategory),
        )
        .order_by(SeasonPick.season_score.desc())
    ).unique().all()

    if persisted:
        return [
            {
                "season_code": p.season_code,
                "category_id": p.category_id,
                "category_name": p.category.name if p.category else None,
                "item_id": p.item_id,
                "item_title": p.item.title if p.item else None,
                "subcategory_id": p.item.subcategory_id if p.item else None,
                "subcategory_name": (
                    p.item.subcategory.name if p.item and p.item.subcategory else None
                ),
                "thumbnail_url": (
                    resolve_media_url(p.item.photo.thumbnail_path)
                    if p.item and p.item.photo
                    else None
                ),
                "season_score": round(float(p.season_score), 2),
                "avg_score": round(float(p.avg_score), 2),
                "votes_count": int(p.votes_count),
                "rank": get_rank_icon(float(p.avg_score)),
                "badge_label": p.badge_label,
                "is_finalized": True,
                "awarded_at": ensure_utc(p.awarded_at) if p.awarded_at else None,
            }
            for p in persisted
        ]

    return _compute_live_season_picks(db, canonical, min_votes=3)


def finalize_season(db: Session, season_code: str) -> dict[str, Any]:
    """Finalize a season: award seasonal trophies to top critics and lock category picks."""
    meta = get_season_meta(season_code)
    canonical = meta["season_code"]
    season_name = meta["season_name"]
    year = meta["year"]
    label = meta["label"]

    stats_rows = db.scalars(
        select(UserSeasonStats)
        .join(User, UserSeasonStats.user_id == User.id)
        .where(
            UserSeasonStats.season_code == canonical,
            User.is_shadowbanned.is_(False),
            (UserSeasonStats.season_kxp > 0) | (UserSeasonStats.ratings_count > 0),
        )
        .options(joinedload(UserSeasonStats.user))
        .order_by(
            UserSeasonStats.season_kxp.desc(),
            UserSeasonStats.quality_reviews_count.desc(),
            UserSeasonStats.ratings_count.desc(),
            UserSeasonStats.updated_at.asc(),
        )
    ).unique().all()

    total_participants = len(stats_rows)
    top20_cutoff = max(1, math.ceil(total_participants * 0.20)) if total_participants else 0

    existing_trophies = {
        (t.user_id, t.tier)
        for t in db.scalars(
            select(SeasonTrophy).where(SeasonTrophy.season_code == canonical)
        ).all()
    }

    trophies_awarded: list[dict[str, Any]] = []
    users_to_sync: list[User] = []

    for idx, row in enumerate(stats_rows, start=1):
        tiers_for_user: list[str] = []
        # 3D-кубки выдаются только 1, 2 и 3 месту
        if idx == 1:
            tiers_for_user.append("SEASON_CHAMPION")
        elif idx == 2:
            tiers_for_user.append("TOP_2")
        elif idx == 3:
            tiers_for_user.append("TOP_3")

        # Сезонный стикер выдаётся вошедшим в Топ-20% ладдера
        if idx <= top20_cutoff:
            tiers_for_user.append("TOP_20_STICKER")

        for tier in tiers_for_user:
            if (row.user_id, tier) in existing_trophies:
                continue
            trophy = SeasonTrophy(
                user_id=row.user_id,
                season_code=canonical,
                year=year,
                season_name=season_name,
                tier=tier,
                rank_position=idx,
                season_kxp=int(row.season_kxp or 0),
                ratings_count=int(row.ratings_count or 0),
            )
            db.add(trophy)
            existing_trophies.add((row.user_id, tier))
            trophies_awarded.append(
                {
                    "user_id": row.user_id,
                    "username": row.user.username if row.user else None,
                    "tier": tier,
                    "rank_position": idx,
                    "season_kxp": int(row.season_kxp or 0),
                    "ratings_count": int(row.ratings_count or 0),
                }
            )
            if row.user is not None:
                users_to_sync.append(row.user)

    db.flush()

    existing_pick_cats = set(
        db.scalars(
            select(SeasonPick.category_id).where(SeasonPick.season_code == canonical)
        ).all()
    )
    live_picks = _compute_live_season_picks(db, canonical, min_votes=3)
    picks_awarded = 0
    for pick in live_picks:
        if pick["category_id"] in existing_pick_cats:
            continue
        db.add(
            SeasonPick(
                season_code=canonical,
                year=year,
                season_name=season_name,
                category_id=pick["category_id"],
                item_id=pick["item_id"],
                season_score=pick["season_score"],
                avg_score=pick["avg_score"],
                votes_count=pick["votes_count"],
                badge_label=f"#1 {label}",
            )
        )
        existing_pick_cats.add(pick["category_id"])
        picks_awarded += 1

    db.flush()

    if users_to_sync:
        from app.services.achievements import sync_user_achievements

        seen_uid: set[str] = set()
        for u in users_to_sync:
            if u.id not in seen_uid:
                seen_uid.add(u.id)
                sync_user_achievements(db, u)

    db.commit()

    return {
        "season_code": canonical,
        "label": label,
        "trophies_awarded": len(trophies_awarded),
        "picks_awarded": picks_awarded,
        "trophies": trophies_awarded,
        "picks": get_season_picks(db, canonical),
    }
