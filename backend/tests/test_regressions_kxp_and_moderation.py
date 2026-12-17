from io import BytesIO
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from PIL import Image, ImageFont
import pytest
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session

from app.database import Base, ensure_schema_upgrades
from app.models.progression import KxpLedger
from app.services.og_card import _BUNDLED_FONTS_DIR, _load_font, render_rating_og
from tests.conftest import make_image_bytes


def _create_item_chain(
    client: TestClient,
    headers: dict[str, str],
    category_name: str,
    subcategory_name: str,
    item_title: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    cat = client.post(
        "/api/v1/categories",
        json={"name": category_name},
        headers=headers,
    )
    assert cat.status_code == 201, cat.text
    cat_json = cat.json()

    sub = client.post(
        "/api/v1/subcategories",
        json={"category_id": cat_json["id"], "name": subcategory_name},
        headers=headers,
    )
    assert sub.status_code == 201, sub.text
    sub_json = sub.json()

    item = client.post(
        "/api/v1/items",
        data={
            "title": item_title,
            "description": "Regression test item description",
            "subcategory_id": sub_json["id"],
        },
        files={"photo": ("cover.png", make_image_bytes("PNG"), "image/png")},
        headers=headers,
    )
    assert item.status_code == 201, item.text
    return cat_json, sub_json, item.json()


def test_kxp_ledger_ref_id_length_and_review_like_toggle(
    client: TestClient,
    db: Session,
    regular_user: dict[str, Any],
    second_user: dict[str, Any],
) -> None:
    """KxpLedger.ref_id must fit composite 73-char 'rating_id:user_id' keys (>= 128)."""
    ref_id_col_len = KxpLedger.__table__.c.ref_id.type.length
    assert ref_id_col_len is not None
    assert ref_id_col_len >= 128

    _cat, _sub, item = _create_item_chain(
        client, regular_user["headers"], "Films", "Sci-Fi", "Interstellar"
    )

    # regular_user posts a review
    rating_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 5,
            "structure": 4,
            "meaning": 5,
            "re_experience": 5,
            "impression": 9,
            "description": "Great visual scale and score.",
        },
        headers=regular_user["headers"],
    )
    assert rating_resp.status_code == 201, rating_resp.text
    rating_id = rating_resp.json()["id"]

    # second_user likes the review -> writes composite ref_id = "{rating_id}:{user_id}" (73 chars)
    like_resp = client.post(
        f"/api/v1/ratings/{rating_id}/react",
        json={"value": 1},
        headers=second_user["headers"],
    )
    assert like_resp.status_code == 200, like_resp.text
    assert like_resp.json()["likes_count"] == 1
    assert like_resp.json()["user_reaction"] == 1

    db.expire_all()
    entries = db.scalars(
        select(KxpLedger).where(
            KxpLedger.user_id == regular_user["user"].id,
            KxpLedger.action == "reaction_received",
        )
    ).all()
    assert len(entries) == 1
    expected_ref_id = f"{rating_id}:{second_user['user'].id}"
    assert entries[0].ref_type == "reaction"
    assert entries[0].ref_id == expected_ref_id
    assert len(entries[0].ref_id) == 73
    assert len(entries[0].ref_id) <= ref_id_col_len

    # Repeating like (value=1), removing like (value=0), and liking again (value=1)
    # must not fail or duplicate ledger entries
    repeat_resp = client.post(
        f"/api/v1/ratings/{rating_id}/react",
        json={"value": 1},
        headers=second_user["headers"],
    )
    assert repeat_resp.status_code == 200, repeat_resp.text
    assert repeat_resp.json()["likes_count"] == 1
    assert repeat_resp.json()["user_reaction"] == 1

    unlike_resp = client.post(
        f"/api/v1/ratings/{rating_id}/react",
        json={"value": 0},
        headers=second_user["headers"],
    )
    assert unlike_resp.status_code == 200, unlike_resp.text
    assert unlike_resp.json()["likes_count"] == 0
    assert unlike_resp.json()["user_reaction"] == 0

    relike_resp = client.post(
        f"/api/v1/ratings/{rating_id}/react",
        json={"value": 1},
        headers=second_user["headers"],
    )
    assert relike_resp.status_code == 200, relike_resp.text
    assert relike_resp.json()["likes_count"] == 1
    assert relike_resp.json()["user_reaction"] == 1

    db.expire_all()
    entries_after = db.scalars(
        select(KxpLedger).where(
            KxpLedger.user_id == regular_user["user"].id,
            KxpLedger.action == "reaction_received",
        )
    ).all()
    assert len(entries_after) == 1


