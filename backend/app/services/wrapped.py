from collections import Counter, defaultdict
from datetime import datetime, timezone
from statistics import median
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Category, Item, Subcategory
from app.models.progression import KxpLedger, UserSeasonStats
from app.models.rating import Rating
from app.models.social import Follow, RatingComment, RatingReaction
from app.models.user import User
from app.services.achievements import sync_user_achievements, unlock_special_achievement
from app.services.analytics import ATTR_KEYS, calculate_taste_compatibility
from app.services.media import resolve_media_url
from app.services.progression import get_user_rank_info, get_user_trophies_list
from app.services.ranking import get_rank_icon
from app.services.seasons import SEASON_ORDER, get_season_bounds, get_season_meta

FIRST_WRAPPED_YEAR = 2027

_MONTH_LABELS_RU = (
    "Январь",
    "Февраль",
    "Март",
    "Апрель",
    "Май",
    "Июнь",
    "Июль",
    "Август",
    "Сентябрь",
    "Октябрь",
    "Ноябрь",
    "Декабрь",
)

_ARCHETYPES: dict[str, dict[str, str]] = {
    "PIONEER_SCOUT": {
        "key": "PIONEER_SCOUT",
        "title_ru": "Первооткрыватель",
        "title_en": "Pioneer Scout",
        "tagline_ru": "Находишь свежие объекты первым и задаёшь тон оценкам",
        "tagline_en": "Spotted fresh drops first and set the initial tone",
        "badge_color": "#38BDF8",
    },
    "PENALTY_EXECUTIONER": {
        "key": "PENALTY_EXECUTIONER",
        "title_ru": "Палач штрафов",
        "title_en": "Penalty Executioner",
        "tagline_ru": "Не прощаешь провалы и режешь баллы по штрафам v2.3",
        "tagline_en": "Unforgiving on flaws and ruthless with v2.3 penalties",
        "badge_color": "#EF4444",
    },
    "DIRT_BUTCHER": {
        "key": "DIRT_BUTCHER",
        "title_ru": "Мясник Dirt",
        "title_en": "Dirt Butcher",
        "tagline_ru": "Выносишь суровые вердикты и не даёшь проходняку пощады",
        "tagline_en": "Harsh judge who sends weak releases straight to Dirt",
        "badge_color": "#8D5E38",
    },
    "HYPE_AMBASSADOR": {
        "key": "HYPE_AMBASSADOR",
        "title_ru": "Посол хайпа",
        "title_en": "Hype Ambassador",
        "tagline_ru": "Щедро выдаёшь Platinum и Diamond главным релизам года",
        "tagline_en": "Generous champion of Platinum and Diamond standouts",
        "badge_color": "#32E05B",
    },
    "GOLD_HUNTER": {
        "key": "GOLD_HUNTER",
        "title_ru": "Охотник за золотом",
        "title_en": "Gold Hunter",
        "tagline_ru": "Точно ловишь крепкие релизы и держишь планку выше среднего",
        "tagline_en": "Consistent eye for solid Gold and Platinum craft",
        "badge_color": "#FACC15",
    },
    "COLD_ANALYST": {
        "key": "COLD_ANALYST",
        "title_ru": "Холодный аналитик",
        "title_en": "Cold Analyst",
        "tagline_ru": "Взвешиваешь все 7 критериев ровно и без лишнего шума",
        "tagline_en": "Balanced, methodical scoring across all 7 criteria",
        "badge_color": "#94A3B8",
    },
}


def _ensure_utc(dt: datetime | None) -> datetime:
    ref = dt or datetime.now(timezone.utc)
    if ref.tzinfo is None:
        return ref.replace(tzinfo=timezone.utc)
    return ref.astimezone(timezone.utc)


