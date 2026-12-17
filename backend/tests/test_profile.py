from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image
import pytest
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.database import _build_engine, ensure_schema_upgrades
from app.models.catalog import Category, Item, Photo, Subcategory
from app.services.media import delete_avatar_file
from tests.conftest import make_image_bytes


def test_ensure_schema_upgrades_migrates_legacy_users_table(tmp_path: Path):
    db_file = tmp_path / "legacy.db"
    legacy_engine = _build_engine(f"sqlite:///{db_file.as_posix()}")

    # Safe when users table does not exist yet
    ensure_schema_upgrades(legacy_engine)

    with legacy_engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE users (
                    id VARCHAR(36) PRIMARY KEY,
                    username VARCHAR(64) NOT NULL,
                    email VARCHAR(255) NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    role VARCHAR(20) NOT NULL DEFAULT 'user',
                    token_valid_after DATETIME NULL,
                    created_at DATETIME NOT NULL
                )
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO users (id, username, email, password_hash, role, created_at)
                VALUES ('u1', 'legacy_user', 'legacy@kockers.dev', 'hash', 'user', '2026-01-01 00:00:00')
                """
            )
        )

    ensure_schema_upgrades(legacy_engine)
    # Idempotent second invocation
    ensure_schema_upgrades(legacy_engine)

    inspector = inspect(legacy_engine)
    cols = {col["name"] for col in inspector.get_columns("users")}
    assert {"bio", "avatar_url", "card_theme"}.issubset(cols)

    with legacy_engine.connect() as conn:
        row = conn.execute(
            text("SELECT username, bio, avatar_url, card_theme FROM users WHERE id = 'u1'")
        ).one()
        assert row.username == "legacy_user"
        assert row.bio is None
        assert row.avatar_url is None
        assert row.card_theme == "diamond"

    legacy_engine.dispose()


def test_extended_profile_stats_and_created_items(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    sample_catalog: dict,
):
    music_cat = Category(name="Music")
    db.add(music_cat)
    db.flush()
    rock_sub = Subcategory(name="Rock", category_id=music_cat.id)
    db.add(rock_sub)

    photo_a = Photo(path="items/a.png", thumbnail_path="items/thumbnails/a.jpg")
    photo_b = Photo(path="items/b.png", thumbnail_path="items/thumbnails/b.jpg")
    photo_c = Photo(path="items/c.png", thumbnail_path="items/thumbnails/c.jpg")
    db.add_all([photo_a, photo_b, photo_c])
    db.flush()

    item_film = Item(
        title="Created By Regular",
        description="First item",
        subcategory_id=sample_catalog["subcategory"].id,
        photo_id=photo_a.id,
        created_by=regular_user["user"].id,
    )
    item_rock_1 = Item(
        title="Created By Second 1",
        description="Rock 1",
        subcategory_id=rock_sub.id,
        photo_id=photo_b.id,
        created_by=second_user["user"].id,
    )
    item_rock_2 = Item(
        title="Created By Second 2",
        description="Rock 2",
        subcategory_id=rock_sub.id,
        photo_id=photo_c.id,
        created_by=second_user["user"].id,
    )
    db.add_all([item_film, item_rock_1, item_rock_2])
    db.commit()

    # Rating 1: diamond (25.0) with review on Film
    r1 = client.post(
        f"/api/v1/items/{item_film.id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 5,
            "structure": 5,
            "meaning": 5,
            "re_experience": 5,
            "impression": 10,
            "description": "Absolute cinema.",
        },
    )
    assert r1.status_code == 201

    # Rating 2: dirt (1.0 in v2.3 with penalty) without review on Music
    r2 = client.post(
        f"/api/v1/items/{item_rock_1.id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 1,
            "quality": 1,
            "emotion": 1,
            "structure": 1,
            "meaning": 1,
            "re_experience": 1,
            "impression": 1,
            "description": "   ",
        },
    )
    assert r2.status_code == 201

    # Rating 3: gold (15.8) with review on Music (makes Music top_category: 2 vs 1)
    r3 = client.post(
        f"/api/v1/items/{item_rock_2.id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 3,
            "quality": 3,
            "emotion": 3,
            "structure": 3,
            "meaning": 3,
            "re_experience": 3,
            "impression": 10,
            "description": "Solid groove.",
        },
    )
    assert r3.status_code == 201

    resp = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert resp.status_code == 200
    data = resp.json()

    stats = data["stats"]
    assert stats["ratings_count"] == 3
    assert stats["created_items_count"] == 1
    assert stats["reviews_written_count"] == 2
    assert stats["highest_score"] == 25.0
    assert stats["lowest_score"] == 1.0
    assert stats["avg_score_given"] == 13.93
    assert stats["tier_distribution"] == {
        "diamond": 1,
        "platinum": 0,
        "gold": 1,
        "silver": 0,
        "bronze": 0,
        "dirt": 1,
    }
    assert stats["avg_attributes"] == {
        "idea": 3.0,
        "quality": 3.0,
        "emotion": 3.0,
        "structure": 3.0,
        "meaning": 3.0,
        "re_experience": 3.0,
        "impression": 7.0,
    }
    assert stats["top_category"] == "Music"

    assert len(data["created_items"]) == 1
    assert data["created_items"][0]["id"] == item_film.id
    assert data["created_items"][0]["title"] == "Created By Regular"


def test_patch_profile_partial_updates_clearing_and_validation(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
):
    # Set bio and card_theme
    resp = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"bio": "  Underground film critic  ", "card_theme": "gold"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["bio"] == "Underground film critic"
    assert body["card_theme"] == "gold"
    assert body["username"] == regular_user["user"].username

    # Update only username -> bio and card_theme preserved
    resp2 = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"username": "  FreshCritic  "},
    )
    assert resp2.status_code == 200
    body2 = resp2.json()
    assert body2["username"] == "FreshCritic"
    assert body2["bio"] == "Underground film critic"
    assert body2["card_theme"] == "gold"

    # Keep own username with different casing -> allowed
    resp_case = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"username": "freshcritic"},
    )
    assert resp_case.status_code == 200
    assert resp_case.json()["username"] == "freshcritic"

    # Clear bio explicitly with null
    resp_clear_null = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"bio": None},
    )
    assert resp_clear_null.status_code == 200
    assert resp_clear_null.json()["bio"] is None
    assert resp_clear_null.json()["card_theme"] == "gold"

    # Set bio again then clear with empty string
    client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"bio": "Temp bio"},
    )
    resp_clear_empty = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"bio": "   "},
    )
    assert resp_clear_empty.status_code == 200
    assert resp_clear_empty.json()["bio"] is None

    # Conflict with another user's username (case-insensitive)
    conflict = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"username": second_user["user"].username.upper()},
    )
    assert conflict.status_code == 409
    assert conflict.json()["detail"] == "Username is already taken"


@pytest.mark.parametrize(
    "payload",
    [
        {"username": "x"},
        {"username": "a" * 65},
        {"username": None},
        {"bio": "b" * 281},
        {"card_theme": "emerald"},
        {"card_theme": None},
    ],
)
def test_patch_profile_validation_errors(
    client: TestClient, regular_user: dict, payload: dict
):
    resp = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json=payload,
    )
    assert resp.status_code == 422


def test_avatar_upload_crops_to_320_square_replaces_and_deletes(
    client: TestClient,
    regular_user: dict,
    tmp_storage: Path,
):
    # Upload non-square RGBA PNG
    png_bytes = make_image_bytes("PNG", size=(800, 400), color=(255, 60, 120, 200), mode="RGBA")
    upload_1 = client.post(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
        files={"file": ("avatar.png", png_bytes, "image/png")},
    )
    assert upload_1.status_code == 200
    avatar_url_1 = upload_1.json()["avatar_url"]
    assert avatar_url_1 is not None
    assert avatar_url_1.startswith("/storage/avatars/")
    assert avatar_url_1.endswith(".webp")

    file_1 = tmp_storage / "avatars" / avatar_url_1.split("/")[-1]
    assert file_1.is_file()

    with Image.open(BytesIO(file_1.read_bytes())) as saved_img:
        assert saved_img.format == "WEBP"
        assert saved_img.mode == "RGB"
        assert saved_img.size == (320, 320)

    # Served over /storage
    served = client.get(avatar_url_1)
    assert served.status_code == 200

    # Replace with WEBP -> old avatar deleted
    webp_bytes = make_image_bytes("WEBP", size=(400, 700), color=(30, 180, 220), mode="RGB")
    upload_2 = client.post(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
        files={"file": ("avatar.webp", webp_bytes, "image/webp")},
    )
    assert upload_2.status_code == 200
    avatar_url_2 = upload_2.json()["avatar_url"]
    assert avatar_url_2 != avatar_url_1
    file_2 = tmp_storage / "avatars" / avatar_url_2.split("/")[-1]
    assert file_2.is_file()
    assert not file_1.exists()

    # Delete avatar
    delete_resp = client.delete(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["avatar_url"] is None
    assert not file_2.exists()

    # Idempotent delete when no avatar
    delete_again = client.delete(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
    )
    assert delete_again.status_code == 200
    assert delete_again.json()["avatar_url"] is None


def test_avatar_upload_rejects_invalid_and_oversized_and_prevents_traversal(
    client: TestClient,
    regular_user: dict,
    tmp_storage: Path,
):
    # Invalid format
    bad = client.post(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
        files={"file": ("notes.txt", b"not an image", "text/plain")},
    )
    assert bad.status_code == 400

    # Empty file
    empty = client.post(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
        files={"file": ("empty.jpg", b"", "image/jpeg")},
    )
    assert empty.status_code == 400

    # Oversized > 5 MB
    oversized = client.post(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
        files={"file": ("huge.jpg", b"x" * (5 * 1024 * 1024 + 1), "image/jpeg")},
    )
    assert oversized.status_code == 413

    # Path traversal protection in delete_avatar_file
    victim = tmp_storage / "items" / "keep_me.jpg"
    victim.write_bytes(b"precious")
    delete_avatar_file("/storage/avatars/../items/keep_me.jpg")
    delete_avatar_file("/storage/avatars/..\\items\\keep_me.jpg")
    assert victim.is_file()


def test_change_password_validation_token_rotation_and_relogin(
    client: TestClient,
    regular_user: dict,
):
    email = regular_user["user"].email
    old_password = regular_user["password"]

    # Issue a second active session token
    login_other = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": old_password},
    )
    assert login_other.status_code == 200
    other_token = login_other.json()["token"]

    # Wrong current password
    wrong_cur = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": "wrong_password", "new_password": "new_password_123"},
    )
    assert wrong_cur.status_code == 400
    assert wrong_cur.json()["detail"] == "Current password is incorrect"

    # Same new password
    same_pw = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": old_password, "new_password": old_password},
    )
    assert same_pw.status_code == 400
    assert (
        same_pw.json()["detail"]
        == "New password must be different from the current password"
    )

    # Too short new password
    short_pw = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": old_password, "new_password": "short"},
    )
    assert short_pw.status_code == 422

    # Valid password change
    changed = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": old_password, "new_password": "brand_new_pass_99"},
    )
    assert changed.status_code == 200
    new_payload = changed.json()
    new_token = new_payload["token"]
    assert new_token
    assert new_token != regular_user["token"]
    assert new_payload["user"]["id"] == regular_user["user"].id

    # New token works immediately
    me_new = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {new_token}"},
    )
    assert me_new.status_code == 200
    assert me_new.json()["id"] == regular_user["user"].id

    # Current and prior tokens are invalidated
    assert client.get("/api/v1/auth/me", headers=regular_user["headers"]).status_code == 401
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {other_token}"},
        ).status_code
        == 401
    )

    # Old password fails, new password succeeds
    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": old_password},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "brand_new_pass_99"},
    )
    assert new_login.status_code == 200


def test_profile_endpoints_require_authentication(client: TestClient):
    assert client.patch("/api/v1/auth/profile", json={"bio": "hi"}).status_code == 401
    assert (
        client.post(
            "/api/v1/auth/profile/avatar",
            files={"file": ("a.png", make_image_bytes("PNG"), "image/png")},
        ).status_code
        == 401
    )
    assert client.delete("/api/v1/auth/profile/avatar").status_code == 401
    assert (
        client.post(
            "/api/v1/auth/change-password",
            json={"current_password": "password123", "new_password": "new_password_123"},
        ).status_code
        == 401
    )


def test_empty_profile_stats_defaults(client: TestClient, regular_user: dict):
    resp = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert resp.status_code == 200
    body = resp.json()

    assert body["user"]["bio"] is None
    assert body["user"]["avatar_url"] is None
    assert body["user"]["card_theme"] == "diamond"
    assert body["ratings"] == []
    assert body["favorites"] == []
    assert body["created_items"] == []

    stats = body["stats"]
    assert stats["ratings_count"] == 0
    assert stats["avg_score_given"] == 0.0
    assert stats["favorites_count"] == 0
    assert stats["created_items_count"] == 0
    assert stats["reviews_written_count"] == 0
    assert stats["highest_score"] is None
    assert stats["lowest_score"] is None
    assert stats["top_category"] is None
    assert stats["tier_distribution"] == {
        "diamond": 0,
        "platinum": 0,
        "gold": 0,
        "silver": 0,
        "bronze": 0,
        "dirt": 0,
    }
    assert stats["avg_attributes"] == {
        "idea": 0.0,
        "quality": 0.0,
        "emotion": 0.0,
        "structure": 0.0,
        "meaning": 0.0,
        "re_experience": 0.0,
        "impression": 0.0,
    }


def test_patch_profile_noop_boundary_lengths_and_theme_normalization(
    client: TestClient, regular_user: dict
):
    # Whitespace-only username rejected
    ws = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"username": "    "},
    )
    assert ws.status_code == 422

    # Boundary lengths: 2-char username, 280-char bio, uppercase theme with spaces
    max_bio = "b" * 280
    resp = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"username": "ok", "bio": max_bio, "card_theme": "  PLATINUM  "},
    )
    assert resp.status_code == 200
    assert resp.json()["username"] == "ok"
    assert resp.json()["bio"] == max_bio
    assert resp.json()["card_theme"] == "platinum"

    # 64-char username allowed
    long_name = "u" * 64
    resp_64 = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"username": long_name},
    )
    assert resp_64.status_code == 200
    assert resp_64.json()["username"] == long_name

    # Empty JSON object is a safe no-op
    noop = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={},
    )
    assert noop.status_code == 200
    assert noop.json()["username"] == long_name
    assert noop.json()["bio"] == max_bio
    assert noop.json()["card_theme"] == "platinum"

    # All 6 allowed card themes work
    for theme in ("diamond", "platinum", "gold", "silver", "bronze", "dirt"):
        res = client.patch(
            "/api/v1/auth/profile",
            headers=regular_user["headers"],
            json={"card_theme": theme},
        )
        assert res.status_code == 200
        assert res.json()["card_theme"] == theme


def test_avatar_failed_upload_preserves_existing_avatar_and_palette_png_works(
    client: TestClient,
    regular_user: dict,
    tmp_storage: Path,
):
    # Upload palette PNG with transparency (mode="P")
    pal_img = Image.new("P", (180, 300), color=0)
    pal_img.putpalette([255, 0, 0, 0, 255, 0] + [0] * (254 * 3))
    pal_buf = BytesIO()
    pal_img.save(pal_buf, format="PNG", transparency=0)
    pal_bytes = pal_buf.getvalue()

    initial = client.post(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
        files={"file": ("palette.png", pal_bytes, "image/png")},
    )
    assert initial.status_code == 200
    kept_url = initial.json()["avatar_url"]
    assert kept_url is not None
    kept_file = tmp_storage / "avatars" / kept_url.split("/")[-1]
    assert kept_file.is_file()

    # Corrupted JPEG, SVG, and unsupported GIF must fail with 400 and keep existing avatar intact
    gif_buf = BytesIO()
    Image.new("RGB", (64, 64), (10, 20, 30)).save(gif_buf, format="GIF")
    bad_uploads = [
        ("corrupt.jpg", b"\xff\xd8\xffcorrupted-bytes", "image/jpeg"),
        (
            "xss.svg",
            b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>",
            "image/svg+xml",
        ),
        ("anim.gif", gif_buf.getvalue(), "image/gif"),
    ]
    for filename, payload, mime in bad_uploads:
        resp = client.post(
            "/api/v1/auth/profile/avatar",
            headers=regular_user["headers"],
            files={"file": (filename, payload, mime)},
        )
        assert resp.status_code == 400

    # Existing avatar is untouched on disk and in /me + /profile
    assert kept_file.is_file()
    me = client.get("/api/v1/auth/me", headers=regular_user["headers"])
    assert me.status_code == 200
    assert me.json()["avatar_url"] == kept_url

    prof = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert prof.status_code == 200
    assert prof.json()["user"]["avatar_url"] == kept_url


def test_change_password_extra_validation_and_chained_rotation(
    client: TestClient, regular_user: dict
):
    old_pw = regular_user["password"]

    # Empty current_password -> 422
    empty_cur = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": "", "new_password": "valid_new_pass_1"},
    )
    assert empty_cur.status_code == 422

    # Overly long new_password (>128 chars) -> 422
    too_long = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": old_pw, "new_password": "x" * 129},
    )
    assert too_long.status_code == 422

    # Chained password change using rotated token
    first = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={"current_password": old_pw, "new_password": "rotated_pass_1"},
    )
    assert first.status_code == 200
    token_1 = first.json()["token"]

    second = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {token_1}"},
        json={"current_password": "rotated_pass_1", "new_password": "rotated_pass_2"},
    )
    assert second.status_code == 200
    token_2 = second.json()["token"]
    assert token_2 != token_1
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_1}"}).status_code
        == 401
    )
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_2}"}).status_code
        == 200
    )
