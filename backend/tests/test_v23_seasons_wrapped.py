from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.progression import KxpLedger, UserSeasonStats
from app.models.rating import Rating
from app.services.achievements import ACHIEVEMENTS_CATALOG
from app.services.analytics import calculate_taste_compatibility
from app.services.progression import USER_RANKS, get_user_rank_info
from app.services.ranking import (
    calculate_result,
    calculate_score_breakdown,
    get_rank_icon,
)
from app.services.seasons import (
    calculate_season_category_score,
    get_5year_season_catalog,
    get_season_info_for_date,
    get_visible_season_catalog,
)
from app.services.wrapped import (
    build_yearly_wrapped,
    get_wrapped_archetype,
    get_wrapped_status,
)
from tests.conftest import make_image_bytes


def _create_item(client: TestClient, headers: dict, sub_id: str, title: str) -> dict:
    resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={"title": title, "description": f"Description for {title}", "subcategory_id": sub_id},
        files={"photo": ("cover.png", make_image_bytes("PNG"), "image/png")},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _rate_item(
    client: TestClient,
    headers: dict,
    item_id: str,
    scores: tuple[int, int, int, int, int, int, int] = (5, 5, 5, 5, 5, 5, 10),
    description: str | None = None,
) -> dict:
    idea, quality, emotion, structure, meaning, re_exp, impression = scores
    resp = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=headers,
        json={
            "idea": idea,
            "quality": quality,
            "emotion": emotion,
            "structure": structure,
            "meaning": meaning,
            "re_experience": re_exp,
            "impression": impression,
            "description": description,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# 1. Ranking v2.3 & Penalties
# ---------------------------------------------------------------------------


def test_v23_score_breakdown_and_penalties():
    # Max score
    assert calculate_score_breakdown(5, 5, 5, 5, 5, 5, 10) == (25.0, 25.0, 0.0)
    # Min score: raw=4.8, penalty=9.6 -> clamped to 1.0
    assert calculate_score_breakdown(1, 1, 1, 1, 1, 1, 1) == (1.0, 4.8, 9.6)
    # All 2s: zero penalty, raw=9.6
    assert calculate_score_breakdown(2, 2, 2, 2, 2, 2, 2) == (9.6, 9.6, 0.0)
    # Single penalty on idea=1 (weight 0.8 -> penalty 1.6)
    assert calculate_score_breakdown(1, 5, 5, 5, 5, 5, 10) == (20.2, 21.8, 1.6)
    # Mixed mid-score: 0.8*4 + 1.0*5 + 0.9*3 + 0.7*4 + 0.6*2 + 0.6*3 + 0.2*7 = 18.1
    assert calculate_score_breakdown(4, 5, 3, 4, 2, 3, 7) == (18.1, 18.1, 0.0)
    assert calculate_result(4, 5, 3, 4, 2, 3, 7) == 18.1


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (1.00, "dirt"),
        (5.99, "dirt"),
        (6.00, "bronze"),
        (10.99, "bronze"),
        (11.00, "silver"),
        (15.49, "silver"),
        (15.50, "gold"),
        (19.49, "gold"),
        (19.50, "platinum"),
        (22.99, "platinum"),
        (23.00, "diamond"),
        (25.00, "diamond"),
    ],
)
def test_v23_rank_thresholds(score: float, expected: str):
    assert get_rank_icon(score) == expected


def test_v23_search_rank_filter_and_taste_compatibility(
    client: TestClient, regular_user: dict, second_user: dict, sample_catalog: dict
):
    sub_id = sample_catalog["subcategory"].id
    it_dirt = _create_item(client, regular_user["headers"], sub_id, "Dirt Pick")
    it_plat = _create_item(client, regular_user["headers"], sub_id, "Platinum Pick")
    it_diam = _create_item(client, regular_user["headers"], sub_id, "Diamond Pick")

    # Dirt (1.00)
    r_dirt = _rate_item(client, regular_user["headers"], it_dirt["id"], (1, 1, 1, 1, 1, 1, 1))
    assert r_dirt["result"] == 1.0
    assert r_dirt["raw_result"] == 4.8
    assert r_dirt["penalty"] == 9.6

    # Platinum (20.00): 4*4.6 + 8*0.2 = 20.00
    _rate_item(client, regular_user["headers"], it_plat["id"], (4, 4, 4, 4, 4, 4, 8))

    # Diamond (25.00) and opposite 1.00 by second_user -> diff=24.0 -> 0.0% compatibility
    _rate_item(client, regular_user["headers"], it_diam["id"], (5, 5, 5, 5, 5, 5, 10))
    _rate_item(client, second_user["headers"], it_diam["id"], (1, 1, 1, 1, 1, 1, 1))

    assert [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"rank": "platinum"}).json()["items"]
    ] == [it_plat["id"]]
    assert client.get("/api/v1/items/search", params={"rank": "diamond"}).json()["total"] == 0  # avg (25+1)/2 = 13.0 -> silver
    assert [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"rank": "silver"}).json()["items"]
    ] == [it_diam["id"]]
    assert [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"rank": "dirt"}).json()["items"]
    ] == [it_dirt["id"]]

    # Compatibility normalized over 24.0 (diff 24.0 => 0.0%)
    comp = client.get(
        f"/api/v1/users/{second_user['user'].username}/compatibility",
        headers=regular_user["headers"],
    ).json()
    assert comp["percentage"] == 0.0


