from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.catalog import Category, Item, Subcategory
from app.models.progression import KxpLedger, SeasonTrophy, UserSeasonStats
from app.models.rating import Rating
from app.models.user import User
from app.services.seasons import (
    ensure_utc,
    get_current_season_info,
    get_season_meta,
    parse_season_code,
)

USER_RANKS: tuple[dict[str, Any], ...] = (
    {
        "key": "ROOKIE",
        "level": 1,
        "min_kxp": 0,
        "title": "Rookie",
        "title_ru": "Новичок",
        "perks": [
            "Базовый профиль и доступ к оценкам",
            "Участие в сезонном рейтинге",
        ],
    },
    {
        "key": "SCOUT",
        "level": 2,
        "min_kxp": 250,
        "title": "Scout",
        "title_ru": "Скаут",
        "perks": [
            "Статус разведчика каталога",
            "Отслеживание серий активности",
        ],
    },
    {
        "key": "DIGGER",
        "level": 3,
        "min_kxp": 1000,
        "title": "Digger",
        "title_ru": "Диггер",
        "perks": [
            "Углублённая статистика профиля",
            "Витрина значков в шапке профиля",
        ],
    },
    {
        "key": "CRITIC",
        "level": 4,
        "min_kxp": 3000,
        "title": "Critic",
        "title_ru": "Критик",
        "perks": [
            "Признанный статус рецензента",
            "Витрина сезонных трофеев",
        ],
    },
    {
        "key": "TASTEMAKER",
        "level": 5,
        "min_kxp": 8000,
        "title": "Tastemaker",
        "title_ru": "Тейстмейкер",
        "perks": [
            "Редкие рамки и баннеры профиля",
            "Влияние в сезонных подборках",
        ],
    },
    {
        "key": "KOCKER LEGEND",
        "level": 6,
        "min_kxp": 20000,
        "title": "Kocker Legend",
        "title_ru": "Легенда Kockers",
        "perks": [
            "Высший титул площадки",
            "Легендарное оформление паспорта",
        ],
    },
)


def get_user_rank_info(total_kxp: int) -> dict[str, Any]:
    """Resolve current user rank tier, next threshold, progress %, and perks."""
    kxp = max(0, int(total_kxp or 0))
    current_idx = 0
    for idx, rank in enumerate(USER_RANKS):
        if kxp >= int(rank["min_kxp"]):
            current_idx = idx

    current = USER_RANKS[current_idx]
    if current_idx + 1 < len(USER_RANKS):
        next_rank = USER_RANKS[current_idx + 1]
        next_kxp: int | None = int(next_rank["min_kxp"])
        span = max(1, next_kxp - int(current["min_kxp"]))
        progress_pct = round(
            min(100.0, max(0.0, ((kxp - int(current["min_kxp"])) / span) * 100.0)),
            1,
        )
    else:
        next_kxp = None
        progress_pct = 100.0

    return {
        "key": current["key"],
        "level": current["level"],
        "title": current["title"],
        "title_ru": current["title_ru"],
        "kxp": kxp,
        "next_rank_kxp": next_kxp,
        "progress_pct": progress_pct,
        "perks": list(current["perks"]),
    }


def get_or_create_user_season_stats(
    db: Session,
    user_id: str,
    season_code: str | None = None,
) -> UserSeasonStats:
    """Fetch or create a flushed `UserSeasonStats` row for the given season."""
    if season_code is None:
        info = get_current_season_info()
        canonical = info["season_code"]
        season_name = info["season_name"]
        year = int(info["year"])
    else:
        season_name, year = parse_season_code(season_code)
        canonical = f"{season_name}_{year}"

    stats = db.scalar(
        select(UserSeasonStats).where(
            UserSeasonStats.user_id == user_id,
            UserSeasonStats.season_code == canonical,
        )
    )
    if stats is None:
        stats = UserSeasonStats(
            user_id=user_id,
            season_code=canonical,
            year=year,
            season_name=season_name,
            season_kxp=0,
            ratings_count=0,
            quality_reviews_count=0,
        )
        try:
            with db.begin_nested():
                db.add(stats)
                db.flush()
        except IntegrityError:
            stats = db.scalar(
                select(UserSeasonStats).where(
                    UserSeasonStats.user_id == user_id,
                    UserSeasonStats.season_code == canonical,
                )
            )
            if stats is None:
                raise
    return stats