def test_moderate_edit_item_move_subcategory_and_validation(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
) -> None:
    """Moderator can move an item across categories; empty subcategory_id is ignored; invalid returns 404."""
    cat_a, sub_a, item = _create_item_chain(
        client, regular_user["headers"], "Movies", "Horror", "Alien"
    )
    cat_b = client.post(
        "/api/v1/categories",
        json={"name": "Series"},
        headers=regular_user["headers"],
    ).json()
    sub_b = client.post(
        "/api/v1/subcategories",
        json={"category_id": cat_b["id"], "name": "Sci-Fi Series"},
        headers=regular_user["headers"],
    ).json()

    # Regular user gets 403
    forbidden = client.patch(
        f"/api/v1/moderation/items/{item['id']}",
        data={"subcategory_id": sub_b["id"]},
        headers=regular_user["headers"],
    )
    assert forbidden.status_code == 403

    # Moderator moves item to a subcategory in ANOTHER category
    move_resp = client.patch(
        f"/api/v1/moderation/items/{item['id']}",
        data={"subcategory_id": sub_b["id"], "reason": "Wrong category"},
        headers=moderator_user["headers"],
    )
    assert move_resp.status_code == 200, move_resp.text
    moved = move_resp.json()
    assert moved["subcategory_id"] == sub_b["id"]
    assert moved["category_id"] == cat_b["id"]
    assert moved["category_id"] != cat_a["id"]

    # Re-fetch via GET /api/v1/items/{id} to confirm persistence & cache invalidation
    fetched = client.get(f"/api/v1/items/{item['id']}")
    assert fetched.status_code == 200, fetched.text
    fetched_json = fetched.json()
    assert fetched_json["subcategory_id"] == sub_b["id"]
    assert fetched_json["category_id"] == cat_b["id"]
    assert fetched_json["subcategory_name"] == "Sci-Fi Series"
    assert fetched_json["category_name"] == "Series"

    # Empty or whitespace subcategory_id does NOT trigger 404 and preserves current subcategory
    for empty_val in ("", "   "):
        empty_resp = client.patch(
            f"/api/v1/moderation/items/{item['id']}",
            data={"title": "Alien: Earth", "subcategory_id": empty_val},
            headers=moderator_user["headers"],
        )
        assert empty_resp.status_code == 200, empty_resp.text
        body = empty_resp.json()
        assert body["title"] == "Alien: Earth"
        assert body["subcategory_id"] == sub_b["id"]
        assert body["category_id"] == cat_b["id"]

    # Non-existent subcategory_id returns 404 "Target subcategory not found"
    missing_resp = client.patch(
        f"/api/v1/moderation/items/{item['id']}",
        data={"subcategory_id": "00000000-0000-0000-0000-000000000000"},
        headers=moderator_user["headers"],
    )
    assert missing_resp.status_code == 404
    assert missing_resp.json()["detail"] == "Target subcategory not found"


def test_ensure_schema_upgrades_sqlite_idempotent(tmp_path: Path) -> None:
    """ensure_schema_upgrades runs cleanly and idempotently on SQLite with is_sqlite guard."""
    db_file = tmp_path / "upgrade_check.sqlite"
    eng = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    try:
        Base.metadata.create_all(bind=eng)
        ensure_schema_upgrades(eng)
        ensure_schema_upgrades(eng)

        insp = inspect(eng)
        indexes = {idx["name"] for idx in insp.get_indexes("kxp_ledger")}
        assert "uq_kxp_ledger_unique_ref" in indexes
        ref_col = next(c for c in insp.get_columns("kxp_ledger") if c["name"] == "ref_id")
        assert getattr(ref_col["type"], "length", 0) >= 128
    finally:
        eng.dispose()


def test_og_bundled_fonts_loaded_and_render_cyrillic() -> None:
    """Bundled OFL fonts must load as FreeTypeFont from assets/fonts and render Cyrillic."""
    sample = "Макси — «Оценка»"
    expected_dir = _BUNDLED_FONTS_DIR.resolve()
    for role in ("display", "bold", "regular", "mono"):
        font = _load_font(32, role)
        assert isinstance(font, ImageFont.FreeTypeFont), f"Role {role} fell back to bitmap font"
        assert Path(font.path).resolve().parent == expected_dir
        bbox = font.getbbox(sample)
        assert bbox is not None
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        assert width > 0
        assert height >= 16