# ---------------------------------------------------------------------------
# 2. Progression (KXP, Ranks, Anti-spam, Streaks, Bonuses)
# ---------------------------------------------------------------------------


def test_user_ranks_progression_levels():
    assert len(USER_RANKS) == 6
    assert get_user_rank_info(0)["key"] == "ROOKIE"
    assert get_user_rank_info(250)["key"] == "SCOUT"
    assert get_user_rank_info(1000)["key"] == "DIGGER"
    assert get_user_rank_info(3000)["key"] == "CRITIC"
    assert get_user_rank_info(8000)["key"] == "TASTEMAKER"
    legend = get_user_rank_info(20000)
    assert legend["key"] == "KOCKER LEGEND"
    assert legend["next_rank_kxp"] is None
    assert legend["progress_pct"] == 100.0


def test_progression_kxp_pioneer_review_antispam_and_reaction(
    client: TestClient, db: Session, regular_user: dict, second_user: dict, sample_catalog: dict
):
    sub_id = sample_catalog["subcategory"].id
    uid = regular_user["user"].id

    titles = [
        "Neon Horizon",
        "Velvet Concrete",
        "Solar Drift",
        "Midnight Echo",
        "Crimson Pulse",
    ]
    items = [_create_item(client, regular_user["headers"], sub_id, t) for t in titles]

    # Item 1: uniform + short review -> +25 (rating) + 50 (pioneer), no review_bonus yet
    r1 = _rate_item(client, regular_user["headers"], items[0]["id"], (4, 4, 4, 4, 4, 4, 8), "Too short")
    me1 = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()
    assert me1["current_streak"] == 1
    r1_ledger = db.scalars(
        select(KxpLedger).where(KxpLedger.user_id == uid, KxpLedger.ref_id == items[0]["id"])
    ).all()
    assert {e.action: e.amount for e in r1_ledger} == {"rating": 25, "pioneer": 50}

    # Edit r1 to add >=40 char review -> +15 review_bonus once
    long_text = "Развёрнутый отзыв длиной больше сорока символов для бонуса."
    patch1 = client.patch(
        f"/api/v1/ratings/{r1['id']}",
        headers=regular_user["headers"],
        json={"description": long_text},
    )
    assert patch1.status_code == 200
    patch2 = client.patch(
        f"/api/v1/ratings/{r1['id']}",
        headers=regular_user["headers"],
        json={"description": long_text + " Ещё немного текста."},
    )
    assert patch2.status_code == 200
    rev_entries = db.scalars(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "review_bonus",
            KxpLedger.ref_id == items[0]["id"],
        )
    ).all()
    assert len(rev_entries) == 1
    assert rev_entries[0].amount == 15

    # Items 2, 3: still uniform_streak <= 3 -> rating=25 each
    _rate_item(client, regular_user["headers"], items[1]["id"], (3, 3, 3, 3, 3, 3, 6))
    _rate_item(client, regular_user["headers"], items[2]["id"], (5, 5, 5, 5, 5, 5, 10))

    # Item 4: 4th consecutive uniform rating -> multiplier 0.2 -> rating gives 5 KXP!
    _rate_item(client, regular_user["headers"], items[3]["id"], (4, 4, 4, 4, 4, 4, 8))
    it4_rating_ledger = db.scalar(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "rating",
            KxpLedger.ref_id == items[3]["id"],
        )
    )
    assert it4_rating_ledger is not None
    assert it4_rating_ledger.multiplier == 0.2
    assert it4_rating_ledger.amount == 5

    # Item 5: non-uniform rating resets uniform streak -> multiplier 1.0, full 25 KXP!
    _rate_item(client, regular_user["headers"], items[4]["id"], (5, 4, 5, 3, 4, 5, 9))
    it5_rating_ledger = db.scalar(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "rating",
            KxpLedger.ref_id == items[4]["id"],
        )
    )
    assert it5_rating_ledger is not None
    assert it5_rating_ledger.multiplier == 1.0
    assert it5_rating_ledger.amount == 25

    # Reaction +1 from second_user grants +10 KXP to regular_user (only once)
    before_react = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"]
    react = client.post(
        f"/api/v1/ratings/{r1['id']}/react",
        headers=second_user["headers"],
        json={"value": 1},
    )
    assert react.status_code == 200
    after_react = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"]
    assert after_react == before_react + 10

    # Second toggle off & on does NOT double-award reaction KXP
    client.post(f"/api/v1/ratings/{r1['id']}/react", headers=second_user["headers"], json={"value": 0})
    client.post(f"/api/v1/ratings/{r1['id']}/react", headers=second_user["headers"], json={"value": 1})
    assert client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"] == after_react


