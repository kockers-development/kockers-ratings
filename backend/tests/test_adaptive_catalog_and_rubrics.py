from io import BytesIO
import json
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image
import pytest
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import ensure_schema_upgrades
from app.models.catalog import Category, Creator, Item, Photo, Subcategory
from app.models.moderation import AuditLog, RatingHistory
from app.models.rating import Favorite, Rating
from app.models.social import CollectionItem, RatingComment, RatingReaction
from app.services.analytics import compute_user_recap
from app.services.og_card import render_rating_og
from app.services.ranking import calculate_score_breakdown
from app.services.seeder import seed_database
from tests.conftest import make_image_bytes


# ---------------------------------------------------------------------------
# 1. Schema migration & Seeder backfill
# ---------------------------------------------------------------------------


def test_ensure_schema_upgrades_migrates_legacy_categories_and_items(tmp_path: Path):
    db_file = tmp_path / "legacy_catalog.db"
    eng = create_engine(f"sqlite:///{db_file.as_posix()}")
    with eng.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE categories ("
                "id VARCHAR(36) PRIMARY KEY, "
                "name VARCHAR(120) NOT NULL, "
                "created_at DATETIME NOT NULL)"
            )
        )
        conn.execute(
            text(
                "CREATE TABLE items ("
                "id VARCHAR(36) PRIMARY KEY, "
                "title VARCHAR(200) NOT NULL, "
                "description TEXT NOT NULL, "
                "subcategory_id VARCHAR(36) NOT NULL, "
                "created_at DATETIME NOT NULL)"
            )
        )
        conn.execute(
            text(
                "INSERT INTO categories (id, name, created_at) "
                "VALUES ('c1', 'Films', '2026-01-01 00:00:00')"
            )
        )
        conn.execute(
            text(
                "INSERT INTO items (id, title, description, subcategory_id, created_at) "
                "VALUES ('i1', 'Old Film', 'Desc', 's1', '2026-01-01 00:00:00')"
            )
        )

    assert ensure_schema_upgrades(eng) is True
    assert ensure_schema_upgrades(eng) is False

    inspector = inspect(eng)
    cat_cols = {c["name"] for c in inspector.get_columns("categories")}
    item_cols = {c["name"] for c in inspector.get_columns("items")}
    assert {"rubric_preset", "custom_criteria_json", "meta_template"}.issubset(cat_cols)
    assert {
        "item_kind",
        "parent_id",
        "position",
        "release_year",
        "creator_id",
        "meta_json",
    }.issubset(item_cols)

    with eng.connect() as conn:
        c_row = conn.execute(
            text(
                "SELECT rubric_preset, custom_criteria_json, meta_template "
                "FROM categories WHERE id = 'c1'"
            )
        ).one()
        assert c_row.rubric_preset == "media"
        assert c_row.custom_criteria_json is None
        assert c_row.meta_template == "none"

        i_row = conn.execute(
            text(
                "SELECT item_kind, parent_id, position, release_year, creator_id, meta_json "
                "FROM items WHERE id = 'i1'"
            )
        ).one()
        assert i_row.item_kind == "item"
        assert i_row.parent_id is None
        assert i_row.position is None
        assert i_row.release_year is None
        assert i_row.creator_id is None
        assert i_row.meta_json is None

    eng.dispose()