def test_render_rating_og_cyrillic_criteria_excerpt_and_unrated() -> None:
    """render_rating_og produces valid 1200x630 PNG for Cyrillic + 7 criteria, no excerpt, and unrated."""
    criteria = {
        "idea": 5,
        "quality": 4,
        "emotion": 5,
        "structure": 4,
        "meaning": 5,
        "re_experience": 4,
        "impression": 9,
    }
    cases = [
        dict(
            title="Астрал. Реинкарнация",
            score=21.4,
            rank="platinum",
            username="maksi",
            excerpt="Отличная атмосфера, плотный саунд-дизайн и сильная концовка.",
            category_name="Фильмы",
            subcategory_name="Ужасы",
            criteria=criteria,
        ),
        dict(
            title="Астрал. Реинкарнация",
            score=21.4,
            rank="platinum",
            username="maksi",
            excerpt=None,
            category_name="Фильмы",
            subcategory_name="Ужасы",
            criteria=criteria,
        ),
        dict(
            title="Мать. Реинкарнация",
            score=None,
            rank="unrated",
            username="kockers",
            excerpt=None,
            category_name="Фильмы",
            subcategory_name="Ужасы",
            criteria=None,
        ),
    ]
    for kwargs in cases:
        png_bytes = render_rating_og(**kwargs)
        assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
        with Image.open(BytesIO(png_bytes)) as img:
            assert img.format == "PNG"
            assert img.size == (1200, 630)


def test_og_rating_and_item_http_endpoints_including_unrated(
    client: TestClient,
    regular_user: dict[str, Any],
) -> None:
    """GET /api/v1/og/item/{id}.png (unrated & rated) and /og/rating/{id}.png return 200 1200x630 PNG."""
    _cat, _sub, item = _create_item_chain(
        client, regular_user["headers"], "Фильмы", "Ужасы", "Астрал. Реинкарнация"
    )

    # Unrated item OG card must not fail with 500
    unrated_resp = client.get(f"/api/v1/og/item/{item['id']}.png")
    assert unrated_resp.status_code == 200, unrated_resp.text
    assert unrated_resp.headers["content-type"].startswith("image/png")
    with Image.open(BytesIO(unrated_resp.content)) as img:
        assert img.format == "PNG"
        assert img.size == (1200, 630)

    # Post a Cyrillic rating
    rating_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 4,
            "structure": 4,
            "meaning": 5,
            "re_experience": 4,
            "impression": 9,
            "description": "Макси — «Оценка»: мощный хоррор.",
        },
        headers=regular_user["headers"],
    )
    assert rating_resp.status_code == 201, rating_resp.text
    rating_id = rating_resp.json()["id"]

    rating_og = client.get(f"/api/v1/og/rating/{rating_id}.png")
    assert rating_og.status_code == 200, rating_og.text
    assert rating_og.headers["content-type"].startswith("image/png")
    with Image.open(BytesIO(rating_og.content)) as img:
        assert img.format == "PNG"
        assert img.size == (1200, 630)

    rated_item_og = client.get(f"/api/v1/og/item/{item['id']}.png")
    assert rated_item_og.status_code == 200, rated_item_og.text
    assert rated_item_og.headers["content-type"].startswith("image/png")
    with Image.open(BytesIO(rated_item_og.content)) as img:
        assert img.format == "PNG"
        assert img.size == (1200, 630)