def get_wrapped_archetype(
    *,
    ratings_count: int,
    avg_score: float,
    tier_distribution: dict[str, int],
    penalties_count: int,
    pioneer_count: int,
) -> dict[str, Any]:
    """Classify user's yearly reviewing style into one of 6 archetypes."""
    if ratings_count <= 0:
        return dict(_ARCHETYPES["COLD_ANALYST"])

    pioneer_share = pioneer_count / ratings_count
    penalty_share = penalties_count / ratings_count
    dirt_share = tier_distribution.get("dirt", 0) / ratings_count
    high_tier_share = (
        tier_distribution.get("diamond", 0) + tier_distribution.get("platinum", 0)
    ) / ratings_count
    gold_share = (
        tier_distribution.get("gold", 0) + tier_distribution.get("platinum", 0)
    ) / ratings_count

    if pioneer_count >= 3 or (ratings_count >= 2 and pioneer_share >= 0.4):
        key = "PIONEER_SCOUT"
    elif penalties_count >= 3 or (ratings_count >= 2 and penalty_share >= 0.3):
        key = "PENALTY_EXECUTIONER"
    elif dirt_share >= 0.35 or (ratings_count >= 3 and avg_score < 10.5):
        key = "DIRT_BUTCHER"
    elif high_tier_share >= 0.55 or (ratings_count >= 3 and avg_score >= 19.5):
        key = "HYPE_AMBASSADOR"
    elif gold_share >= 0.45 or (ratings_count >= 3 and 15.5 <= avg_score < 19.5):
        key = "GOLD_HUNTER"
    else:
        key = "COLD_ANALYST"

    return dict(_ARCHETYPES[key])