def test_seeder_sets_category_defaults_and_backfills_existing(
    db: Session, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(settings, "SEED_CATALOG_ON_START", True)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", None)
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", None)

    # Simulate legacy DB with all 4 categories already created with old defaults
    for name in ("Films", "Music", "Anime", "Cartoon"):
        db.add(Category(name=name, rubric_preset="media", meta_template="none"))
    db.commit()

    seed_database(db)

    by_name = {c.name: c for c in db.scalars(select(Category)).all()}
    assert (by_name["Films"].rubric_preset, by_name["Films"].meta_template) == (
        "media",
        "film",
    )
    assert (by_name["Music"].rubric_preset, by_name["Music"].meta_template) == (
        "music",
        "music",
    )
    assert (by_name["Anime"].rubric_preset, by_name["Anime"].meta_template) == (
        "media",
        "anime",
    )
    assert (by_name["Cartoon"].rubric_preset, by_name["Cartoon"].meta_template) == (
        "media",
        "anime",
    )


# ---------------------------------------------------------------------------
# 2. Formula with skipped (N/A) criteria
# ---------------------------------------------------------------------------


def test_calculate_score_breakdown_with_skipped_criteria():
    # All 7 active -> exact v2.3 parity
    assert calculate_score_breakdown(5, 5, 5, 5, 5, 5, 10) == (25.0, 25.0, 0.0)
    assert calculate_score_breakdown(1, 1, 1, 1, 1, 1, 1) == (1.0, 4.8, 9.6)

    # Quick mode: only impression rated
    assert calculate_score_breakdown(impression=10) == (25.0, 25.0, 0.0)
    assert calculate_score_breakdown(impression=5) == (12.5, 12.5, 0.0)
    # impression=1 -> raw=2.5, penalty=5.0 -> clamped to 1.0
    assert calculate_score_breakdown(impression=1) == (1.0, 2.5, 5.0)

    # Partial 5-criteria (Music preset: quality, emotion, idea, structure, impression)
    total, raw_v, pen_v = calculate_score_breakdown(
        idea=5,
        quality=5,
        emotion=5,
        structure=5,
        meaning=None,
        re_experience=0,
        impression=10,
    )
    assert (total, raw_v, pen_v) == (25.0, 25.0, 0.0)

    # Partial with penalty: quality=1 (w=1.0), impression=10 (w=0.2) -> active_max=7.0
    total2, raw2, pen2 = calculate_score_breakdown(quality=1, impression=10)
    scale = 25.0 / 7.0
    assert raw2 == round(3.0 * scale, 2)
    assert pen2 == round(2.0 * scale, 2)
    assert total2 == round(max(1.0, (3.0 - 2.0) * scale), 2)

    with pytest.raises(ValueError, match="At least one criterion"):
        calculate_score_breakdown()


# ---------------------------------------------------------------------------
# 3. Category rubrics, custom labels, partial ratings, export, OG
# ---------------------------------------------------------------------------


def test_category_rubrics_and_partial_ratings_lifecycle(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    moderator_user: dict,
):
    headers = regular_user["headers"]
    cat_resp = client.post(
        "/api/v1/categories",
        headers=headers,
        json={
            "name": "Street Sneakers",
            "rubric_preset": "quick",
            "meta_template": "brand_year",
            "custom_criteria": {"impression": "Дрип", "quality": "  Материалы  "},
        },
    )
    assert cat_resp.status_code == 201, cat_resp.text
    cat = cat_resp.json()
    assert cat["rubric_preset"] == "quick"
    assert cat["meta_template"] == "brand_year"
    assert cat["custom_criteria"] == {"impression": "Дрип", "quality": "Материалы"}

    # Invalid custom key / >40 chars / invalid preset rejected with 422
    assert (
        client.post(
            "/api/v1/categories",
            headers=headers,
            json={"name": "Bad Key Cat", "custom_criteria": {"unknown": "X"}},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/categories",
            headers=headers,
            json={"name": "Long Label Cat", "custom_criteria": {"idea": "A" * 41}},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/categories",
            headers=headers,
            json={"name": "Bad Preset Cat", "rubric_preset": "invalid"},
        ).status_code
        == 422
    )

    # Moderator can partially patch rubric_preset & custom_criteria without name
    patch_cat = client.patch(
        f"/api/v1/categories/{cat['id']}",
        headers=moderator_user["headers"],
        json={"rubric_preset": "universal", "custom_criteria": None},
    )
    assert patch_cat.status_code == 200, patch_cat.text
    assert patch_cat.json()["name"] == "Street Sneakers"
    assert patch_cat.json()["rubric_preset"] == "universal"
    assert patch_cat.json()["custom_criteria"] is None

    sub = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "High Tops", "category_id": cat["id"]},
    ).json()

    # Subcategory detail propagates category rubric/meta fields
    sub_detail = client.get(f"/api/v1/subcategories/{sub['id']}").json()
    assert sub_detail["category"]["rubric_preset"] == "universal"
    assert sub_detail["category"]["meta_template"] == "brand_year"

    item = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Dunk SB",
            "description": "Classic skate shoe",
            "subcategory_id": sub["id"],
            "release_year": "2023",
            "creator_name": "Nike SB",
        },
        files={"photo": ("shoe.png", make_image_bytes("PNG"), "image/png")},
    ).json()
    assert item["creator"]["kind"] == "brand"

    # All-None rating rejected with 422
    assert (
        client.post(
            f"/api/v1/items/{item['id']}/ratings",
            headers=headers,
            json={"description": "Only text"},
        ).status_code
        == 422
    )

    # Quick/partial rating: only impression=8 -> 20.00
    r1_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=headers,
        json={"impression": 8, "description": "Clean colorway"},
    )
    assert r1_resp.status_code == 201, r1_resp.text
    r1 = r1_resp.json()
    assert r1["result"] == 20.0
    assert r1["impression"] == 8
    assert r1["idea"] is None
    assert r1["quality"] is None

    # DB stores 0 for skipped criteria
    db_r1 = db.get(Rating, r1["id"])
    assert db_r1 is not None
    assert db_r1.idea == 0
    assert db_r1.impression == 8

    # Second user rates with quality=4 and impression=10 (skips others)
    r2_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=second_user["headers"],
        json={"quality": 4, "impression": 10},
    )
    assert r2_resp.status_code == 201, r2_resp.text

    # Item avg_attributes ignores 0/N/A: quality avg is 4.0 (not 2.0), impression avg is 9.0, others 0.0
    item_detail = client.get(f"/api/v1/items/{item['id']}").json()
    assert item_detail["avg_attributes"] == {
        "idea": 0.0,
        "quality": 4.0,
        "emotion": 0.0,
        "structure": 0.0,
        "meaning": 0.0,
        "re_experience": 0.0,
        "impression": 9.0,
    }

    # Edit rating: set quality=5 and clear impression to null -> result=25.0, history stores None
    patch_r = client.patch(
        f"/api/v1/ratings/{r1['id']}",
        headers=headers,
        json={"quality": 5, "impression": None},
    )
    assert patch_r.status_code == 200, patch_r.text
    assert patch_r.json()["result"] == 25.0
    assert patch_r.json()["quality"] == 5
    assert patch_r.json()["impression"] is None

    # Clearing ALL criteria via PATCH -> 422
    assert (
        client.patch(
            f"/api/v1/ratings/{r1['id']}",
            headers=headers,
            json={"quality": None},
        ).status_code
        == 422
    )

    hist = client.get(f"/api/v1/ratings/{r1['id']}/history").json()
    assert len(hist) == 1
    assert hist[0]["old_scores"]["impression"] == 8
    assert hist[0]["old_scores"]["quality"] is None
    assert hist[0]["new_scores"]["quality"] == 5
    assert hist[0]["new_scores"]["impression"] is None

    # Profile, public profile, recap, export, and OG card handle skipped criteria cleanly
    profile = client.get("/api/v1/auth/profile", headers=headers).json()
    assert profile["stats"]["avg_attributes"]["quality"] == 5.0
    assert profile["stats"]["avg_attributes"]["idea"] == 0.0

    pub = client.get(f"/api/v1/users/{regular_user['user'].username}").json()
    assert pub["stats"]["avg_attributes"]["quality"] == 5.0

    db.expire_all()
    recap_resp = client.get(
        "/api/v1/auth/profile/recap?period=month", headers=headers
    )
    assert recap_resp.status_code == 200
    assert recap_resp.json()["top_criterion"] == "quality"
    assert compute_user_recap(db, regular_user["user"].id, "month")["top_criterion"] == "quality"

    exp_json = client.get(
        "/api/v1/auth/profile/export?format=json", headers=headers
    ).json()
    assert exp_json["ratings"][0]["quality"] == 5
    assert exp_json["ratings"][0]["idea"] is None

    og_resp = client.get(f"/api/v1/og/rating/{r1['id']}.png")
    assert og_resp.status_code == 200
    with Image.open(BytesIO(og_resp.content)) as img:
        assert img.size == (1200, 630)

    raw_og = render_rating_og(
        "Dunk SB",
        25.0,
        "diamond",
        "critic",
        criteria={"idea": 0, "quality": 5, "impression": None},
    )
    with Image.open(BytesIO(raw_og)) as img:
        assert img.size == (1200, 630)