def test_category_creator_bonus_and_7day_streak_bonus(
    client: TestClient, db: Session, regular_user: dict, second_user: dict
):
    uid = regular_user["user"].id
    cat = client.post("/api/v1/categories", headers=regular_user["headers"], json={"name": "Synthwave"}).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Darkwave", "category_id": cat["id"]},
    ).json()

    # Second user adds 3 items to regular_user's category -> triggers +40 category_bonus for regular_user
    before = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"]
    _create_item(client, second_user["headers"], sub["id"], "Alpha Pulse")
    _create_item(client, second_user["headers"], sub["id"], "Beta Chrome")
    it3 = _create_item(client, second_user["headers"], sub["id"], "Gamma Static")
    after = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"]
    assert after - before == 40
    cat_bonus = db.scalar(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "category_bonus",
            KxpLedger.ref_id == cat["id"],
        )
    )
    assert cat_bonus is not None and cat_bonus.amount == 40

    # Simulate day 6 streak ending yesterday -> rating today triggers 7-day streak +100 KXP + streak_3/streak_7 achievements
    yesterday = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
    reg_db = db.get(type(regular_user["user"]), uid)
    reg_db.current_streak = 6
    reg_db.longest_streak = 6
    reg_db.last_rating_date = yesterday
    db.commit()

    _rate_item(client, regular_user["headers"], it3["id"], (5, 4, 5, 4, 4, 4, 9))
    me_streak = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()
    assert me_streak["current_streak"] == 7
    assert me_streak["longest_streak"] == 7
    streak_entry = db.scalar(
        select(KxpLedger).where(KxpLedger.user_id == uid, KxpLedger.action == "streak_7")
    )
    assert streak_entry is not None and streak_entry.amount == 100


# ---------------------------------------------------------------------------
# 3. 52 Achievements & Profile Customization Validation
# ---------------------------------------------------------------------------


def test_52_achievements_and_profile_customization_validation(
    client: TestClient, regular_user: dict, sample_catalog: dict
):
    assert len(ACHIEVEMENTS_CATALOG) == 52
    assert len({a["category"] for a in ACHIEVEMENTS_CATALOG}) == 8
    assert len({a["key"] for a in ACHIEVEMENTS_CATALOG}) == 52
    assert len({a["reward_id"] for a in ACHIEVEMENTS_CATALOG}) == 52
    assert all(10 <= a["reward_kxp"] <= 250 for a in ACHIEVEMENTS_CATALOG)

    # Profile returns all 52 achievements + unlocked_rewards + season_stats + user_rank
    prof = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert prof.status_code == 200
    pdata = prof.json()
    assert len(pdata["achievements"]) == 52
    assert pdata["user_rank"]["key"] == "ROOKIE"
    assert "avatar_frames" in pdata["unlocked_rewards"]
    assert "titles" in pdata["unlocked_rewards"]
    assert "banner_themes" in pdata["unlocked_rewards"]
    assert "badge_stickers" in pdata["unlocked_rewards"]

    # Locked customization rejected with 400
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"avatar_frame": "frame_street_ink"},
        ).status_code
        == 400
    )
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"equipped_title": "title_first_voice"},
        ).status_code
        == 400
    )
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"profile_banner_theme": "banner_zine_grid"},
        ).status_code
        == 400
    )

    # Unlock first_rating -> unlocks `title_first_voice`
    item = _create_item(client, regular_user["headers"], sample_catalog["subcategory"].id, "Unlock Item")
    _rate_item(client, regular_user["headers"], item["id"], (5, 5, 5, 5, 5, 5, 10))

    # Now equipping unlocked title + unlocked badge_first_drop + profile_accent + profile_layout succeeds!
    upd = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={
            "equipped_title": "title_first_voice",
            "pinned_badges": ["badge_first_drop"],
            "profile_accent": "#32e05b",
            "profile_layout": {"show_radar": True, "order": ["stats", "trophies"]},
        },
    )
    assert upd.status_code == 200, upd.text
    ubody = upd.json()
    assert ubody["equipped_title"] == "title_first_voice"
    assert ubody["pinned_badges"] == ["badge_first_drop"]
    assert ubody["profile_accent"] == "#32E05B"
    assert ubody["profile_layout"] == {"show_radar": True, "order": ["stats", "trophies"]}

    # Exceeding max pinned_trophies (4) or pinned_badges (6) rejected with 422
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"pinned_trophies": ["t1", "t2", "t3", "t4", "t5"]},
        ).status_code
        == 422
    )
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"pinned_badges": ["b1", "b2", "b3", "b4", "b5", "b6", "b7"]},
        ).status_code
        == 422
    )


# ---------------------------------------------------------------------------
# 4. Seasons 2027-2032, Leaderboard, Picks, Finalize
# ---------------------------------------------------------------------------


def test_5year_season_catalog_dates_and_bayesian_score():
    catalog = get_5year_season_catalog()
    assert len(catalog) == 24
    assert catalog[0]["season_code"] == "WINTER_2027"
    assert catalog[0]["label"] == "WINTER '27"
    assert catalog[-1]["season_code"] == "AUTUMN_2032"

    # Leap year Feb 29 check for 2028 and 2032
    winter_28 = next(s for s in catalog if s["season_code"] == "WINTER_2028")
    winter_32 = next(s for s in catalog if s["season_code"] == "WINTER_2032")
    assert "29 фев 2028" in winter_28["period_ru"]
    assert "29 фев 2032" in winter_32["period_ru"]

    # Dec 2026 belongs to WINTER_2027
    dec_26 = get_season_info_for_date(datetime(2026, 12, 15, tzinfo=timezone.utc))
    assert dec_26["season_code"] == "WINTER_2027"
    assert dec_26["label"] == "WINTER '27"
    assert dec_26["is_current"] is True
    assert dec_26["is_past"] is False

    # Visible catalog during WINTER_2027 (also tests naive datetime normalization):
    # only WINTER_2027, no future seasons, no past seasons
    vis_w27 = get_visible_season_catalog(now=datetime(2027, 1, 15))
    assert [s["season_code"] for s in vis_w27] == ["WINTER_2027"]
    assert vis_w27[0]["is_current"] is True
    assert vis_w27[0]["is_past"] is False

    # Visible catalog during AUTUMN_2027: current -> past order, no future seasons
    vis_a27 = get_visible_season_catalog(now=datetime(2027, 10, 10, tzinfo=timezone.utc))
    assert [s["season_code"] for s in vis_a27] == [
        "AUTUMN_2027",
        "SUMMER_2027",
        "SPRING_2027",
        "WINTER_2027",
    ]
    assert vis_a27[0]["is_current"] is True
    assert all(s["is_past"] is True for s in vis_a27[1:])

    # Bayesian formula (v*R + m*C)/(v+m)
    assert calculate_season_category_score(24.0, 3, 18.0, min_votes=3) == 21.0