def test_current_season_user_progress_and_profile_season_stats(
    client: TestClient,
    regular_user: dict[str, Any],
    second_user: dict[str, Any],
) -> None:
    """GET /seasons/current exposes user_progress (None for guest) matching /auth/profile season_stats."""
    guest_resp = client.get("/api/v1/seasons/current")
    assert guest_resp.status_code == 200, guest_resp.text
    guest_data = guest_resp.json()
    assert guest_data["season_code"]
    assert guest_data["user_progress"] is None

    # Create item and rate it as regular_user
    _cat, _sub, item = _create_item_chain(
        client, regular_user["headers"], "Games", "RPG", "Disco Elysium"
    )
    rating_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 5,
            "structure": 5,
            "meaning": 5,
            "re_experience": 5,
            "impression": 10,
            "description": "Masterpiece interactive novel with razor-sharp writing.",
        },
        headers=regular_user["headers"],
    )
    assert rating_resp.status_code == 201, rating_resp.text

    auth_season = client.get("/api/v1/seasons/current", headers=regular_user["headers"])
    assert auth_season.status_code == 200, auth_season.text
    progress = auth_season.json()["user_progress"]
    assert progress is not None
    assert progress["season_kxp"] > 0
    assert progress["ratings_count"] >= 1
    assert progress["rank_position"] == 1
    assert progress["tier"] == "SEASON_CHAMPION"

    # /api/v1/auth/profile season_stats must match user_progress fields
    profile_resp = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert profile_resp.status_code == 200, profile_resp.text
    season_stats = profile_resp.json()["season_stats"]
    assert season_stats["season_kxp"] == progress["season_kxp"]
    assert season_stats["ratings_count"] == progress["ratings_count"]
    assert season_stats["rank_position"] == progress["rank_position"]
    assert season_stats["tier"] == progress["tier"]

    # Authenticated user without season ratings gets zero progress and tier=None
    idle_season = client.get("/api/v1/seasons/current", headers=second_user["headers"])
    assert idle_season.status_code == 200, idle_season.text
    idle_progress = idle_season.json()["user_progress"]
    assert idle_progress is not None
    assert idle_progress["season_kxp"] == 0
    assert idle_progress["ratings_count"] == 0
    assert idle_progress["tier"] is None


def test_login_recovers_missing_user_columns_when_schema_sync_disabled(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from sqlalchemy import inspect as sa_inspect, text as sa_text
    from sqlalchemy.exc import ProgrammingError
    from sqlalchemy.orm import sessionmaker

    from app.config import settings
    from app.database import (
        _build_engine,
        get_db,
        is_missing_schema_error,
        reset_schema_recovery_state,
    )
    import app.main as main_module
    from app.services.security import hash_password

    class _FakePgError(Exception):
        def __init__(self, sqlstate: str, msg: str = "column users.avatar_locked does not exist"):
            super().__init__(msg)
            self.sqlstate = sqlstate

    assert is_missing_schema_error(ProgrammingError("SELECT 1", {}, _FakePgError("42703")))
    assert is_missing_schema_error(ProgrammingError("SELECT 1", {}, _FakePgError("42P01")))
    assert not is_missing_schema_error(
        ProgrammingError("SELECT 1", {}, _FakePgError("42601", "syntax error"))
    )

    db_file = tmp_path / "legacy_login.db"
    legacy_engine = _build_engine(f"sqlite:///{db_file.as_posix()}")
    legacy_factory = sessionmaker(autocommit=False, autoflush=False, bind=legacy_engine)

    with legacy_engine.begin() as conn:
        conn.execute(
            sa_text(
                """
                CREATE TABLE users (
                    id VARCHAR(36) PRIMARY KEY,
                    username VARCHAR(64) NOT NULL UNIQUE,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL,
                    role VARCHAR(20) NOT NULL DEFAULT 'user',
                    token_valid_after DATETIME,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            sa_text(
                """
                INSERT INTO users (id, username, email, password_hash, role)
                VALUES (:id, :username, :email, :password_hash, 'user')
                """
            ),
            {
                "id": "u-legacy-1",
                "username": "legacy_user",
                "email": "legacy@example.com",
                "password_hash": hash_password("StrongPass123!"),
            },
        )

    def _override_get_db():
        db = legacy_factory()
        try:
            yield db
        finally:
            db.close()

    reset_schema_recovery_state()
    monkeypatch.setattr(settings, "RUN_SCHEMA_SYNC_ON_START", False)
    monkeypatch.setattr(main_module, "engine", legacy_engine)
    monkeypatch.setattr(main_module, "SessionLocal", legacy_factory)
    monkeypatch.setattr(main_module, "seed_database", lambda db: None)
    monkeypatch.setattr(main_module, "purge_expired_revoked_tokens", lambda db: 0)
    main_module.app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(main_module.app) as tc:
            resp = tc.post(
                "/api/v1/auth/login",
                json={"email": "legacy@example.com", "password": "StrongPass123!"},
            )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["token"]
        assert body["user"]["username"] == "legacy_user"
        assert body["user"]["avatar_locked"] is False
        assert body["user"]["bio_locked"] is False
        cols = {c["name"] for c in sa_inspect(legacy_engine).get_columns("users")}
        assert {"avatar_locked", "avatar_lock_reason", "bio_locked", "bio_lock_reason"} <= cols
    finally:
        main_module.app.dependency_overrides.pop(get_db, None)
        reset_schema_recovery_state()
        legacy_engine.dispose()