# ---------------------------------------------------------------------------
# 4. Containers (Albums/Tracks), Creators, Years, Search Filters
# ---------------------------------------------------------------------------


def test_containers_children_creators_search_and_shared_photo_cleanup(
    client: TestClient,
    db: Session,
    tmp_storage: Path,
    regular_user: dict,
    second_user: dict,
    admin_user: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(settings, "SEED_CATALOG_ON_START", True)
    seed_database(db)
    music_sub = db.scalar(
        select(Subcategory)
        .join(Category, Subcategory.category_id == Category.id)
        .where(Category.name == "Music", Subcategory.name == "Rock")
    )
    films_sub = db.scalar(
        select(Subcategory)
        .join(Category, Subcategory.category_id == Category.id)
        .where(Category.name == "Films", Subcategory.name == "Drama")
    )
    assert music_sub is not None and films_sub is not None

    headers = regular_user["headers"]

    # Create album container with 2 tracks, creator, year, and meta
    album_resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "OK Computer",
            "description": "Iconic 1997 album",
            "subcategory_id": music_sub.id,
            "item_kind": "container",
            "release_year": "1997",
            "creator_name": "Radiohead",
            "meta_json": json.dumps({"label": "Parlophone"}),
            "children_titles": json.dumps(["Airbag", "Paranoid Android"]),
        },
        files={"photo": ("okc.png", make_image_bytes("PNG"), "image/png")},
    )
    assert album_resp.status_code == 201, album_resp.text
    album = album_resp.json()
    assert album["item_kind"] == "container"
    assert album["release_year"] == 1997
    assert album["creator"]["name"] == "Radiohead"
    assert album["creator"]["kind"] == "artist"
    assert album["meta"] == {"label": "Parlophone"}
    assert album["children_count"] == 2
    assert [c["title"] for c in album["children"]] == ["Airbag", "Paranoid Android"]
    assert [c["position"] for c in album["children"]] == [1, 2]

    # Add 3rd track via POST /items/{parent_id}/children with auto position 3
    add_track = client.post(
        f"/api/v1/items/{album['id']}/children",
        headers=headers,
        json={"title": "Karma Police"},
    )
    assert add_track.status_code == 201, add_track.text
    t3 = add_track.json()
    assert t3["position"] == 3
    assert t3["subcategory_id"] == music_sub.id
    assert t3["category_id"] == music_sub.category_id

    # Cannot add child to a non-container item
    assert (
        client.post(
            f"/api/v1/items/{t3['id']}/children",
            headers=headers,
            json={"title": "Nested Track"},
        ).status_code
        == 422
    )

    # Validation checks on POST /items
    assert (
        client.post(
            "/api/v1/items",
            headers=headers,
            data={
                "title": "Future Album",
                "description": "Invalid year",
                "subcategory_id": music_sub.id,
                "release_year": "1800",
            },
            files={"photo": ("f.png", make_image_bytes("PNG"), "image/png")},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/items",
            headers=headers,
            data={
                "title": "Wrong Subcat Child",
                "description": "Desc",
                "subcategory_id": films_sub.id,
                "parent_id": album["id"],
            },
            files={"photo": ("f.png", make_image_bytes("PNG"), "image/png")},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/items",
            headers=headers,
            data={
                "title": "Deep Nest",
                "description": "Desc",
                "subcategory_id": music_sub.id,
                "parent_id": t3["id"],
            },
            files={"photo": ("f.png", make_image_bytes("PNG"), "image/png")},
        ).status_code
        == 422
    )

    # Subcategory listing hides tracks by default, includes when include_children=true
    sub_default = client.get(f"/api/v1/subcategories/{music_sub.id}/items").json()
    assert [it["id"] for it in sub_default] == [album["id"]]
    sub_all = client.get(
        f"/api/v1/subcategories/{music_sub.id}/items?include_children=true"
    ).json()
    assert len(sub_all) == 4

    # Rate tracks 1 and 3: track 1 = 25.00 (diamond), track 3 = 15.00 -> container fallback avg = 20.00 (platinum)
    t1_id = album["children"][0]["id"]
    client.post(
        f"/api/v1/items/{t1_id}/ratings",
        headers=headers,
        json={"quality": 5, "emotion": 5, "impression": 10},
    )
    client.post(
        f"/api/v1/items/{t3['id']}/ratings",
        headers=headers,
        json={"impression": 6},
    )

    # Catalog listing shows fallback avg_result=20.0 and icon="platinum" for unrated album
    sub_after = client.get(f"/api/v1/subcategories/{music_sub.id}/items").json()
    assert sub_after[0]["avg_result"] == 20.0
    assert sub_after[0]["icon"] == "platinum"
    assert sub_after[0]["children_avg_result"] == 20.0
    assert sub_after[0]["children_rated_count"] == 2

    album_detail = client.get(
        f"/api/v1/items/{album['id']}", headers=headers
    ).json()
    assert album_detail["user_children_rated_count"] == 2
    assert album_detail["user_children_avg_result"] == 20.0
    assert album_detail["children"][0]["user_result"] == 25.0
    assert album_detail["children"][1]["user_result"] is None
    assert album_detail["children"][2]["user_result"] == 15.0

    # Direct rating on album overrides avg_result while keeping children_avg_result
    client.post(
        f"/api/v1/items/{album['id']}/ratings",
        headers=second_user["headers"],
        json={"quality": 5, "emotion": 5, "idea": 5, "structure": 5, "impression": 10},
    )
    album_after_direct = client.get(f"/api/v1/items/{album['id']}").json()
    assert album_after_direct["avg_result"] == 25.0
    assert album_after_direct["icon"] == "diamond"
    assert album_after_direct["children_avg_result"] == 20.0

    # Case-insensitive creator reuse + new film director
    film_resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Dune",
            "description": "Sci-fi epic",
            "subcategory_id": films_sub.id,
            "release_year": "2021",
            "creator_name": "Denis Villeneuve",
        },
        files={"photo": ("dune.png", make_image_bytes("PNG"), "image/png")},
    )
    assert film_resp.status_code == 201
    assert film_resp.json()["creator"]["kind"] == "director"

    album2_resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "In Rainbows",
            "description": "2007 album",
            "subcategory_id": music_sub.id,
            "item_kind": "container",
            "release_year": "2007",
            "creator_name": "radiohead",
        },
        files={"photo": ("ir.png", make_image_bytes("PNG"), "image/png")},
    )
    assert album2_resp.status_code == 201
    assert album2_resp.json()["creator"]["id"] == album["creator"]["id"]

    # Creators router endpoints
    creators_list = client.get("/api/v1/creators?q=radio&kind=artist").json()
    assert len(creators_list) == 1
    creator_id = creators_list[0]["id"]

    creator_detail = client.get(f"/api/v1/creators/{creator_id}").json()
    assert creator_detail["name"] == "Radiohead"
    assert creator_detail["items_count"] == 5
    # Top-level items (parent_id is None) come first
    top_ids = {album["id"], album2_resp.json()["id"]}
    assert {it["id"] for it in creator_detail["items"][:2]} == top_ids

    # Search filters: year_from/year_to, creator_id, item_kind
    search_1997 = client.get(
        "/api/v1/items/search",
        params={"year_from": 1995, "year_to": 2000, "item_kind": "container"},
    ).json()
    assert [it["id"] for it in search_1997["items"]] == [album["id"]]

    search_creator = client.get(
        "/api/v1/items/search",
        params={"creator_id": creator_id, "item_kind": "container"},
    ).json()
    assert search_creator["total"] == 2

    # Deleting a child track preserves shared album cover file
    orig_path = tmp_storage / album["photo"]["url"].removeprefix("/storage/")
    assert orig_path.is_file()
    del_track = client.delete(
        f"/api/v1/items/{t3['id']}", headers=admin_user["headers"]
    )
    assert del_track.status_code == 200
    assert orig_path.is_file()

    # PATCH /items/{id} updates creator_name, release_year, meta_json
    patch_film = client.patch(
        f"/api/v1/items/{film_resp.json()['id']}",
        headers=admin_user["headers"],
        data={
            "release_year": "2022",
            "meta_json": json.dumps({"runtime": 155}),
            "creator_name": "D. Villeneuve",
        },
    )
    assert patch_film.status_code == 200, patch_film.text
    assert patch_film.json()["release_year"] == 2022
    assert patch_film.json()["meta"] == {"runtime": 155}
    assert patch_film.json()["creator"]["name"] == "D. Villeneuve"
    assert db.scalar(select(Creator).where(Creator.name == "D. Villeneuve")) is not None