def get_wrapped_status(
    db: Session, user: User, now: datetime | None = None
) -> dict[str, Any]:
    """Return global Yearly Wrapped availability status (unlocked starting Dec 2027)."""
    ref_now = _ensure_utc(now)
    first_unlock = datetime(FIRST_WRAPPED_YEAR, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
    is_unlocked = ref_now >= first_unlock

    available_years = [
        y
        for y in range(FIRST_WRAPPED_YEAR, max(FIRST_WRAPPED_YEAR, ref_now.year) + 1)
        if ref_now >= datetime(y, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
    ]

    if ref_now.year < FIRST_WRAPPED_YEAR:
        next_unlock_year = FIRST_WRAPPED_YEAR
    elif ref_now < datetime(ref_now.year, 12, 1, 0, 0, 0, tzinfo=timezone.utc):
        next_unlock_year = ref_now.year
    else:
        next_unlock_year = ref_now.year + 1

    year_start = datetime(ref_now.year, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    year_end = datetime(ref_now.year + 1, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    current_year_ratings = (
        db.scalar(
            select(func.count(Rating.id)).where(
                Rating.user_id == user.id,
                Rating.is_hidden.is_(False),
                Rating.created_at >= year_start,
                Rating.created_at < year_end,
            )
        )
        or 0
    )

    return {
        "first_year": FIRST_WRAPPED_YEAR,
        "unlock_date": "2027-12-01T00:00:00Z",
        "is_unlocked": is_unlocked,
        "available_years": available_years,
        "current_year_ratings": int(current_year_ratings),
        "next_unlock_year": next_unlock_year,
    }


def _item_brief_from_rating(r: Rating) -> dict[str, Any]:
    it = r.item
    subcat = it.subcategory if it else None
    cat = subcat.category if subcat else None
    text = (r.description or "").strip()
    excerpt = (text[:157] + "…") if len(text) > 160 else (text or None)
    return {
        "rating_id": r.id,
        "item_id": r.item_id,
        "title": it.title if it else "Без названия",
        "category_name": cat.name if cat else None,
        "subcategory_name": subcat.name if subcat else None,
        "thumbnail_url": resolve_media_url(it.photo.thumbnail_path)
        if it and it.photo
        else None,
        "score": round(float(r.result), 2),
        "raw_score": round(float(getattr(r, "raw_result", 0.0) or float(r.result)), 2),
        "penalty": round(float(getattr(r, "penalty", 0.0) or 0.0), 2),
        "rank": get_rank_icon(float(r.result)),
        "review_excerpt": excerpt,
        "rated_at": _ensure_utc(r.created_at).isoformat() if r.created_at else None,
    }


def build_yearly_wrapped(
    db: Session,
    user: User,
    year: int,
    preview: bool = False,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Assemble the 12-screen Kockers Yearly Wrapped payload for `year`."""
    if year < FIRST_WRAPPED_YEAR or year > 2100:
        raise ValueError("Итоги года Kockers Wrapped доступны начиная с 2027 года.")

    ref_now = _ensure_utc(now)
    unlock_dt = datetime(year, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
    effective_preview = bool(preview) and getattr(user, "role", None) == "admin"
    if ref_now < unlock_dt and not effective_preview:
        return {
            "locked": True,
            "year": year,
            "unlock_date": unlock_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "is_preview": False,
            "message": f"Итоги года откроются 1 декабря {year} года.",
        }

    # Mark achievement unlocked on any non-locked Wrapped view
    if unlock_special_achievement(db, user, "year_wrapped_viewer"):
        db.commit()
    achievements_list = sync_user_achievements(db, user)
    db.commit()

    year_start = datetime(year, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    year_end = datetime(year + 1, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

    def _load_ratings(only_year: bool) -> list[Rating]:
        stmt = (
            select(Rating)
            .where(Rating.user_id == user.id, Rating.is_hidden.is_(False))
            .options(
                joinedload(Rating.item).joinedload(Item.photo),
                joinedload(Rating.item)
                .joinedload(Item.subcategory)
                .joinedload(Subcategory.category),
            )
            .order_by(Rating.created_at.desc())
        )
        if only_year:
            stmt = stmt.where(Rating.created_at >= year_start, Rating.created_at < year_end)
        return list(db.scalars(stmt).unique().all())

    ratings = _load_ratings(only_year=True)
    used_all_time_fallback = False
    if not ratings and effective_preview:
        ratings = _load_ratings(only_year=False)
        used_all_time_fallback = bool(ratings)

    ratings_count = len(ratings)

    # ------------------------------------------------------------------
    # Screen 1: Scale
    # ------------------------------------------------------------------
    reviews_count = sum(1 for r in ratings if r.description and r.description.strip())
    quality_reviews_count = sum(
        1 for r in ratings if len((r.description or "").strip()) >= 40
    )
    total_words_written = sum(
        len((r.description or "").split()) for r in ratings if r.description
    )
    active_days_set = {
        _ensure_utc(r.created_at).date().isoformat()
        for r in ratings
        if r.created_at is not None
    }
    if used_all_time_fallback:
        items_created_count = (
            db.scalar(
                select(func.count(Item.id)).where(
                    Item.created_by == user.id, Item.is_hidden.is_(False)
                )
            )
            or 0
        )
        kxp_earned = int(user.total_kxp or 0)
    else:
        items_created_count = (
            db.scalar(
                select(func.count(Item.id)).where(
                    Item.created_by == user.id,
                    Item.is_hidden.is_(False),
                    Item.created_at >= year_start,
                    Item.created_at < year_end,
                )
            )
            or 0
        )
        kxp_earned = (
            db.scalar(
                select(func.coalesce(func.sum(KxpLedger.amount), 0)).where(
                    KxpLedger.user_id == user.id,
                    KxpLedger.created_at >= year_start,
                    KxpLedger.created_at < year_end,
                )
            )
            or 0
        )

    scores = [float(r.result) for r in ratings]
    avg_score = round(sum(scores) / ratings_count, 2) if ratings_count else 0.0

    screen_1_scale = {
        "ratings_count": ratings_count,
        "reviews_count": reviews_count,
        "quality_reviews_count": quality_reviews_count,
        "items_created_count": int(items_created_count),
        "total_words_written": int(total_words_written),
        "total_kxp_earned": int(kxp_earned),
        "avg_score": avg_score,
        "active_days": len(active_days_set),
    }

    # ------------------------------------------------------------------
    # Screen 2: Vibe & Categories
    # ------------------------------------------------------------------
    cat_buckets: dict[str, dict[str, Any]] = {}
    subcat_buckets: dict[str, dict[str, Any]] = {}
    for r in ratings:
        if r.item is None or r.item.subcategory is None:
            continue
        subcat = r.item.subcategory
        cat = subcat.category
        if cat is not None:
            b = cat_buckets.setdefault(
                cat.id, {"category_id": cat.id, "name": cat.name, "scores": []}
            )
            b["scores"].append(float(r.result))
        sb = subcat_buckets.setdefault(
            subcat.id,
            {
                "subcategory_id": subcat.id,
                "name": subcat.name,
                "category_name": cat.name if cat else None,
                "scores": [],
            },
        )
        sb["scores"].append(float(r.result))

    categories_breakdown = []
    for entry in cat_buckets.values():
        cnt = len(entry["scores"])
        categories_breakdown.append(
            {
                "category_id": entry["category_id"],
                "name": entry["name"],
                "count": cnt,
                "avg_score": round(sum(entry["scores"]) / cnt, 2),
                "share_pct": round((cnt / ratings_count) * 100.0, 1)
                if ratings_count
                else 0.0,
            }
        )
    categories_breakdown.sort(key=lambda c: (c["count"], c["avg_score"]), reverse=True)
    top_category = categories_breakdown[0] if categories_breakdown else None

    top_sub_raw = (
        max(subcat_buckets.values(), key=lambda s: (len(s["scores"]), sum(s["scores"])))
        if subcat_buckets
        else None
    )
    top_subcategory = (
        {
            "subcategory_id": top_sub_raw["subcategory_id"],
            "name": top_sub_raw["name"],
            "category_name": top_sub_raw["category_name"],
            "count": len(top_sub_raw["scores"]),
            "avg_score": round(sum(top_sub_raw["scores"]) / len(top_sub_raw["scores"]), 2),
        }
        if top_sub_raw
        else None
    )

    if ratings_count == 0:
        dominant_mood = "unrated"
    elif avg_score >= 19.5:
        dominant_mood = "hype"
    elif avg_score <= 11.0:
        dominant_mood = "harsh"
    else:
        dominant_mood = "balanced"

    screen_2_vibe = {
        "top_category": top_category,
        "top_subcategory": top_subcategory,
        "categories_breakdown": categories_breakdown,
        "categories_explored": len(categories_breakdown),
        "subcategories_explored": len(subcat_buckets),
        "dominant_mood": dominant_mood,
    }

    # ------------------------------------------------------------------
    # Screen 3: Seasonal Pulse
    # ------------------------------------------------------------------
    season_stats_rows = {
        s.season_code: s
        for s in db.scalars(
            select(UserSeasonStats).where(
                UserSeasonStats.user_id == user.id,
                UserSeasonStats.year == year,
            )
        ).all()
    }
    seasons_pulse: list[dict[str, Any]] = []
    for s_name in SEASON_ORDER:
        s_code = f"{s_name}_{year}"
        s_meta = get_season_meta(s_code, now=ref_now)
        s_start, s_end = get_season_bounds(s_code)
        s_ratings = [
            r
            for r in ratings
            if r.created_at is not None and s_start <= _ensure_utc(r.created_at) < s_end
        ]
        s_row = season_stats_rows.get(s_code)
        s_avg = (
            round(sum(float(r.result) for r in s_ratings) / len(s_ratings), 2)
            if s_ratings
            else 0.0
        )
        seasons_pulse.append(
            {
                "season_code": s_code,
                "label": s_meta["label"],
                "theme_name_ru": s_meta["theme_name_ru"],
                "ratings_count": len(s_ratings),
                "avg_score": s_avg,
                "top_tier": get_rank_icon(s_avg) if s_ratings else "dirt",
                "kxp_earned": int(s_row.season_kxp) if s_row else 0,
            }
        )

    month_buckets: dict[int, list[float]] = defaultdict(list)
    for r in ratings:
        if r.created_at is not None:
            dt_utc = _ensure_utc(r.created_at)
            if used_all_time_fallback or dt_utc.year == year:
                month_buckets[dt_utc.month].append(float(r.result))

    months_pulse = [
        {
            "month": m,
            "label_ru": _MONTH_LABELS_RU[m - 1],
            "ratings_count": len(month_buckets[m]),
            "avg_score": round(sum(month_buckets[m]) / len(month_buckets[m]), 2)
            if month_buckets[m]
            else 0.0,
        }
        for m in range(1, 13)
    ]
    non_empty_months = [m for m in months_pulse if m["ratings_count"] > 0]
    peak_month = (
        max(non_empty_months, key=lambda m: (m["ratings_count"], m["avg_score"]))
        if non_empty_months
        else None
    )
    non_empty_seasons = [s for s in seasons_pulse if s["ratings_count"] > 0]
    peak_season = (
        max(non_empty_seasons, key=lambda s: (s["ratings_count"], s["kxp_earned"]))
        if non_empty_seasons
        else None
    )

    screen_3_seasonal_pulse = {
        "seasons": seasons_pulse,
        "months": months_pulse,
        "peak_month": peak_month,
        "peak_season": peak_season,
        "longest_streak_days": int(user.longest_streak or 0),
    }

    # ------------------------------------------------------------------
    # Screen 4: Radar (7 criteria + penalty breakdown)
    # ------------------------------------------------------------------
    avg_attributes: dict[str, float] = {}
    for k in ATTR_KEYS:
        vals = [float(getattr(r, k)) for r in ratings if (getattr(r, k) or 0) > 0]
        avg_attributes[k] = round(sum(vals) / len(vals), 2) if vals else 0.0
    normalized_attributes = {
        k: round((avg_attributes[k] / (10.0 if k == "impression" else 5.0)) * 100.0, 1)
        if avg_attributes[k] > 0
        else 0.0
        for k in ATTR_KEYS
    }
    rated_keys = [k for k in ATTR_KEYS if avg_attributes[k] > 0]
    strongest_key = (
        max(rated_keys, key=lambda k: normalized_attributes[k]) if rated_keys else None
    )
    strictest_key = (
        min(rated_keys, key=lambda k: normalized_attributes[k]) if rated_keys else None
    )
    penalties = [float(getattr(r, "penalty", 0.0) or 0.0) for r in ratings]
    raw_results = [
        float(getattr(r, "raw_result", 0.0) or float(r.result)) for r in ratings
    ]
    penalized_ratings_count = sum(1 for p in penalties if p > 0.0)

    screen_4_radar = {
        "avg_attributes": avg_attributes,
        "normalized_attributes": normalized_attributes,
        "strongest_criterion": (
            {
                "key": strongest_key,
                "avg": avg_attributes[strongest_key],
                "normalized_pct": normalized_attributes[strongest_key],
            }
            if strongest_key
            else None
        ),
        "strictest_criterion": (
            {
                "key": strictest_key,
                "avg": avg_attributes[strictest_key],
                "normalized_pct": normalized_attributes[strictest_key],
            }
            if strictest_key
            else None
        ),
        "avg_raw_result": round(sum(raw_results) / ratings_count, 2)
        if ratings_count
        else 0.0,
        "avg_penalty": round(sum(penalties) / ratings_count, 2)
        if ratings_count
        else 0.0,
        "penalized_ratings_count": penalized_ratings_count,
        "total_penalty_deducted": round(sum(penalties), 2),
    }

    # ------------------------------------------------------------------
    # Screen 5: Tiers
    # ------------------------------------------------------------------
    tier_dist = {
        "diamond": 0,
        "platinum": 0,
        "gold": 0,
        "silver": 0,
        "bronze": 0,
        "dirt": 0,
    }
    for s in scores:
        tier_dist[get_rank_icon(s)] += 1
    tier_pcts = {
        k: round((v / ratings_count) * 100.0, 1) if ratings_count else 0.0
        for k, v in tier_dist.items()
    }
    dominant_tier = (
        max(tier_dist, key=lambda k: tier_dist[k]) if ratings_count else "dirt"
    )
    screen_5_tiers = {
        "distribution": tier_dist,
        "percentages": tier_pcts,
        "dominant_tier": dominant_tier,
        "highest_score": round(max(scores), 2) if scores else None,
        "lowest_score": round(min(scores), 2) if scores else None,
        "median_score": round(float(median(scores)), 2) if scores else None,
    }

    # ------------------------------------------------------------------
    # Screen 6: Rebel vs Crowd
    # ------------------------------------------------------------------
    rated_item_ids = [r.item_id for r in ratings]
    crowd_map: dict[str, tuple[float, int]] = {}
    if rated_item_ids:
        crowd_rows = db.execute(
            select(
                Rating.item_id,
                func.avg(Rating.result),
                func.count(Rating.id),
            )
            .join(User, Rating.user_id == User.id)
            .where(
                Rating.item_id.in_(rated_item_ids),
                Rating.user_id != user.id,
                Rating.is_hidden.is_(False),
                User.is_shadowbanned.is_(False),
            )
            .group_by(Rating.item_id)
        ).all()
        for it_id, avg_val, cnt_val in crowd_rows:
            if cnt_val and avg_val is not None:
                crowd_map[it_id] = (round(float(avg_val), 2), int(cnt_val))

    rebel_diffs: list[dict[str, Any]] = []
    for r in ratings:
        if r.item_id not in crowd_map:
            continue
        crowd_avg, _ = crowd_map[r.item_id]
        u_score = round(float(r.result), 2)
        delta = round(u_score - crowd_avg, 2)
        rebel_diffs.append(
            {
                "item_id": r.item_id,
                "title": r.item.title if r.item else "Без названия",
                "thumbnail_url": (
                    resolve_media_url(r.item.photo.thumbnail_path)
                    if r.item and r.item.photo
                    else None
                ),
                "user_score": u_score,
                "crowd_avg": crowd_avg,
                "delta": delta,
                "user_rank": get_rank_icon(u_score),
                "crowd_rank": get_rank_icon(crowd_avg),
            }
        )

    hot_takes = sorted(rebel_diffs, key=lambda x: abs(x["delta"]), reverse=True)[:3]
    biggest_overrate = (
        max((x for x in rebel_diffs if x["delta"] > 0), key=lambda x: x["delta"], default=None)
    )
    biggest_underrate = (
        min((x for x in rebel_diffs if x["delta"] < 0), key=lambda x: x["delta"], default=None)
    )
    consensus_hits = sum(1 for x in rebel_diffs if abs(x["delta"]) <= 2.5)
    screen_6_rebel = {
        "compared_items_count": len(rebel_diffs),
        "avg_delta_vs_crowd": (
            round(sum(x["delta"] for x in rebel_diffs) / len(rebel_diffs), 2)
            if rebel_diffs
            else 0.0
        ),
        "hot_takes": hot_takes,
        "biggest_overrate": biggest_overrate,
        "biggest_underrate": biggest_underrate,
        "consensus_rate_pct": (
            round((consensus_hits / len(rebel_diffs)) * 100.0, 1)
            if rebel_diffs
            else 0.0
        ),
    }

    # ------------------------------------------------------------------
    # Screen 7: Soulmate & Social
    # ------------------------------------------------------------------
    soulmate_info = None
    rival_info = None
    if rated_item_ids:
        peer_ids = list(
            db.scalars(
                select(Rating.user_id)
                .join(User, Rating.user_id == User.id)
                .where(
                    Rating.item_id.in_(rated_item_ids),
                    Rating.user_id != user.id,
                    Rating.is_hidden.is_(False),
                    User.is_shadowbanned.is_(False),
                )
                .group_by(Rating.user_id)
                .order_by(func.count(Rating.id).desc())
                .limit(20)
            ).all()
        )
        peer_users = (
            {
                u.id: u
                for u in db.scalars(select(User).where(User.id.in_(peer_ids))).all()
            }
            if peer_ids
            else {}
        )
        compat_results: list[dict[str, Any]] = []
        for pid in peer_ids:
            peer = peer_users.get(pid)
            if peer is None:
                continue
            comp = calculate_taste_compatibility(db, user.id, pid)
            if comp["percentage"] is not None and comp["shared_count"] > 0:
                compat_results.append(
                    {
                        "username": peer.username,
                        "avatar_url": peer.avatar_url,
                        "compatibility_pct": comp["percentage"],
                        "shared_count": comp["shared_count"],
                    }
                )
        if compat_results:
            soulmate_info = max(
                compat_results,
                key=lambda c: (c["compatibility_pct"], c["shared_count"]),
            )
            if len(compat_results) > 1:
                rival_info = min(
                    compat_results,
                    key=lambda c: (c["compatibility_pct"], -c["shared_count"]),
                )

    followers_count = (
        db.scalar(select(func.count(Follow.id)).where(Follow.following_id == user.id))
        or 0
    )
    likes_received = (
        db.scalar(
            select(func.count(RatingReaction.id))
            .join(Rating, RatingReaction.rating_id == Rating.id)
            .where(
                Rating.user_id == user.id,
                RatingReaction.user_id != user.id,
                RatingReaction.value == 1,
            )
        )
        or 0
    )
    comments_written = (
        db.scalar(
            select(func.count(RatingComment.id)).where(
                RatingComment.user_id == user.id, RatingComment.is_hidden.is_(False)
            )
        )
        or 0
    )
    screen_7_soulmate = {
        "soulmate": soulmate_info,
        "rival": rival_info,
        "followers_gained": int(followers_count),
        "likes_received": int(likes_received),
        "comments_written": int(comments_written),
    }

    # ------------------------------------------------------------------
    # Screen 8 & 9: Hall of Fame / Hall of Shame
    # ------------------------------------------------------------------
    by_score_desc = sorted(ratings, key=lambda r: float(r.result), reverse=True)
    by_score_asc = sorted(ratings, key=lambda r: float(r.result))

    most_liked_review = None
    if ratings:
        rating_ids = [r.id for r in ratings]
        like_rows = db.execute(
            select(RatingReaction.rating_id, func.count(RatingReaction.id))
            .where(RatingReaction.rating_id.in_(rating_ids), RatingReaction.value == 1)
            .group_by(RatingReaction.rating_id)
        ).all()
        likes_by_rid = {rid: int(cnt) for rid, cnt in like_rows}
        if likes_by_rid:
            top_rid = max(likes_by_rid, key=lambda rid: likes_by_rid[rid])
            top_r = next((r for r in ratings if r.id == top_rid), None)
            if top_r is not None:
                txt = (top_r.description or "").strip()
                most_liked_review = {
                    "rating_id": top_r.id,
                    "item_title": top_r.item.title if top_r.item else "Без названия",
                    "score": round(float(top_r.result), 2),
                    "likes_count": likes_by_rid[top_rid],
                    "excerpt": (txt[:157] + "…") if len(txt) > 160 else (txt or None),
                }

    screen_8_hall_of_fame = {
        "top_items": [_item_brief_from_rating(r) for r in by_score_desc[:3]],
        "most_liked_review": most_liked_review,
    }

    penalized_sorted = sorted(
        (r for r in ratings if float(getattr(r, "penalty", 0.0) or 0.0) > 0.0),
        key=lambda r: float(getattr(r, "penalty", 0.0) or 0.0),
        reverse=True,
    )
    heaviest = penalized_sorted[0] if penalized_sorted else None
    screen_9_hall_of_shame = {
        "lowest_items": [_item_brief_from_rating(r) for r in by_score_asc[:3]],
        "heaviest_penalty_item": (
            {
                "item_id": heaviest.item_id,
                "title": heaviest.item.title if heaviest.item else "Без названия",
                "score": round(float(heaviest.result), 2),
                "raw_score": round(
                    float(getattr(heaviest, "raw_result", 0.0) or float(heaviest.result)),
                    2,
                ),
                "penalty": round(float(getattr(heaviest, "penalty", 0.0) or 0.0), 2),
            }
            if heaviest
            else None
        ),
    }

    # ------------------------------------------------------------------
    # Screen 10: Community Pulse
    # ------------------------------------------------------------------
    platform_filter = (
        [
            Rating.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
        ]
        if used_all_time_fallback
        else [
            Rating.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
            Rating.created_at >= year_start,
            Rating.created_at < year_end,
        ]
    )
    platform_row = db.execute(
        select(
            func.count(Rating.id),
            func.count(func.distinct(Rating.user_id)),
            func.coalesce(func.avg(Rating.result), 0.0),
        )
        .join(User, Rating.user_id == User.id)
        .where(*platform_filter)
    ).one()
    total_platform_ratings = int(platform_row[0] or 0)
    active_critics_count = int(platform_row[1] or 0)
    community_avg_score = round(float(platform_row[2] or 0.0), 2)

    total_platform_items = (
        db.scalar(select(func.count(Item.id)).where(Item.is_hidden.is_(False))) or 0
    )

    top_comm_row = db.execute(
        select(
            Item.id,
            func.avg(Rating.result).label("avg_s"),
            func.count(Rating.id).label("cnt"),
        )
        .join(Rating, Rating.item_id == Item.id)
        .join(User, Rating.user_id == User.id)
        .where(Item.is_hidden.is_(False), *platform_filter)
        .group_by(Item.id)
        .order_by(func.avg(Rating.result).desc(), func.count(Rating.id).desc())
        .limit(1)
    ).first()
    top_community_item = None
    if top_comm_row is not None:
        top_it_id, top_avg_s, top_cnt = top_comm_row
        top_it = db.scalar(
            select(Item).where(Item.id == top_it_id).options(joinedload(Item.photo))
        )
        if top_it is not None:
            top_avg_val = round(float(top_avg_s or 0.0), 2)
            top_community_item = {
                "item_id": top_it.id,
                "title": top_it.title,
                "thumbnail_url": resolve_media_url(top_it.photo.thumbnail_path)
                if top_it.photo
                else None,
                "avg_score": top_avg_val,
                "ratings_count": int(top_cnt or 0),
                "rank": get_rank_icon(top_avg_val),
            }

    critic_counts = db.execute(
        select(Rating.user_id, func.count(Rating.id))
        .join(User, Rating.user_id == User.id)
        .where(*platform_filter)
        .group_by(Rating.user_id)
    ).all()
    if critic_counts and ratings_count > 0:
        below_or_equal = sum(1 for _, cnt in critic_counts if int(cnt) <= ratings_count)
        user_percentile = round((below_or_equal / len(critic_counts)) * 100.0, 1)
    else:
        user_percentile = 0.0

    screen_10_community_pulse = {
        "total_platform_ratings": total_platform_ratings,
        "total_platform_items": int(total_platform_items),
        "active_critics_count": active_critics_count,
        "community_avg_score": community_avg_score,
        "top_community_item": top_community_item,
        "user_percentile_activity": user_percentile,
    }

    # ------------------------------------------------------------------
    # Screen 11: Awards, Achievements, Trophies
    # ------------------------------------------------------------------
    pioneer_count = (
        db.scalar(
            select(func.count(KxpLedger.id)).where(
                KxpLedger.user_id == user.id,
                KxpLedger.action == "pioneer",
            )
        )
        or 0
    )
    unlocked_achievements = [a for a in achievements_list if a["unlocked"]]
    year_trophies = [t for t in get_user_trophies_list(db, user.id) if t["year"] == year]
    user_rank = get_user_rank_info(int(user.total_kxp or 0))

    screen_11_awards = {
        "achievements_unlocked_count": len(unlocked_achievements),
        "achievements_total": len(achievements_list),
        "recent_achievements": unlocked_achievements[:6],
        "season_trophies": year_trophies,
        "pioneer_items_count": int(pioneer_count),
        "user_rank": user_rank,
    }

    # ------------------------------------------------------------------
    # Screen 12: Critic Passport
    # ------------------------------------------------------------------
    archetype = get_wrapped_archetype(
        ratings_count=ratings_count,
        avg_score=avg_score,
        tier_distribution=tier_dist,
        penalties_count=penalized_ratings_count,
        pioneer_count=int(pioneer_count),
    )
    quote_rating = next(
        (r for r in by_score_desc if r.description and r.description.strip()),
        None,
    )
    sig_quote = None
    if quote_rating and quote_rating.description:
        txt = quote_rating.description.strip()
        sig_quote = (txt[:157] + "…") if len(txt) > 160 else txt

    screen_12_passport = {
        "year": year,
        "username": user.username,
        "avatar_url": user.avatar_url,
        "equipped_title": user.equipped_title,
        "avatar_frame": user.avatar_frame,
        "profile_banner_theme": user.profile_banner_theme,
        "user_rank": user_rank,
        "archetype": archetype,
        "signature_quote": sig_quote,
        "summary_numbers": {
            "ratings": ratings_count,
            "avg_score": avg_score,
            "kxp": int(user.total_kxp or 0),
            "streak": int(user.longest_streak or 0),
        },
    }

    return {
        "locked": False,
        "year": year,
        "unlock_date": unlock_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "is_preview": bool(effective_preview),
        "used_all_time_fallback": used_all_time_fallback,
        "screens": {
            "screen_1_scale": screen_1_scale,
            "screen_2_vibe": screen_2_vibe,
            "screen_3_seasonal_pulse": screen_3_seasonal_pulse,
            "screen_4_radar": screen_4_radar,
            "screen_5_tiers": screen_5_tiers,
            "screen_6_rebel": screen_6_rebel,
            "screen_7_soulmate": screen_7_soulmate,
            "screen_8_hall_of_fame": screen_8_hall_of_fame,
            "screen_9_hall_of_shame": screen_9_hall_of_shame,
            "screen_10_community_pulse": screen_10_community_pulse,
            "screen_11_awards": screen_11_awards,
            "screen_12_passport": screen_12_passport,
        },
    }