def test_seasons_api_picks_and_finalize(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    admin_user: dict,
    sample_catalog: dict,
):
    sub_id = sample_catalog["subcategory"].id
    item = _create_item(client, regular_user["headers"], sub_id, "Season Winner Film")

    # 3 votes so item qualifies for SeasonPick (min 3 votes)
    for u in (regular_user, second_user, admin_user):
        _rate_item(client, u["headers"], item["id"], (5, 5, 5, 5, 5, 5, 10), "Top pick of the season for real!")

    cur = client.get("/api/v1/seasons/current").json()
    season_code = cur["season_code"]
    expected_badge = f"#1 {cur['label']}"

    cat_resp = client.get("/api/v1/seasons/catalog")
    assert cat_resp.status_code == 200
    cat_body = cat_resp.json()
    assert cat_body["current_season_code"] == season_code
    assert cat_body["total"] == len(cat_body["seasons"])
    assert cat_body["seasons"][0]["season_code"] == season_code
    assert cat_body["seasons"][0]["is_current"] is True
    assert all(s["status"] != "upcoming" for s in cat_body["seasons"])
    assert isinstance(cat_body["past_seasons"], list)
    if season_code == "WINTER_2027":
        assert cat_body["past_seasons"] == []

    # Opt-in include_future=true still exposes full 24-season internal catalog
    cat_full = client.get("/api/v1/seasons/catalog?include_future=true")
    assert cat_full.status_code == 200
    assert cat_full.json()["total"] == 24

    # Requesting a future season leaderboard/picks returns 200 with empty lists (no 500)
    fut_lb = client.get("/api/v1/seasons/AUTUMN_2032/leaderboard")
    assert fut_lb.status_code == 200
    assert fut_lb.json()["entries"] == []
    fut_picks = client.get("/api/v1/seasons/AUTUMN_2032/picks")
    assert fut_picks.status_code == 200
    assert fut_picks.json()["picks"] == []

    # Live picks & leaderboard
    picks_live = client.get(f"/api/v1/seasons/{season_code}/picks").json()
    assert len(picks_live["picks"]) == 1
    assert picks_live["picks"][0]["item_id"] == item["id"]
    assert picks_live["picks"][0]["votes_count"] == 3

    lb = client.get(f"/api/v1/seasons/{season_code}/leaderboard").json()
    assert len(lb["entries"]) == 3

    # Non-admin cannot finalize
    assert (
        client.post(f"/api/v1/seasons/{season_code}/finalize", headers=regular_user["headers"]).status_code
        == 403
    )

    # Boost regular_user ratings_count in UserSeasonStats to 15 to verify FINISHER + SEASON_ELITE
    st = db.scalar(
        select(UserSeasonStats).where(
            UserSeasonStats.user_id == regular_user["user"].id,
            UserSeasonStats.season_code == season_code,
        )
    )
    st.ratings_count = 15
    db.commit()

    fin = client.post(f"/api/v1/seasons/{season_code}/finalize", headers=admin_user["headers"])
    assert fin.status_code == 200, fin.text
    fin_data = fin.json()
    assert fin_data["picks_awarded"] == 1
    assert fin_data["trophies_awarded"] >= 3

    # Item now carries season_badges automatically!
    item_after = client.get(f"/api/v1/items/{item['id']}").json()
    assert expected_badge in item_after["season_badges"]

    # Regular user profile has trophies & can pin up to 4 trophies
    prof = client.get("/api/v1/auth/profile", headers=regular_user["headers"]).json()
    trophy_ids = [t["id"] for t in prof["trophies"]]
    assert len(trophy_ids) >= 1
    pin_resp = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"pinned_trophies": trophy_ids[:4]},
    )
    assert pin_resp.status_code == 200
    assert pin_resp.json()["pinned_trophies"] == trophy_ids[:4]


# ---------------------------------------------------------------------------
# 5. Kockers Yearly Wrapped (starts Dec 2027)
# ---------------------------------------------------------------------------