# ---------------------------------------------------------------------------
# 5. Extended Edge Cases: N/A ratings, hierarchy validation, filters, compare
# ---------------------------------------------------------------------------


def test_partial_ratings_edge_cases_and_avg_attributes_after_patch(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
):
    headers1 = regular_user["headers"]
    headers2 = second_user["headers"]

    cat = client.post(
        "/api/v1/categories",
        headers=headers1,
        json={"name": "Edge Rubrics", "rubric_preset": "music", "meta_template": "music"},
    ).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=headers1,
        json={"name": "Singles", "category_id": cat["id"]},
    ).json()
    item = client.post(
        "/api/v1/items",
        headers=headers1,
        data={
            "title": "Single Track",
            "description": "Edge case item",
            "subcategory_id": sub["id"],
        },
        files={"photo": ("s.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    # Explicit all-None for all 7 criteria -> 422
    all_none_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=headers1,
        json={
            "idea": None,
            "quality": None,
            "emotion": None,
            "structure": None,
            "meaning": None,
            "re_experience": None,
            "impression": None,
            "description": "No scores",
        },
    )
    assert all_none_resp.status_code == 422

    # Filling only 1 criterion (non-impression) -> valid score in 1..25
    r1_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=headers1,
        json={"idea": 3},
    )
    assert r1_resp.status_code == 201, r1_resp.text
    r1 = r1_resp.json()
    assert 1.0 <= r1["result"] <= 25.0
    assert r1["result"] == 15.0
    assert r1["idea"] == 3
    assert r1["quality"] is None
    assert r1["impression"] is None

    # Second user rates idea=5, quality=4, impression=10
    r2_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=headers2,
        json={"idea": 5, "quality": 4, "impression": 10},
    )
    assert r2_resp.status_code == 201, r2_resp.text

    # Before PATCH: idea avg = (3+5)/2 = 4.0, quality avg = 4.0, impression avg = 10.0
    before = client.get(f"/api/v1/items/{item['id']}").json()
    assert before["avg_attributes"]["idea"] == 4.0
    assert before["avg_attributes"]["quality"] == 4.0
    assert before["avg_attributes"]["impression"] == 10.0

    # PATCH r1: set quality=2 and clear idea to None -> avg_attributes must ignore 0/None
    patch_r1 = client.patch(
        f"/api/v1/ratings/{r1['id']}",
        headers=headers1,
        json={"idea": None, "quality": 2},
    )
    assert patch_r1.status_code == 200, patch_r1.text
    assert patch_r1.json()["idea"] is None
    assert patch_r1.json()["quality"] == 2
    assert 1.0 <= patch_r1.json()["result"] <= 25.0

    after = client.get(f"/api/v1/items/{item['id']}").json()
    # idea now comes only from r2 (5.0), NOT (0+5)/2; quality is (2+4)/2 = 3.0; impression is 10.0
    assert after["avg_attributes"]["idea"] == 5.0
    assert after["avg_attributes"]["quality"] == 3.0
    assert after["avg_attributes"]["impression"] == 10.0
    assert after["avg_attributes"]["emotion"] == 0.0
    assert after["avg_attributes"]["structure"] == 0.0
    assert after["avg_attributes"]["meaning"] == 0.0
    assert after["avg_attributes"]["re_experience"] == 0.0