def award_kxp(
    db: Session,
    user: User,
    action: str,
    base_amount: int,
    ref_type: str | None = None,
    ref_id: str | None = None,
    multiplier: float = 1.0,
    unique_ref: bool = True,
    season_code: str | None = None,
) -> int:
    """Award KXP to a user, write a `KxpLedger` row, and update seasonal + total KXP."""
    amount = max(0, int(round(base_amount * multiplier)))
    if amount <= 0:
        return 0

    if unique_ref:
        dup_stmt = select(KxpLedger.id).where(
            KxpLedger.user_id == user.id,
            KxpLedger.action == action,
            KxpLedger.ref_type.is_(None) if ref_type is None else KxpLedger.ref_type == ref_type,
            KxpLedger.ref_id.is_(None) if ref_id is None else KxpLedger.ref_id == ref_id,
        )
        if db.scalar(dup_stmt) is not None:
            return 0

    season_stats = get_or_create_user_season_stats(db, user.id, season_code=season_code)

    entry = KxpLedger(
        user_id=user.id,
        season_code=season_stats.season_code,
        action=action,
        amount=amount,
        multiplier=float(multiplier),
        ref_type=ref_type,
        ref_id=ref_id,
    )
    try:
        with db.begin_nested():
            db.add(entry)
            db.flush()
    except IntegrityError:
        return 0

    user.total_kxp = int(user.total_kxp or 0) + amount
    season_stats.season_kxp = int(season_stats.season_kxp or 0) + amount
    db.flush()
    return amount


def handle_rating_created(
    db: Session, user: User, item: Item, rating: Rating
) -> dict[str, Any]:
    """Process KXP, anti-spam uniform score check, streaks, and achievements on new rating."""
    criteria_vals = [
        v
        for v in (
            rating.quality,
            rating.emotion,
            rating.idea,
            rating.structure,
            rating.meaning,
            rating.re_experience,
        )
        if v is not None and int(v) > 0
    ]
    if len(criteria_vals) >= 2 and len(set(criteria_vals)) == 1:
        user.uniform_rating_streak = int(user.uniform_rating_streak or 0) + 1
    else:
        user.uniform_rating_streak = 0

    multiplier = 0.2 if user.uniform_rating_streak > 3 else 1.0
    season_stats = get_or_create_user_season_stats(db, user.id)
    season_stats.ratings_count = int(season_stats.ratings_count or 0) + 1

    earned_kxp = 0
    earned_kxp += award_kxp(
        db,
        user,
        action="rating",
        base_amount=25,
        ref_type="item",
        ref_id=item.id,
        multiplier=multiplier,
        unique_ref=True,
    )

    if len((rating.description or "").strip()) >= 40:
        rev_kxp = award_kxp(
            db,
            user,
            action="review_bonus",
            base_amount=15,
            ref_type="item",
            ref_id=item.id,
            multiplier=multiplier,
            unique_ref=True,
        )
        if rev_kxp > 0:
            season_stats.quality_reviews_count = (
                int(season_stats.quality_reviews_count or 0) + 1
            )
            earned_kxp += rev_kxp

    if item.created_by == user.id:
        other_rating = db.scalar(
            select(Rating.id)
            .where(Rating.item_id == item.id, Rating.id != rating.id)
            .limit(1)
        )
        if other_rating is None:
            earned_kxp += award_kxp(
                db,
                user,
                action="pioneer",
                base_amount=50,
                ref_type="item",
                ref_id=item.id,
                multiplier=1.0,
                unique_ref=True,
            )

    today_date = datetime.now(timezone.utc).date()
    today_str = today_date.isoformat()
    yesterday_str = (today_date - timedelta(days=1)).isoformat()
    if user.last_rating_date != today_str:
        if user.last_rating_date == yesterday_str:
            user.current_streak = int(user.current_streak or 0) + 1
        else:
            user.current_streak = 1
        user.last_rating_date = today_str
        if user.current_streak > int(user.longest_streak or 0):
            user.longest_streak = user.current_streak
        if user.current_streak > 0 and user.current_streak % 7 == 0:
            earned_kxp += award_kxp(
                db,
                user,
                action="streak_7",
                base_amount=100,
                ref_type="streak",
                ref_id=f"{today_str}:{user.current_streak}",
                multiplier=1.0,
                unique_ref=True,
            )

    db.flush()

    from app.services.achievements import sync_user_achievements

    sync_user_achievements(db, user)
    return {
        "earned_kxp": earned_kxp,
        "multiplier": multiplier,
        "current_streak": user.current_streak,
    }


def handle_rating_updated(
    db: Session, user: User, item: Item | None, rating: Rating
) -> None:
    """Grant delayed review bonus if edited review now meets the 40-char threshold."""
    item_id = item.id if item is not None else rating.item_id
    if len((rating.description or "").strip()) >= 40:
        rev_kxp = award_kxp(
            db,
            user,
            action="review_bonus",
            base_amount=15,
            ref_type="item",
            ref_id=item_id,
            multiplier=1.0,
            unique_ref=True,
        )
        if rev_kxp > 0:
            season_stats = get_or_create_user_season_stats(db, user.id)
            season_stats.quality_reviews_count = (
                int(season_stats.quality_reviews_count or 0) + 1
            )
            db.flush()

    from app.services.achievements import sync_user_achievements

    sync_user_achievements(db, user)