def test_wrapped_endpoints_lock_preview_unlock_and_archetypes(
    client: TestClient, db: Session, regular_user: dict, admin_user: dict, sample_catalog: dict
):
    # Unauthenticated blocked
    assert client.get("/api/v1/wrapped/status").status_code == 401
    assert client.get("/api/v1/wrapped/2027").status_code == 401

    st = client.get("/api/v1/wrapped/status", headers=regular_user["headers"]).json()
    assert st["first_year"] == 2027
    assert st["unlock_date"] == "2027-12-01T00:00:00Z"
    assert st["is_unlocked"] is False
    assert st["available_years"] == []

    # Year < 2027 rejected
    assert client.get("/api/v1/wrapped/2026", headers=regular_user["headers"]).status_code == 400

    # Before Dec 2027 (naive datetime too): regular user CANNOT bypass lock even with preview=True
    locked_payload = build_yearly_wrapped(
        db,
        regular_user["user"],
        2027,
        preview=False,
        now=datetime(2027, 6, 15),
    )
    assert locked_payload["locked"] is True
    assert locked_payload["is_preview"] is False
    assert locked_payload["message"] == "Итоги года откроются 1 декабря 2027 года."
    assert "screens" not in locked_payload

    locked_preview_http = client.get(
        "/api/v1/wrapped/2027?preview=true", headers=regular_user["headers"]
    )
    assert locked_preview_http.status_code == 200
    lp_data = locked_preview_http.json()
    assert lp_data["locked"] is True
    assert lp_data["is_preview"] is False
    assert lp_data["message"] == "Итоги года откроются 1 декабря 2027 года."
    assert "screens" not in lp_data

    # Admin preview mode works even with 0 ratings -> all 12 screens returned + unlocks `year_wrapped_viewer`
    prev = client.get("/api/v1/wrapped/2027?preview=true", headers=admin_user["headers"])
    assert prev.status_code == 200, prev.text
    pdata = prev.json()
    assert pdata["locked"] is False
    assert pdata["is_preview"] is True
    assert len(pdata["screens"]) == 12
    assert pdata["screens"]["screen_12_passport"]["archetype"]["key"] == "COLD_ANALYST"

    # Verify year_wrapped_viewer achievement unlocked for admin
    prof = client.get("/api/v1/auth/profile", headers=admin_user["headers"]).json()
    wrapped_ach = next(a for a in prof["achievements"] if a["key"] == "year_wrapped_viewer")
    assert wrapped_ach["unlocked"] is True

    # Add a rating and test unlocked state on Dec 1, 2027 (naive datetime normalization too)
    item = _create_item(client, regular_user["headers"], sample_catalog["subcategory"].id, "Wrapped Hero")
    _rate_item(client, regular_user["headers"], item["id"], (5, 5, 5, 5, 5, 5, 10), "Year highlight!")
    unlocked_payload = build_yearly_wrapped(
        db,
        regular_user["user"],
        2027,
        preview=False,
        now=datetime(2027, 12, 1),
    )
    assert unlocked_payload["locked"] is False
    assert unlocked_payload["is_preview"] is False
    assert len(unlocked_payload["screens"]) == 12

    # Status in Dec 2027 (naive datetime)
    st_dec27 = get_wrapped_status(
        db, regular_user["user"], now=datetime(2027, 12, 5)
    )
    assert st_dec27["is_unlocked"] is True
    assert st_dec27["available_years"] == [2027]
    assert st_dec27["next_unlock_year"] == 2028

    # All 6 archetypes
    assert get_wrapped_archetype(ratings_count=5, avg_score=18.0, tier_distribution={}, penalties_count=0, pioneer_count=3)["key"] == "PIONEER_SCOUT"
    assert get_wrapped_archetype(ratings_count=5, avg_score=14.0, tier_distribution={}, penalties_count=3, pioneer_count=0)["key"] == "PENALTY_EXECUTIONER"
    assert get_wrapped_archetype(ratings_count=5, avg_score=8.0, tier_distribution={"dirt": 2}, penalties_count=0, pioneer_count=0)["key"] == "DIRT_BUTCHER"
    assert get_wrapped_archetype(ratings_count=5, avg_score=22.0, tier_distribution={"diamond": 3}, penalties_count=0, pioneer_count=0)["key"] == "HYPE_AMBASSADOR"
    assert get_wrapped_archetype(ratings_count=5, avg_score=17.0, tier_distribution={"gold": 3}, penalties_count=0, pioneer_count=0)["key"] == "GOLD_HUNTER"
    assert get_wrapped_archetype(ratings_count=5, avg_score=13.5, tier_distribution={"silver": 4}, penalties_count=0, pioneer_count=0)["key"] == "COLD_ANALYST"


# ---------------------------------------------------------------------------
# 6. Additional Edge-Case Coverage (v2.3 axes, KXP, Achievements, Seasons, Wrapped)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("scores", "expected_total", "expected_raw", "expected_penalty"),
    [
        # Single penalty (=1) on each of the 7 criteria individually
        ((1, 5, 5, 5, 5, 5, 10), 20.2, 21.8, 1.6),  # idea (w=0.8)
        ((5, 1, 5, 5, 5, 5, 10), 19.0, 21.0, 2.0),  # quality (w=1.0)
        ((5, 5, 1, 5, 5, 5, 10), 19.6, 21.4, 1.8),  # emotion (w=0.9)
        ((5, 5, 5, 1, 5, 5, 10), 20.8, 22.2, 1.4),  # structure (w=0.7)
        ((5, 5, 5, 5, 1, 5, 10), 21.4, 22.6, 1.2),  # meaning (w=0.6)
        ((5, 5, 5, 5, 5, 1, 10), 21.4, 22.6, 1.2),  # re_experience (w=0.6)
        ((5, 5, 5, 5, 5, 5, 1), 22.8, 23.2, 0.4),   # impression (w=0.2)
        # Floor clamp to 1.00 when raw - penalty < 1.00
        ((1, 1, 1, 1, 2, 2, 1), 1.0, 6.0, 7.2),
        # Above floor without clamping
        ((1, 1, 1, 2, 2, 2, 5), 2.1, 7.5, 5.4),
    ],
)
def test_v23_penalties_per_axis_and_floor_clamp(
    scores: tuple[int, int, int, int, int, int, int],
    expected_total: float,
    expected_raw: float,
    expected_penalty: float,
):
    assert calculate_score_breakdown(*scores) == (
        expected_total,
        expected_raw,
        expected_penalty,
    )
    assert calculate_result(*scores) == expected_total