def test_hierarchy_rejects_child_of_regular_item_and_depth_gt_1(
    client: TestClient,
    regular_user: dict,
):
    headers = regular_user["headers"]
    cat = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Hierarchy Cat", "rubric_preset": "music", "meta_template": "music"},
    ).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Electronic", "category_id": cat["id"]},
    ).json()

    regular_item = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Standalone Single",
            "description": "Not a container",
            "subcategory_id": sub["id"],
            "item_kind": "item",
        },
        files={"photo": ("single.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    container = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Discovery",
            "description": "Album container",
            "subcategory_id": sub["id"],
            "item_kind": "container",
            "children_titles": json.dumps(["One More Time"]),
        },
        files={"photo": ("alb.png", make_image_bytes("PNG"), "image/png")},
    ).json()
    child_id = container["children"][0]["id"]

    # 1. POST /items/{id}/children on a regular item -> 422
    resp_children_regular = client.post(
        f"/api/v1/items/{regular_item['id']}/children",
        headers=headers,
        json={"title": "Invalid Subtrack"},
    )
    assert resp_children_regular.status_code in (400, 422)

    # 2. POST /items/{id}/children on a child item (depth > 1) -> 422
    resp_children_nested = client.post(
        f"/api/v1/items/{child_id}/children",
        headers=headers,
        json={"title": "Depth 2 Track"},
    )
    assert resp_children_nested.status_code in (400, 422)

    # 3. POST /items with parent_id pointing to a regular (non-container) item -> 400/422
    resp_post_regular = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Child Of Regular Item",
            "description": "Should fail",
            "subcategory_id": sub["id"],
            "parent_id": regular_item["id"],
        },
        files={"photo": ("c.png", make_image_bytes("PNG"), "image/png")},
    )
    assert resp_post_regular.status_code in (400, 422)

    # 4. POST /items with parent_id pointing to a child item (depth > 1) -> 400/422
    resp_post_nested = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Grandchild Item",
            "description": "Should fail",
            "subcategory_id": sub["id"],
            "parent_id": child_id,
        },
        files={"photo": ("gc.png", make_image_bytes("PNG"), "image/png")},
    )
    assert resp_post_nested.status_code in (400, 422)