def handle_item_created(db: Session, item: Item) -> None:
    """Grant category creator bonus when category reaches >=3 items, and sync achievements."""
    subcat = item.subcategory or db.get(Subcategory, item.subcategory_id)
    if subcat is not None:
        category = subcat.category or db.get(Category, subcat.category_id)
        if category is not None and category.created_by:
            items_in_cat = (
                db.scalar(
                    select(func.count(Item.id))
                    .join(Subcategory, Item.subcategory_id == Subcategory.id)
                    .where(
                        Subcategory.category_id == category.id,
                        Item.is_hidden.is_(False),
                    )
                )
                or 0
            )
            if items_in_cat >= 3:
                cat_author = db.get(User, category.created_by)
                if cat_author is not None:
                    award_kxp(
                        db,
                        cat_author,
                        action="category_bonus",
                        base_amount=40,
                        ref_type="category",
                        ref_id=category.id,
                        multiplier=1.0,
                        unique_ref=True,
                    )

    if item.created_by:
        creator = db.get(User, item.created_by)
        if creator is not None:
            from app.services.achievements import sync_user_achievements

            sync_user_achievements(db, creator)


def handle_rating_reaction(
    db: Session, reactor_user_id: str, rating: Rating, value: int
) -> None:
    """Grant +10 KXP to review author when another user likes their review."""
    if value == 1 and reactor_user_id != rating.user_id:
        author = db.get(User, rating.user_id)
        if author is not None:
            award_kxp(
                db,
                author,
                action="reaction_received",
                base_amount=10,
                ref_type="reaction",
                ref_id=f"{rating.id}:{reactor_user_id}",
                multiplier=1.0,
                unique_ref=True,
            )
            from app.services.achievements import sync_user_achievements

            sync_user_achievements(db, author)


def _resolve_season_tier(
    rank_position: int | None, season_kxp: int
) -> str | None:
    if rank_position == 1:
        return "SEASON_CHAMPION"
    if rank_position == 2:
        return "TOP_2"
    if rank_position == 3:
        return "TOP_3"
    if rank_position is not None and 4 <= rank_position <= 20:
        return "TOP_20_STICKER"
    if season_kxp > 0:
        return "FINISHER"
    return None


def get_user_season_stats_summary(
    db: Session, user_id: str, season_code: str | None = None
) -> dict[str, Any]:
    """Return user's stats and leaderboard position for the current (or specified) season."""
    meta = get_season_meta(season_code) if season_code else get_current_season_info()
    canonical = meta["season_code"]

    stats = db.scalar(
        select(UserSeasonStats).where(
            UserSeasonStats.user_id == user_id,
            UserSeasonStats.season_code == canonical,
        )
    )
    if stats is None:
        return {
            "season_code": canonical,
            "label": meta["label"],
            "year": meta["year"],
            "season_name": meta["season_name"],
            "season_kxp": 0,
            "ratings_count": 0,
            "quality_reviews_count": 0,
            "rank_position": None,
            "tier": None,
        }

    higher_count = (
        db.scalar(
            select(func.count(UserSeasonStats.id))
            .join(User, UserSeasonStats.user_id == User.id)
            .where(
                UserSeasonStats.season_code == canonical,
                User.is_shadowbanned.is_(False),
                UserSeasonStats.season_kxp > stats.season_kxp,
            )
        )
        or 0
    )
    rank_pos = (
        int(higher_count) + 1
        if (stats.season_kxp > 0 or stats.ratings_count > 0)
        else None
    )
    season_kxp = int(stats.season_kxp or 0)

    return {
        "season_code": canonical,
        "label": meta["label"],
        "year": stats.year,
        "season_name": stats.season_name,
        "season_kxp": season_kxp,
        "ratings_count": int(stats.ratings_count or 0),
        "quality_reviews_count": int(stats.quality_reviews_count or 0),
        "rank_position": rank_pos,
        "tier": _resolve_season_tier(rank_pos, season_kxp),
    }


def get_user_trophies_list(db: Session, user_id: str) -> list[dict[str, Any]]:
    """Return all earned seasonal trophies for a user ordered newest first."""
    trophies = db.scalars(
        select(SeasonTrophy)
        .where(SeasonTrophy.user_id == user_id)
        .order_by(SeasonTrophy.year.desc(), SeasonTrophy.awarded_at.desc())
    ).all()
    result: list[dict[str, Any]] = []
    for t in trophies:
        meta = get_season_meta(t.season_code)
        result.append(
            {
                "id": t.id,
                "season_code": t.season_code,
                "year": t.year,
                "season_name": t.season_name,
                "label": meta["label"],
                "trophy_name_ru": meta["trophy_name_ru"],
                "tier": t.tier,
                "reward_kind": "trophy" if t.tier in ("SEASON_CHAMPION", "TOP_2", "TOP_3") else "sticker",
                "rank_position": t.rank_position,
                "season_kxp": int(t.season_kxp or 0),
                "ratings_count": int(t.ratings_count or 0),
                "awarded_at": ensure_utc(t.awarded_at) if t.awarded_at else None,
            }
        )
    return result