def test_progression_edge_cases_creation_review_self_react_antispam_and_streaks(
    client: TestClient, db: Session, regular_user: dict, second_user: dict, sample_catalog: dict
):
    sub_id = sample_catalog["subcategory"].id
    uid = regular_user["user"].id
    second_uid = second_user["user"].id

    # 1. Review >=40 chars on creation immediately awards +15 review_bonus
    it1 = _create_item(client, regular_user["headers"], sub_id, "Creation Review Item")
    long_rev = "Это развёрнутый отзыв длиной заведомо больше сорока символов прямо при создании."
    r1 = _rate_item(client, regular_user["headers"], it1["id"], (4, 4, 4, 4, 4, 4, 8), long_rev)
    r1_entries = db.scalars(
        select(KxpLedger).where(KxpLedger.user_id == uid, KxpLedger.ref_id == it1["id"])
    ).all()
    assert {e.action: e.amount for e in r1_entries} == {
        "rating": 25,
        "review_bonus": 15,
        "pioneer": 50,
    }

    # 2. Non-author rating the same item does NOT get pioneer bonus
    _rate_item(client, second_user["headers"], it1["id"], (5, 4, 5, 4, 4, 4, 9))
    second_pioneer = db.scalar(
        select(KxpLedger).where(
            KxpLedger.user_id == second_uid,
            KxpLedger.action == "pioneer",
            KxpLedger.ref_id == it1["id"],
        )
    )
    assert second_pioneer is None

    # 3. Author rating an item AFTER another user already rated it does NOT get pioneer
    it_late = _create_item(client, regular_user["headers"], sub_id, "Late Author Item")
    _rate_item(client, second_user["headers"], it_late["id"], (4, 5, 4, 4, 4, 4, 8))
    _rate_item(client, regular_user["headers"], it_late["id"], (3, 3, 3, 3, 3, 3, 6))
    late_pioneer = db.scalar(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "pioneer",
            KxpLedger.ref_id == it_late["id"],
        )
    )
    assert late_pioneer is None

    # 4. Self-reaction (+1 on own review) does NOT award reaction_received KXP
    before_self = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"]
    self_react = client.post(
        f"/api/v1/ratings/{r1['id']}/react",
        headers=regular_user["headers"],
        json={"value": 1},
    )
    assert self_react.status_code == 200
    after_self = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()["total_kxp"]
    assert after_self == before_self

    # 5. Anti-spam on 4th consecutive uniform rating also scales review_bonus by 0.2 (15 -> 3 KXP),
    # while pioneer remains full 50 KXP
    # regular_user currently has uniform_rating_streak == 2 (it1 + it_late)
    it3 = _create_item(client, regular_user["headers"], sub_id, "Copper Static")
    it4 = _create_item(client, regular_user["headers"], sub_id, "Velvet Mirage")
    _rate_item(client, regular_user["headers"], it3["id"], (2, 2, 2, 2, 2, 2, 4))
    _rate_item(client, regular_user["headers"], it4["id"], (4, 4, 4, 4, 4, 4, 8), long_rev)
    it4_entries = {
        e.action: (e.amount, e.multiplier)
        for e in db.scalars(
            select(KxpLedger).where(KxpLedger.user_id == uid, KxpLedger.ref_id == it4["id"])
        ).all()
    }
    assert it4_entries["rating"] == (5, 0.2)
    assert it4_entries["review_bonus"] == (3, 0.2)
    assert it4_entries["pioneer"] == (50, 1.0)

    # 6. Streak: same-day rating keeps streak at 1; 2-day gap resets current_streak to 1 while preserving longest_streak
    me_same_day = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()
    assert me_same_day["current_streak"] == 1

    two_days_ago = (datetime.now(timezone.utc).date() - timedelta(days=2)).isoformat()
    reg_db = db.get(type(regular_user["user"]), uid)
    reg_db.current_streak = 5
    reg_db.longest_streak = 5
    reg_db.last_rating_date = two_days_ago
    db.commit()

    it5 = _create_item(client, regular_user["headers"], sub_id, "Gap Reset Item")
    _rate_item(client, regular_user["headers"], it5["id"], (5, 4, 5, 3, 4, 5, 9))
    me_after_gap = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()
    assert me_after_gap["current_streak"] == 1
    assert me_after_gap["longest_streak"] == 5

    # 7. Category bonus awarded only once even when 4th item is added
    cat = client.post("/api/v1/categories", headers=regular_user["headers"], json={"name": "Vaporwave"}).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Mallsoft", "category_id": cat["id"]},
    ).json()
    for title in ("Neon Atrium", "Glass Escalator", "Palm Fountain", "Chrome Arcade"):
        _create_item(client, second_user["headers"], sub["id"], title)
    cat_bonuses = db.scalars(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "category_bonus",
            KxpLedger.ref_id == cat["id"],
        )
    ).all()
    assert len(cat_bonuses) == 1
    assert cat_bonuses[0].amount == 40