def test_subcategory_items_include_children_and_item_kind_filters(
    client: TestClient,
    regular_user: dict,
):
    headers = regular_user["headers"]
    cat = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Filter Music", "rubric_preset": "music", "meta_template": "music"},
    ).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Hip-Hop", "category_id": cat["id"]},
    ).json()

    album = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "TPAB",
            "description": "Album",
            "subcategory_id": sub["id"],
            "item_kind": "container",
            "children_titles": json.dumps(["Wesley's Theory", "King Kunta"]),
        },
        files={"photo": ("tpab.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    single = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "The Heart Part 5",
            "description": "Standalone single",
            "subcategory_id": sub["id"],
            "item_kind": "item",
        },
        files={"photo": ("hp5.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    # Default (include_children=false): album + single, tracks hidden
    default_list = client.get(f"/api/v1/subcategories/{sub['id']}/items").json()
    assert {it["id"] for it in default_list} == {album["id"], single["id"]}

    # include_children=true: album + single + 2 tracks
    with_children = client.get(
        f"/api/v1/subcategories/{sub['id']}/items",
        params={"include_children": "true"},
    ).json()
    assert len(with_children) == 4
    assert {c["id"] for c in album["children"]}.issubset({it["id"] for it in with_children})

    # item_kind=container: only album
    only_containers = client.get(
        f"/api/v1/subcategories/{sub['id']}/items",
        params={"item_kind": "container"},
    ).json()
    assert [it["id"] for it in only_containers] == [album["id"]]

    # item_kind=item (default include_children=false): only standalone single
    only_top_items = client.get(
        f"/api/v1/subcategories/{sub['id']}/items",
        params={"item_kind": "item"},
    ).json()
    assert [it["id"] for it in only_top_items] == [single["id"]]

    # Invalid item_kind -> 422
    bad_kind = client.get(
        f"/api/v1/subcategories/{sub['id']}/items",
        params={"item_kind": "playlist"},
    )
    assert bad_kind.status_code == 422


def test_patch_item_year_and_case_insensitive_creator_reuse(
    client: TestClient,
    db: Session,
    regular_user: dict,
    moderator_user: dict,
):
    cat = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Cinema", "rubric_preset": "media", "meta_template": "film"},
    ).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Sci-Fi", "category_id": cat["id"]},
    ).json()

    film1 = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Arrival",
            "description": "First contact",
            "subcategory_id": sub["id"],
            "release_year": "2016",
            "creator_name": "Denis Villeneuve",
        },
        files={"photo": ("arr.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    film2 = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Blade Runner 2049",
            "description": "Sequel",
            "subcategory_id": sub["id"],
            "release_year": "2015",
        },
        files={"photo": ("br.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    # PATCH film2 with corrected release_year and mixed-case creator_name -> reuses existing Creator without duplicate
    patch_resp = client.patch(
        f"/api/v1/items/{film2['id']}",
        headers=moderator_user["headers"],
        data={
            "release_year": "2017",
            "creator_name": "  dEnIs vIlLeNeUvE  ",
        },
    )
    assert patch_resp.status_code == 200, patch_resp.text
    patched = patch_resp.json()
    assert patched["release_year"] == 2017
    assert patched["creator"]["id"] == film1["creator"]["id"]
    assert patched["creator"]["name"] == "Denis Villeneuve"
    assert patched["creator"]["kind"] == "director"

    creators_in_db = db.scalars(select(Creator)).all()
    assert len(creators_in_db) == 1

    # Invalid release_year via PATCH -> 422
    bad_year = client.patch(
        f"/api/v1/items/{film2['id']}",
        headers=moderator_user["headers"],
        data={"release_year": "2200"},
    )
    assert bad_year.status_code == 422


def test_profile_public_user_and_compare_handle_skipped_criteria(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
):
    headers1 = regular_user["headers"]
    headers2 = second_user["headers"]

    cat = client.post(
        "/api/v1/categories",
        headers=headers1,
        json={"name": "Compare Cat", "rubric_preset": "quick", "meta_template": "none"},
    ).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=headers1,
        json={"name": "General", "category_id": cat["id"]},
    ).json()

    item_a = client.post(
        "/api/v1/items",
        headers=headers1,
        data={
            "title": "Item Alpha",
            "description": "First item",
            "subcategory_id": sub["id"],
        },
        files={"photo": ("a.png", make_image_bytes("PNG"), "image/png")},
    ).json()
    item_b = client.post(
        "/api/v1/items",
        headers=headers1,
        data={
            "title": "Item Beta",
            "description": "Second item",
            "subcategory_id": sub["id"],
        },
        files={"photo": ("b.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    # User 1 rates Item Alpha with only impression=10, and Item Beta with only quality=3 (different skipped criteria)
    assert (
        client.post(
            f"/api/v1/items/{item_a['id']}/ratings",
            headers=headers1,
            json={"impression": 10},
        ).status_code
        == 201
    )
    assert (
        client.post(
            f"/api/v1/items/{item_b['id']}/ratings",
            headers=headers1,
            json={"quality": 3},
        ).status_code
        == 201
    )
    # User 2 rates Item Alpha with quality=5 (skips others)
    assert (
        client.post(
            f"/api/v1/items/{item_a['id']}/ratings",
            headers=headers2,
            json={"quality": 5},
        ).status_code
        == 201
    )

    # 1. GET /api/v1/auth/profile does not crash and averages only non-zero criteria
    profile_resp = client.get("/api/v1/auth/profile", headers=headers1)
    assert profile_resp.status_code == 200, profile_resp.text
    profile = profile_resp.json()
    assert profile["stats"]["avg_attributes"]["impression"] == 10.0
    assert profile["stats"]["avg_attributes"]["quality"] == 3.0
    assert profile["stats"]["avg_attributes"]["idea"] == 0.0

    # 2. GET /api/v1/users/{username} does not crash (both anon and authenticated with compatibility)
    pub_anon = client.get(f"/api/v1/users/{regular_user['user'].username}")
    assert pub_anon.status_code == 200, pub_anon.text
    assert pub_anon.json()["stats"]["avg_attributes"]["impression"] == 10.0
    assert pub_anon.json()["stats"]["avg_attributes"]["quality"] == 3.0

    pub_auth = client.get(
        f"/api/v1/users/{regular_user['user'].username}", headers=headers2
    )
    assert pub_auth.status_code == 200, pub_auth.text

    # 3. GET /api/v1/items/compare does not crash with partially skipped criteria
    compare_resp = client.get(
        "/api/v1/items/compare",
        params={"ids": f"{item_a['id']},{item_b['id']}"},
        headers=headers1,
    )
    assert compare_resp.status_code == 200, compare_resp.text
    compare = compare_resp.json()
    assert len(compare["items"]) == 2
    by_crit = {c["criterion"]: c for c in compare["criteria_comparison"]}
    # quality: Alpha=5.0, Beta=3.0 -> spread=2.0, winner=Alpha
    assert by_crit["quality"]["spread"] == 2.0
    assert by_crit["quality"]["winner_ids"] == [item_a["id"]]
    # impression: Alpha=10.0, Beta=0.0 (skipped) -> spread=0.0 (only 1 positive value), winner=Alpha
    assert by_crit["impression"]["spread"] == 0.0
    assert by_crit["impression"]["winner_ids"] == [item_a["id"]]
    # idea: both 0.0 -> spread=0.0, no winners
    assert by_crit["idea"]["spread"] == 0.0
    assert by_crit["idea"]["winner_ids"] == []
    assert compare["overall_winner_ids"] == [item_a["id"]]


def test_delete_container_cascades_children_ratings_social_and_writes_audit_log(
    client: TestClient,
    db: Session,
    tmp_storage: Path,
    regular_user: dict,
    second_user: dict,
    moderator_user: dict,
):
    headers1 = regular_user["headers"]
    headers2 = second_user["headers"]

    cat = client.post(
        "/api/v1/categories",
        headers=headers1,
        json={"name": "Cascade Music", "rubric_preset": "music", "meta_template": "music"},
    ).json()
    sub = client.post(
        "/api/v1/subcategories",
        headers=headers1,
        json={"name": "Synthwave", "category_id": cat["id"]},
    ).json()

    album = client.post(
        "/api/v1/items",
        headers=headers1,
        data={
            "title": "Midnight Drive",
            "description": "Full synthwave album",
            "subcategory_id": sub["id"],
            "item_kind": "container",
            "release_year": "2020",
            "creator_name": "Neon Pilot",
            "children_titles": json.dumps(["Track One", "Track Two"]),
        },
        files={"photo": ("cover.png", make_image_bytes("PNG"), "image/png")},
    ).json()
    t1_id = album["children"][0]["id"]
    t2_id = album["children"][1]["id"]

    # Check ChildItemBrief edit fields in GET /items/{id}
    assert album["children"][0]["release_year"] == 2020
    assert album["children"][0]["creator"]["name"] == "Neon Pilot"
    assert album["children"][0]["created_by"] == regular_user["user"].id
    assert album["children"][0]["description"] == ""

    orig_path = tmp_storage / album["photo"]["url"].removeprefix("/storage/")
    thumb_path = tmp_storage / album["photo"]["thumbnail_url"].removeprefix("/storage/")
    assert orig_path.is_file() and thumb_path.is_file()

    # Create ratings on album + both tracks, edit one for RatingHistory, add reaction & nested comments, favorite & collection
    r_album = client.post(
        f"/api/v1/items/{album['id']}/ratings",
        headers=headers1,
        json={"quality": 5, "impression": 10, "description": "Great LP"},
    ).json()
    r_t1 = client.post(
        f"/api/v1/items/{t1_id}/ratings",
        headers=headers1,
        json={"quality": 4, "impression": 8, "description": "Solid opener"},
    ).json()
    r_t2 = client.post(
        f"/api/v1/items/{t2_id}/ratings",
        headers=headers2,
        json={"impression": 9},
    ).json()

    assert (
        client.patch(
            f"/api/v1/ratings/{r_t1['id']}",
            headers=headers1,
            json={"quality": 5, "description": "Edited track review"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/ratings/{r_album['id']}/react",
            headers=headers2,
            json={"value": 1},
        ).status_code
        == 200
    )
    c_parent = client.post(
        f"/api/v1/ratings/{r_album['id']}/comments",
        headers=headers2,
        json={"content": "Parent comment"},
    ).json()
    assert (
        client.post(
            f"/api/v1/ratings/{r_album['id']}/comments",
            headers=headers1,
            json={"content": "Reply comment", "parent_id": c_parent["id"]},
        ).status_code
        == 201
    )

    assert (
        client.post(
            f"/api/v1/items/{album['id']}/favorite", headers=headers1
        ).status_code
        == 200
    )
    col = client.post(
        "/api/v1/collections",
        headers=headers1,
        json={"title": "Best Albums"},
    ).json()
    assert (
        client.post(
            f"/api/v1/collections/{col['id']}/items",
            headers=headers1,
            json={"item_id": album["id"]},
        ).status_code
        == 200
    )

    # Delete container item as moderator
    del_resp = client.delete(
        f"/api/v1/items/{album['id']}",
        headers=moderator_user["headers"],
    )
    assert del_resp.status_code == 200, del_resp.text
    assert del_resp.json() == {
        "detail": "Item deleted",
        "deleted_ratings_count": 3,
        "deleted_children_count": 2,
    }

    # Verify DB & disk cleanup + AuditLog
    db.expire_all()
    assert db.scalars(select(Item).where(Item.id.in_([album["id"], t1_id, t2_id]))).all() == []
    assert db.scalars(select(Rating).where(Rating.id.in_([r_album["id"], r_t1["id"], r_t2["id"]]))).all() == []
    assert db.scalars(select(RatingReaction)).all() == []
    assert db.scalars(select(RatingComment)).all() == []
    assert db.scalars(select(RatingHistory)).all() == []
    assert db.scalars(select(Favorite)).all() == []
    assert db.scalars(select(CollectionItem)).all() == []
    assert db.scalars(select(Photo)).all() == []
    assert not orig_path.exists() and not thumb_path.exists()

    audit = db.scalar(
        select(AuditLog).where(
            AuditLog.action == "delete_item",
            AuditLog.target_id == album["id"],
        )
    )
    assert audit is not None
    assert audit.actor_id == moderator_user["user"].id
    details = json.loads(audit.details_json)
    assert details == {
        "title": "Midnight Drive",
        "deleted_ratings_count": 3,
        "deleted_children_count": 2,
    }


def test_search_rubric_preset_include_children_and_year_sorting(
    client: TestClient,
    regular_user: dict,
):
    headers = regular_user["headers"]

    cat_music = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Search Music", "rubric_preset": "music", "meta_template": "music"},
    ).json()
    sub_music = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Jazz", "category_id": cat_music["id"]},
    ).json()

    cat_quick = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Search Snacks", "rubric_preset": "quick", "meta_template": "brand_year"},
    ).json()
    sub_quick = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Soda", "category_id": cat_quick["id"]},
    ).json()

    album = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Kind of Blue",
            "description": "1959 modal jazz",
            "subcategory_id": sub_music["id"],
            "item_kind": "container",
            "release_year": "1959",
            "children_titles": json.dumps(["So What"]),
        },
        files={"photo": ("kob.png", make_image_bytes("PNG"), "image/png")},
    ).json()
    track_id = album["children"][0]["id"]

    modern_album = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Promises",
            "description": "2021 collab",
            "subcategory_id": sub_music["id"],
            "item_kind": "container",
            "release_year": "2021",
        },
        files={"photo": ("prom.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    snack_no_year = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Mystery Cola",
            "description": "No release year",
            "subcategory_id": sub_quick["id"],
            "item_kind": "item",
        },
        files={"photo": ("cola.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    # 1. rubric_preset filter + validation
    assert (
        client.get("/api/v1/items/search", params={"rubric_preset": "unknown"}).status_code
        == 422
    )
    quick_res = client.get(
        "/api/v1/items/search", params={"rubric_preset": "quick"}
    ).json()
    assert [it["id"] for it in quick_res["items"]] == [snack_no_year["id"]]

    # 2. include_children=true (default) vs include_children=false
    music_with_children = client.get(
        "/api/v1/items/search", params={"rubric_preset": "music"}
    ).json()
    assert {it["id"] for it in music_with_children["items"]} == {
        album["id"],
        track_id,
        modern_album["id"],
    }

    music_top_only = client.get(
        "/api/v1/items/search",
        params={"rubric_preset": "music", "include_children": "false"},
    ).json()
    assert {it["id"] for it in music_top_only["items"]} == {
        album["id"],
        modern_album["id"],
    }

    # 3. year_desc and year_asc keep NULL release_year last (nullslast)
    desc_res = client.get(
        "/api/v1/items/search",
        params={"include_children": "false", "sort": "year_desc"},
    ).json()
    assert [it["id"] for it in desc_res["items"]] == [
        modern_album["id"],
        album["id"],
        snack_no_year["id"],
    ]

    asc_res = client.get(
        "/api/v1/items/search",
        params={"include_children": "false", "sort": "year_asc"},
    ).json()
    assert [it["id"] for it in asc_res["items"]] == [
        album["id"],
        modern_album["id"],
        snack_no_year["id"],
    ]


def test_item_subgenres_create_patch_search_merge_and_validation(
    client: TestClient,
    regular_user: dict,
    moderator_user: dict,
):
    headers = regular_user["headers"]
    mod_headers = moderator_user["headers"]

    films = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Subgenre Films", "rubric_preset": "media", "meta_template": "film"},
    ).json()
    sub_action = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Action", "category_id": films["id"]},
    ).json()
    sub_drama = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Drama", "category_id": films["id"]},
    ).json()
    sub_comedy = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Comedy", "category_id": films["id"]},
    ).json()
    sub_thriller = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Thriller", "category_id": films["id"]},
    ).json()

    other_cat = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Subgenre Music", "rubric_preset": "music", "meta_template": "music"},
    ).json()
    sub_rock = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Rock", "category_id": other_cat["id"]},
    ).json()

    # Cross-category subgenre rejected with 422
    cross_cat = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Bad Subgenre Movie",
            "description": "Should fail",
            "subcategory_id": sub_action["id"],
            "subgenre_ids": json.dumps([sub_rock["id"]]),
        },
        files={"photo": ("bad.png", make_image_bytes("PNG"), "image/png")},
    )
    assert cross_cat.status_code == 422

    # Create film in Action with secondary subgenres Drama & Comedy (duplicate & main ignored cleanly)
    created_resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Everything Everywhere",
            "description": "Action comedy drama",
            "subcategory_id": sub_action["id"],
            "subgenre_ids": json.dumps(
                [sub_drama["id"], sub_comedy["id"], sub_action["id"], sub_comedy["id"]]
            ),
        },
        files={"photo": ("ee.png", make_image_bytes("PNG"), "image/png")},
    )
    assert created_resp.status_code == 201, created_resp.text
    movie = created_resp.json()
    assert [sg["name"] for sg in movie["subgenres"]] == ["Comedy", "Drama"]

    # Subcategory listing keeps physical separation: present in Action, absent in Drama
    action_items = client.get(f"/api/v1/subcategories/{sub_action['id']}/items").json()
    assert [it["id"] for it in action_items] == [movie["id"]]
    drama_items = client.get(f"/api/v1/subcategories/{sub_drama['id']}/items").json()
    assert drama_items == []

    # Search matches secondary subgenres both via subcategory_id and combined subcategory_id + subgenre_id
    search_drama = client.get(
        "/api/v1/items/search", params={"subcategory_id": sub_drama["id"]}
    ).json()
    assert [it["id"] for it in search_drama["items"]] == [movie["id"]]

    search_combo = client.get(
        "/api/v1/items/search",
        params={"subcategory_id": sub_action["id"], "subgenre_id": sub_comedy["id"]},
    ).json()
    assert [it["id"] for it in search_combo["items"]] == [movie["id"]]

    search_multi = client.get(
        "/api/v1/items/search",
        params={"subgenre_ids": f"{sub_drama['id']},{sub_comedy['id']}"},
    ).json()
    assert [it["id"] for it in search_multi["items"]] == [movie["id"]]

    search_multi_with_primary = client.get(
        "/api/v1/items/search",
        params={"subgenre_ids": f" {sub_action['id']} , {sub_drama['id']} , {sub_comedy['id']} "},
    ).json()
    assert [it["id"] for it in search_multi_with_primary["items"]] == [movie["id"]]

    search_multi_miss = client.get(
        "/api/v1/items/search",
        params={"subgenre_ids": f"{sub_drama['id']},{sub_thriller['id']}"},
    ).json()
    assert search_multi_miss["total"] == 0

    search_too_many = client.get(
        "/api/v1/items/search",
        params={"subgenre_ids": ",".join(f"sg-{i}" for i in range(11))},
    )
    assert search_too_many.status_code == 422

    search_miss = client.get(
        "/api/v1/items/search",
        params={"subcategory_id": sub_action["id"], "subgenre_id": sub_thriller["id"]},
    ).json()
    assert search_miss["total"] == 0

    # Create duplicate source item with Thriller subgenre and merge into movie -> transfers Thriller
    dup_movie = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": "Everything Everywhere Dup",
            "description": "Duplicate entry",
            "subcategory_id": sub_action["id"],
            "subgenre_ids": json.dumps([sub_thriller["id"], sub_comedy["id"]]),
        },
        files={"photo": ("eedup.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    merge_resp = client.post(
        "/api/v1/moderation/items/merge",
        headers=mod_headers,
        json={
            "source_item_id": dup_movie["id"],
            "target_item_id": movie["id"],
            "reason": "Duplicate",
        },
    )
    assert merge_resp.status_code == 200, merge_resp.text
    after_merge = client.get(f"/api/v1/items/{movie['id']}").json()
    assert [sg["name"] for sg in after_merge["subgenres"]] == [
        "Comedy",
        "Drama",
        "Thriller",
    ]

    # PATCH updates subgenre_ids and "[]" clears them; omitting subgenre_ids keeps them
    patch_keep = client.patch(
        f"/api/v1/items/{movie['id']}",
        headers=mod_headers,
        data={"title": "Everything Everywhere All at Once"},
    )
    assert patch_keep.status_code == 200
    assert [sg["name"] for sg in patch_keep.json()["subgenres"]] == [
        "Comedy",
        "Drama",
        "Thriller",
    ]

    patch_replace = client.patch(
        f"/api/v1/items/{movie['id']}",
        headers=mod_headers,
        data={"subgenre_ids": json.dumps([sub_thriller["id"]])},
    )
    assert patch_replace.status_code == 200
    assert [sg["name"] for sg in patch_replace.json()["subgenres"]] == ["Thriller"]

    patch_clear = client.patch(
        f"/api/v1/items/{movie['id']}",
        headers=mod_headers,
        data={"subgenre_ids": "[]"},
    )
    assert patch_clear.status_code == 200
    assert patch_clear.json()["subgenres"] == []