def test_achievements_kxp_reward_locked_badges_trophies_and_public_profile(
    client: TestClient, db: Session, regular_user: dict, sample_catalog: dict
):
    uid = regular_user["user"].id
    item = _create_item(client, regular_user["headers"], sample_catalog["subcategory"].id, "Ach Reward Item")
    _rate_item(client, regular_user["headers"], item["id"], (5, 5, 5, 5, 5, 5, 10))

    # first_rating achievement grants +25 reward_kxp exactly once
    ach_entries = db.scalars(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "achievement",
            KxpLedger.ref_id == "first_rating",
        )
    ).all()
    assert len(ach_entries) == 1
    assert ach_entries[0].amount == 25

    # Re-fetching profile does not duplicate achievement KXP
    client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    ach_entries_after = db.scalars(
        select(KxpLedger).where(
            KxpLedger.user_id == uid,
            KxpLedger.action == "achievement",
            KxpLedger.ref_id == "first_rating",
        )
    ).all()
    assert len(ach_entries_after) == 1

    # Locked pinned_badges and locked pinned_trophies rejected with 400
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"pinned_badges": ["badge_five_deep"]},
        ).status_code
        == 400
    )
    assert (
        client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"pinned_trophies": ["nonexistent-trophy-id"]},
        ).status_code
        == 400
    )

    # Equip unlocked title + badge, verify public profile exposes everything
    eq = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={
            "equipped_title": "title_first_voice",
            "pinned_badges": ["badge_first_drop"],
            "profile_accent": "#1646ce",
        },
    )
    assert eq.status_code == 200

    pub = client.get(f"/api/v1/users/{regular_user['user'].username}")
    assert pub.status_code == 200
    pub_data = pub.json()
    assert len(pub_data["achievements"]) == 52
    assert pub_data["user_rank"]["key"] in {r["key"] for r in USER_RANKS}
    assert pub_data["user"]["equipped_title"] == "title_first_voice"
    assert pub_data["user"]["pinned_badges"] == ["badge_first_drop"]
    assert pub_data["user"]["profile_accent"] == "#1646CE"
    assert "season_stats" in pub_data
    assert "unlocked_rewards" in pub_data

    # Unequipping title / resetting frame, banner, empty lists, layout, card_theme succeeds
    reset = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={
            "equipped_title": None,
            "avatar_frame": "none",
            "profile_banner_theme": "default",
            "card_theme": "gold",
            "pinned_trophies": [],
            "pinned_badges": [],
            "profile_layout": {},
        },
    )
    assert reset.status_code == 200
    assert reset.json()["equipped_title"] is None
    assert reset.json()["avatar_frame"] == "none"
    assert reset.json()["profile_banner_theme"] == "default"
    assert reset.json()["card_theme"] == "gold"
    assert reset.json()["pinned_trophies"] == []
    assert reset.json()["pinned_badges"] == []
    assert reset.json()["profile_layout"] == {}


def test_seasons_bayesian_competition_all_trophy_tiers_and_idempotent_finalize(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    admin_user: dict,
    sample_catalog: dict,
):
    # Invalid season_code rejected with 400
    assert client.get("/api/v1/seasons/INVALID_2027/picks").status_code == 400
    assert client.get("/api/v1/seasons/INVALID_2027/leaderboard").status_code == 400

    sub_id = sample_catalog["subcategory"].id
    cur = client.get("/api/v1/seasons/current").json()
    season_code = cur["season_code"]

    # Item with only 2 votes does NOT qualify for SeasonPick (min_votes=3)
    it_two = _create_item(client, regular_user["headers"], sub_id, "Two Votes Only")
    _rate_item(client, regular_user["headers"], it_two["id"], (5, 5, 5, 5, 5, 5, 10))
    _rate_item(client, second_user["headers"], it_two["id"], (5, 5, 5, 5, 5, 5, 10))
    assert client.get(f"/api/v1/seasons/{season_code}/picks").json()["picks"] == []

    # Two competing items with 3 votes each: higher Bayesian SeasonScore wins
    it_low = _create_item(client, regular_user["headers"], sub_id, "Silver Mirage")
    it_high = _create_item(client, second_user["headers"], sub_id, "Diamond Zenith")
    for u in (regular_user, second_user, admin_user):
        _rate_item(client, u["headers"], it_low["id"], (3, 3, 3, 3, 3, 3, 6))
        _rate_item(client, u["headers"], it_high["id"], (5, 5, 5, 5, 5, 5, 10))

    picks_live = client.get(f"/api/v1/seasons/{season_code}/picks").json()["picks"]
    assert len(picks_live) == 1
    assert picks_live[0]["item_id"] == it_high["id"]
    assert picks_live[0]["is_finalized"] is False

    # Configure deterministic leaderboard ranking & ratings_count for all 5 trophy tiers
    stats_by_uid = {
        row.user_id: row
        for row in db.scalars(
            select(UserSeasonStats).where(UserSeasonStats.season_code == season_code)
        ).all()
    }
    stats_by_uid[regular_user["user"].id].season_kxp = 5000
    stats_by_uid[regular_user["user"].id].ratings_count = 15
    stats_by_uid[second_user["user"].id].season_kxp = 3000
    stats_by_uid[second_user["user"].id].ratings_count = 10
    stats_by_uid[admin_user["user"].id].season_kxp = 1000
    stats_by_uid[admin_user["user"].id].ratings_count = 5
    db.commit()

    fin1 = client.post(f"/api/v1/seasons/{season_code}/finalize", headers=admin_user["headers"])
    assert fin1.status_code == 200, fin1.text
    fin1_data = fin1.json()
    assert fin1_data["picks_awarded"] == 1
    awarded_by_user: dict[str, set[str]] = {}
    for t in fin1_data["trophies"]:
        awarded_by_user.setdefault(t["user_id"], set()).add(t["tier"])

    assert awarded_by_user[regular_user["user"].id] == {
        "SEASON_CHAMPION",
        "TOP_20_STICKER",
    }
    assert awarded_by_user[second_user["user"].id] == {"TOP_2"}
    assert awarded_by_user[admin_user["user"].id] == {"TOP_3"}

    # Persisted picks now have is_finalized=True
    picks_final = client.get(f"/api/v1/seasons/{season_code}/picks").json()["picks"]
    assert len(picks_final) == 1
    assert picks_final[0]["is_finalized"] is True

    # Re-finalizing the same season is idempotent
    fin2 = client.post(f"/api/v1/seasons/{season_code}/finalize", headers=admin_user["headers"])
    assert fin2.status_code == 200
    assert fin2.json()["trophies_awarded"] == 0
    assert fin2.json()["picks_awarded"] == 0


def test_wrapped_all_12_screens_empty_populated_and_locked_http(
    client: TestClient, regular_user: dict, second_user: dict, admin_user: dict, sample_catalog: dict
):
    expected_screens = {
        "screen_1_scale",
        "screen_2_vibe",
        "screen_3_seasonal_pulse",
        "screen_4_radar",
        "screen_5_tiers",
        "screen_6_rebel",
        "screen_7_soulmate",
        "screen_8_hall_of_fame",
        "screen_9_hall_of_shame",
        "screen_10_community_pulse",
        "screen_11_awards",
        "screen_12_passport",
    }

    # Future year without preview returns locked payload over HTTP (and preview=true blocked for regular user)
    locked_resp = client.get("/api/v1/wrapped/2030?preview=true", headers=regular_user["headers"])
    assert locked_resp.status_code == 200
    locked_body = locked_resp.json()
    assert locked_body["locked"] is True
    assert locked_body["is_preview"] is False
    assert locked_body["unlock_date"] == "2030-12-01T00:00:00Z"
    assert "screens" not in locked_body

    # Empty admin profile preview returns all 12 screens cleanly without 500
    empty_resp = client.get("/api/v1/wrapped/2027?preview=true", headers=admin_user["headers"])
    assert empty_resp.status_code == 200
    empty_body = empty_resp.json()
    assert set(empty_body["screens"].keys()) == expected_screens
    assert empty_body["screens"]["screen_1_scale"]["ratings_count"] == 0
    assert empty_body["used_all_time_fallback"] is False

    # Populated admin profile with shared ratings, penalty, long review, and reaction
    sub_id = sample_catalog["subcategory"].id
    it_a = _create_item(client, admin_user["headers"], sub_id, "Wrapped Diamond")
    it_b = _create_item(client, admin_user["headers"], sub_id, "Wrapped Penalty")

    r_a = _rate_item(
        client,
        admin_user["headers"],
        it_a["id"],
        (5, 5, 5, 5, 5, 5, 10),
        "Абсолютный фаворит года, развёрнутый отзыв для Wrapped и паспорта критика.",
    )
    _rate_item(
        client,
        admin_user["headers"],
        it_b["id"],
        (1, 2, 2, 2, 2, 2, 3),
        "Слабая идея, получил штраф по v2.3.",
    )
    # Second user rates both items and likes r_a
    _rate_item(client, second_user["headers"], it_a["id"], (4, 5, 5, 4, 4, 4, 9))
    _rate_item(client, second_user["headers"], it_b["id"], (4, 4, 4, 4, 4, 4, 8))
    client.post(f"/api/v1/ratings/{r_a['id']}/react", headers=second_user["headers"], json={"value": 1})

    full_resp = client.get("/api/v1/wrapped/2027?preview=true", headers=admin_user["headers"])
    assert full_resp.status_code == 200, full_resp.text
    screens = full_resp.json()["screens"]
    assert set(screens.keys()) == expected_screens
    assert screens["screen_1_scale"]["ratings_count"] == 2
    assert screens["screen_4_radar"]["penalized_ratings_count"] == 1
    assert screens["screen_4_radar"]["total_penalty_deducted"] == 1.6
    assert screens["screen_6_rebel"]["compared_items_count"] == 2
    assert screens["screen_7_soulmate"]["soulmate"] is not None
    assert screens["screen_7_soulmate"]["likes_received"] == 1
    assert screens["screen_8_hall_of_fame"]["most_liked_review"] is not None
    assert screens["screen_9_hall_of_shame"]["heaviest_penalty_item"]["item_id"] == it_b["id"]
    assert screens["screen_10_community_pulse"]["total_platform_ratings"] >= 4
    assert screens["screen_11_awards"]["achievements_total"] == 52
    assert screens["screen_12_passport"]["archetype"]["key"] in {
        "PIONEER_SCOUT",
        "PENALTY_EXECUTIONER",
        "DIRT_BUTCHER",
        "HYPE_AMBASSADOR",
        "GOLD_HUNTER",
        "COLD_ANALYST",
    }

