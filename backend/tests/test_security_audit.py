import asyncio
import csv
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from typing import Any

from fastapi import HTTPException
from fastapi.testclient import TestClient
import httpx
import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import INSECURE_SECRET_KEYS, Settings, settings, validate_runtime_security
from app.models.catalog import Category, Item, Photo, Subcategory
from app.models.progression import KxpLedger
from app.models.rating import Rating
from app.models.user import RevokedToken, User
from app.routers import metadata as metadata_router_mod
from app.routers import og as og_router_mod
from app.services import metadata_lookup
from app.services.media import _validate_and_decode_rgb, delete_photo_files
from app.services.progression import award_kxp
from app.services.rate_limit import clear_memory_locks
from app.services.security import create_refresh_token, purge_expired_revoked_tokens
from tests.conftest import make_image_bytes


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_item(
    client: TestClient,
    headers: dict[str, str],
    subcategory_id: str,
    title: str = "Audit Item",
    description: str = "Valid item description.",
) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={
            "title": title,
            "description": description,
            "subcategory_id": subcategory_id,
        },
        files={"photo": ("poster.png", make_image_bytes("PNG"), "image/png")},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_rating(
    client: TestClient,
    headers: dict[str, str],
    item_id: str,
    description: str = "Solid audit review.",
) -> dict[str, Any]:
    resp = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=headers,
        json={
            "idea": 4,
            "quality": 5,
            "emotion": 4,
            "structure": 4,
            "meaning": 4,
            "re_experience": 4,
            "impression": 8,
            "description": description,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# HARD-1: Runtime SECRET_KEY validation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_secret",
    [
        "",
        "   ",
        "too-short-key-under-32-bytes",
        *sorted(INSECURE_SECRET_KEYS),
    ],
)
def test_hard1_validate_runtime_security_rejects_weak_secrets_in_production(bad_secret: str):
    cfg = Settings(APP_ENV="production", SECRET_KEY=bad_secret)
    with pytest.raises(RuntimeError, match="Unsafe SECRET_KEY"):
        validate_runtime_security(cfg)


def test_hard1_validate_runtime_security_allows_strong_production_and_dev_mode():
    strong_prod = Settings(
        APP_ENV="production",
        SECRET_KEY="a-very-strong-random-production-secret-key-64-bytes-long-xyz1234",
    )
    validate_runtime_security(strong_prod)

    weak_dev = Settings(APP_ENV="development", SECRET_KEY="secret")
    validate_runtime_security(weak_dev)


# ---------------------------------------------------------------------------
# HARD-2: TMDB Bearer auth & no exception detail leakage
# ---------------------------------------------------------------------------


def test_hard2_tmdb_uses_bearer_header_and_does_not_leak_secret_or_exception(
    monkeypatch: pytest.MonkeyPatch,
):
    secret_token = "tmdb-super-secret-bearer-token-99999"
    monkeypatch.setattr(settings, "TMDB_API_KEY", secret_token)

    captured: dict[str, Any] = {}

    class FakeSuccessClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url: str, *, headers=None, params=None):
            captured["url"] = url
            captured["headers"] = headers or {}
            captured["params"] = params or {}
            req = httpx.Request("GET", url, params=params, headers=headers)
            return httpx.Response(
                200,
                request=req,
                json={
                    "results": [
                        {
                            "media_type": "movie",
                            "title": "Dune",
                            "overview": "Sci-fi epic",
                            "poster_path": "/dune.jpg",
                            "release_date": "2021-10-22",
                        }
                    ]
                },
            )

    monkeypatch.setattr(metadata_lookup.httpx, "AsyncClient", FakeSuccessClient)
    results = asyncio.run(metadata_lookup.lookup_metadata("tmdb", "Dune"))
    assert len(results) == 1
    assert captured["headers"].get("Authorization") == f"Bearer {secret_token}"
    assert "api_key" not in captured["params"]

    class FakeErrorClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url: str, *, headers=None, params=None):
            req = httpx.Request("GET", f"{url}?leaked={secret_token}")
            resp = httpx.Response(500, request=req, text=f"upstream failed with {secret_token}")
            raise httpx.HTTPStatusError(
                f"Internal failure {secret_token}", request=req, response=resp
            )

    monkeypatch.setattr(metadata_lookup.httpx, "AsyncClient", FakeErrorClient)
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(metadata_lookup.lookup_metadata("tmdb", "Dune"))

    assert exc_info.value.status_code == 502
    assert exc_info.value.detail == "TMDB API lookup failed"
    assert secret_token not in exc_info.value.detail


def test_hard2_invalid_image_does_not_leak_internal_pillow_exception():
    with pytest.raises(HTTPException) as exc_info:
        _validate_and_decode_rgb(b"not-a-valid-image-bytes-at-all", max_mb=5)
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Invalid image file"


# ---------------------------------------------------------------------------
# HARD-3: Rate-limits, report deduplication, OG server caching
# ---------------------------------------------------------------------------


def test_hard3_rate_limits_on_login_reports_metadata_and_og(
    client: TestClient,
    regular_user: dict,
    sample_catalog: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    clear_memory_locks()
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)

    # 1. /auth/login (limit=10 per 60s)
    for i in range(10):
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": f"nobody{i}@kockers.dev", "password": "wrongpassword"},
        )
        assert resp.status_code == 401
    limited_login = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody11@kockers.dev", "password": "wrongpassword"},
    )
    assert limited_login.status_code == 429

    # 2. /reports (limit=10 per 300s) + deduplication (409)
    item = _create_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, "Report Target"
    )
    first_report = client.post(
        "/api/v1/reports",
        headers=regular_user["headers"],
        json={"target_type": "item", "target_id": item["id"], "reason": "spam"},
    )
    assert first_report.status_code == 201
    dup_report = client.post(
        "/api/v1/reports",
        headers=regular_user["headers"],
        json={"target_type": "item", "target_id": item["id"], "reason": "duplicate"},
    )
    assert dup_report.status_code == 409

    # Trigger remaining 8 requests (total 10 allowed, 11th -> 429)
    for _ in range(8):
        r = client.post(
            "/api/v1/reports",
            headers=regular_user["headers"],
            json={"target_type": "item", "target_id": "non-existent", "reason": "spam"},
        )
        assert r.status_code == 404
    limited_report = client.post(
        "/api/v1/reports",
        headers=regular_user["headers"],
        json={"target_type": "item", "target_id": "non-existent", "reason": "spam"},
    )
    assert limited_report.status_code == 429

    # 3. /metadata/lookup (limit=20 per 60s)
    async def fake_lookup(source: str, q: str):
        return []

    monkeypatch.setattr(metadata_router_mod, "lookup_metadata", fake_lookup)
    for _ in range(20):
        r = client.get(
            "/api/v1/metadata/lookup?q=akira&source=jikan",
            headers=regular_user["headers"],
        )
        assert r.status_code == 200
    limited_meta = client.get(
        "/api/v1/metadata/lookup?q=akira&source=jikan",
        headers=regular_user["headers"],
    )
    assert limited_meta.status_code == 429

    # 4. /og/user/{username}.png (limit=30 per 60s) + server-side caching
    og_router_mod._og_cache.clear()
    render_calls = 0

    def fake_render_user_og(**kwargs) -> bytes:
        nonlocal render_calls
        render_calls += 1
        return make_image_bytes("PNG", size=(100, 50))

    monkeypatch.setattr(og_router_mod, "render_user_og", fake_render_user_og)
    uname = regular_user["user"].username
    for _ in range(30):
        r = client.get(f"/api/v1/og/user/{uname}.png")
        assert r.status_code == 200
        assert r.headers["content-type"] == "image/png"
    assert render_calls == 1, "OG PNG should be served from server-side cache after first render"

    limited_og = client.get(f"/api/v1/og/user/{uname}.png")
    assert limited_og.status_code == 429


# ---------------------------------------------------------------------------
# HARD-4: Hidden content & shadowbanned author privacy
# ---------------------------------------------------------------------------


def test_hard4_hidden_rating_item_and_shadowbanned_author_leak_prevention(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    sample_catalog: dict,
):
    og_router_mod._og_cache.clear()
    item = _create_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, "Privacy Film"
    )
    rating = _create_rating(client, regular_user["headers"], item["id"], "Initial review")

    # Edit rating to generate history + add comment
    patch_r = client.patch(
        f"/api/v1/ratings/{rating['id']}",
        headers=regular_user["headers"],
        json={"description": "Edited review"},
    )
    assert patch_r.status_code == 200
    comment_r = client.post(
        f"/api/v1/ratings/{rating['id']}/comments",
        headers=second_user["headers"],
        json={"content": "Nice review"},
    )
    assert comment_r.status_code == 201

    # 1. Hidden rating -> 404 on history, comments, og/rating
    db_rating = db.get(Rating, rating["id"])
    assert db_rating is not None
    db_rating.is_hidden = True
    db.commit()

    assert client.get(f"/api/v1/ratings/{rating['id']}/history", headers=second_user["headers"]).status_code == 404
    assert client.get(f"/api/v1/ratings/{rating['id']}/comments", headers=second_user["headers"]).status_code == 404
    assert client.get(f"/api/v1/og/rating/{rating['id']}.png").status_code == 404

    # Unhide rating, hide item -> 404 on og/rating
    db_rating.is_hidden = False
    db_item = db.get(Item, item["id"])
    assert db_item is not None
    db_item.is_hidden = True
    db.commit()
    assert client.get(f"/api/v1/og/rating/{rating['id']}.png").status_code == 404

    # Unhide item, shadowban author -> 404 on history, comments, compatibility, og/user, og/rating
    db_item.is_hidden = False
    db_author = db.get(User, regular_user["user"].id)
    assert db_author is not None
    db_author.is_shadowbanned = True
    db.commit()

    uname = regular_user["user"].username
    assert client.get(f"/api/v1/ratings/{rating['id']}/history", headers=second_user["headers"]).status_code == 404
    assert client.get(f"/api/v1/ratings/{rating['id']}/comments", headers=second_user["headers"]).status_code == 404
    assert client.get(f"/api/v1/users/{uname}/compatibility", headers=second_user["headers"]).status_code == 404
    assert client.get(f"/api/v1/og/user/{uname}.png").status_code == 404
    assert client.get(f"/api/v1/og/rating/{rating['id']}.png").status_code == 404

    # GET /users/{username} returns recap=None and compatibility=None for shadowbanned user
    pub_profile = client.get(f"/api/v1/users/{uname}", headers=second_user["headers"])
    assert pub_profile.status_code == 200
    body = pub_profile.json()
    assert body["recap"] is None
    assert body["compatibility"] is None
    assert body["ratings"] == []


# ---------------------------------------------------------------------------
# HARD-5: Description cap (>5000 -> 422) & streaming remote photo limit
# ---------------------------------------------------------------------------


def test_hard5_description_length_cap_and_streaming_remote_photo_limit(
    client: TestClient,
    regular_user: dict,
    sample_catalog: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    sub_id = sample_catalog["subcategory"].id

    # Item description > 5000 -> 422
    too_long_item = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Oversized Item",
            "description": "X" * 5001,
            "subcategory_id": sub_id,
        },
        files={"photo": ("poster.png", make_image_bytes("PNG"), "image/png")},
    )
    assert too_long_item.status_code == 422

    # Rating description > 5000 -> 422
    item = _create_item(client, regular_user["headers"], sub_id, "Cap Check Item")
    too_long_rating = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 3,
            "quality": 3,
            "emotion": 3,
            "structure": 3,
            "meaning": 3,
            "re_experience": 3,
            "impression": 6,
            "description": "Y" * 5001,
        },
    )
    assert too_long_rating.status_code == 422

    # download_remote_photo streams and aborts when exceeding max_bytes (no content-length header)
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 1)
    chunks_yielded = 0

    class FakeStreamResponse:
        headers: dict[str, str] = {}

        def raise_for_status(self):
            return None

        async def aiter_bytes(self, chunk_size: int = 65536):
            nonlocal chunks_yielded
            for _ in range(50):
                chunks_yielded += 1
                yield b"A" * 128_000  # 128 KB per chunk; exceeds 1 MB after ~9 chunks

    class FakeStreamCtx:
        async def __aenter__(self):
            return FakeStreamResponse()

        async def __aexit__(self, *args):
            return False

    class FakeStreamClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        def stream(self, method: str, url: str):
            return FakeStreamCtx()

    monkeypatch.setattr(metadata_lookup.httpx, "AsyncClient", FakeStreamClient)

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(
            metadata_lookup.download_remote_photo("https://image.tmdb.org/t/p/w780/huge.jpg")
        )
    assert exc_info.value.status_code == 413
    assert chunks_yielded < 15, "Streaming download must abort early instead of reading entire body"


# ---------------------------------------------------------------------------
# MEDIUM-1 & LIGHT-1: Cookie auth isolation & 72-byte UTF-8 password cap
# ---------------------------------------------------------------------------


def test_medium1_and_light1_cookie_isolation_and_bcrypt_utf8_password_limit(
    client: TestClient, regular_user: dict
):
    # Register sets HttpOnly refresh cookie
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": "cookie_tester",
            "email": "cookie_tester@kockers.dev",
            "password": "password123",
        },
    )
    assert reg_resp.status_code == 201
    assert reg_resp.cookies.get("kockers_refresh_token")
    assert "httponly" in reg_resp.headers.get("set-cookie", "").lower()

    # Access token in refresh cookie -> 401
    access_token = regular_user["token"]
    client.cookies.clear()
    client.cookies.set("kockers_refresh_token", access_token, path="/api/v1/auth")
    assert client.post("/api/v1/auth/refresh").status_code == 401

    # Refresh token used as Bearer access token -> 401
    refresh_token, _, _ = create_refresh_token(regular_user["user"])
    me_with_refresh = client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh_token}"}
    )
    assert me_with_refresh.status_code == 401

    # Password > 72 bytes UTF-8 (37 Cyrillic chars = 74 bytes) -> 422 (not 500)
    cyrillic_74_bytes = "я" * 37
    assert len(cyrillic_74_bytes.encode("utf-8")) == 74
    reg_long_pw = client.post(
        "/api/v1/auth/register",
        json={
            "username": "cyrillic_pw_user",
            "email": "cyrillic_pw@kockers.dev",
            "password": cyrillic_74_bytes,
        },
    )
    assert reg_long_pw.status_code == 422

    change_long_pw = client.post(
        "/api/v1/auth/change-password",
        headers=regular_user["headers"],
        json={
            "current_password": regular_user["password"],
            "new_password": cyrillic_74_bytes,
        },
    )
    assert change_long_pw.status_code == 422


# ---------------------------------------------------------------------------
# MEDIUM-2 & MEDIUM-5: Security headers & TrustedHostMiddleware
# ---------------------------------------------------------------------------


def test_medium2_and_medium5_security_headers_and_trusted_host(client: TestClient):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200

    csp = resp.headers.get("content-security-policy", "")
    assert "script-src 'self';" in csp or csp.endswith("script-src 'self'")
    assert "script-src 'self' 'unsafe-inline'" not in csp
    assert resp.headers.get("permissions-policy") == "camera=(), microphone=(), geolocation=(), payment=()"
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert resp.headers.get("x-frame-options") == "DENY"

    evil_host_resp = client.get("/api/v1/health", headers={"Host": "evil.com"})
    assert evil_host_resp.status_code == 400


# ---------------------------------------------------------------------------
# MEDIUM-3: Frozen user blocked on write endpoints
# ---------------------------------------------------------------------------


def test_medium3_frozen_user_gets_403_on_write_endpoints(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    sample_catalog: dict,
):
    item = _create_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, "Freeze Test Item"
    )
    rating = _create_rating(client, regular_user["headers"], item["id"], "Before freeze")

    db_user = db.get(User, regular_user["user"].id)
    assert db_user is not None
    db_user.frozen_until = datetime.now(timezone.utc) + timedelta(days=3)
    db_user.freeze_reason = "Spam"
    db.commit()

    headers = regular_user["headers"]
    assert client.patch("/api/v1/auth/profile", headers=headers, json={"bio": "New bio"}).status_code == 403
    assert client.post(f"/api/v1/users/{second_user['user'].username}/follow", headers=headers).status_code == 403
    assert client.post(f"/api/v1/ratings/{rating['id']}/react", headers=headers, json={"value": 1}).status_code == 403
    assert (
        client.post(
            "/api/v1/reports",
            headers=headers,
            json={"target_type": "item", "target_id": item["id"], "reason": "spam"},
        ).status_code
        == 403
    )
    assert client.post(f"/api/v1/items/{item['id']}/favorite", headers=headers).status_code == 403
    assert client.delete(f"/api/v1/ratings/{rating['id']}", headers=headers).status_code == 403


# ---------------------------------------------------------------------------
# MEDIUM-4 & LIGHT-4: Moderation hierarchy, last admin, role demotion, LIKE escape
# ---------------------------------------------------------------------------


def test_medium4_and_light4_moderation_hierarchy_demotion_and_like_escape(
    client: TestClient,
    make_user,
    admin_user: dict,
    moderator_user: dict,
    regular_user: dict,
):
    second_mod = make_user("mod_two", "mod2@kockers.dev", "modpass123", "moderator")
    percent_user = make_user("100%_critic", "pct@kockers.dev", "password123", "user")

    mod_headers = moderator_user["headers"]
    admin_headers = admin_user["headers"]

    # Moderator cannot warn admin
    assert (
        client.post(
            f"/api/v1/moderation/users/{admin_user['user'].id}/warn",
            headers=mod_headers,
            json={"reason": "Test warn"},
        ).status_code
        == 403
    )

    # Moderator cannot freeze or shadowban self or another moderator
    for target_id in (moderator_user["user"].id, second_mod["user"].id):
        assert (
            client.post(
                f"/api/v1/moderation/users/{target_id}/freeze",
                headers=mod_headers,
                json={"days": 1, "reason": "Test"},
            ).status_code
            == 403
        )
        assert (
            client.post(
                f"/api/v1/moderation/users/{target_id}/shadowban",
                headers=mod_headers,
                json={"enabled": True, "reason": "Test"},
            ).status_code
            == 403
        )

    # Admin cannot demote the last admin
    demote_last = client.patch(
        f"/api/v1/moderation/users/{admin_user['user'].id}/role",
        headers=admin_headers,
        json={"role": "user", "reason": "Self demote"},
    )
    assert demote_last.status_code == 400

    # Demoting a moderator invalidates their existing tokens via token_valid_after
    assert client.get("/api/v1/auth/me", headers=second_mod["headers"]).status_code == 200
    demote_mod = client.patch(
        f"/api/v1/moderation/users/{second_mod['user'].id}/role",
        headers=admin_headers,
        json={"role": "user", "reason": "Demoted"},
    )
    assert demote_mod.status_code == 200
    assert client.get("/api/v1/auth/me", headers=second_mod["headers"]).status_code == 401

    # LIKE wildcard escaping for `%` and `_` in moderation user search
    pct_search = client.get("/api/v1/moderation/users?q=%25", headers=admin_headers)
    assert pct_search.status_code == 200
    pct_usernames = [u["username"] for u in pct_search.json()["users"]]
    assert pct_usernames == [percent_user["user"].username]

    underscore_search = client.get("/api/v1/moderation/users?q=_two", headers=admin_headers)
    assert underscore_search.status_code == 200
    assert [u["username"] for u in underscore_search.json()["users"]] == ["mod_two"]


# ---------------------------------------------------------------------------
# MEDIUM-6: CSV formula injection escaping
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "formula",
    [
        "=CMD|' /C calc'!A0",
        "+SUM(1,2)",
        "-1+1",
        "@SUM(A1:A2)",
        "\tmalicious",
        "\rmalicious",
    ],
)
def test_medium6_csv_export_escapes_formula_prefixes(
    client: TestClient,
    db: Session,
    regular_user: dict,
    sample_catalog: dict,
    formula: str,
):
    item = _create_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, f"CSV {repr(formula)}"
    )
    # Persist exact formula text directly so whitespace stripping does not remove \t / \r
    rating = Rating(
        user_id=regular_user["user"].id,
        item_id=item["id"],
        description=formula,
        idea=4,
        quality=4,
        emotion=4,
        structure=4,
        meaning=4,
        re_experience=4,
        impression=8,
        result=20.0,
        raw_result=20.0,
        penalty=0.0,
    )
    db.add(rating)
    db.commit()

    resp = client.get("/api/v1/auth/profile/export?format=csv", headers=regular_user["headers"])
    assert resp.status_code == 200
    text = resp.text.lstrip("\ufeff")
    rows = list(csv.DictReader(StringIO(text)))
    assert len(rows) == 1
    assert rows[0]["review"] == f"'{formula}"


# ---------------------------------------------------------------------------
# MEDIUM-7: KXP deduplication & idempotency
# ---------------------------------------------------------------------------


def test_medium7_award_kxp_is_idempotent_and_handles_duplicate_constraint(
    db: Session, regular_user: dict
):
    user = db.get(User, regular_user["user"].id)
    assert user is not None

    first = award_kxp(
        db,
        user,
        action="rating",
        base_amount=25,
        ref_type="item",
        ref_id="item-dup-1",
        unique_ref=True,
    )
    db.commit()
    assert first == 25
    assert user.total_kxp == 25

    # Duplicate via unique_ref=True check
    second = award_kxp(
        db,
        user,
        action="rating",
        base_amount=25,
        ref_type="item",
        ref_id="item-dup-1",
        unique_ref=True,
    )
    assert second == 0

    # Duplicate bypassing pre-check (simulates concurrent race hitting DB unique index)
    third = award_kxp(
        db,
        user,
        action="rating",
        base_amount=25,
        ref_type="item",
        ref_id="item-dup-1",
        unique_ref=False,
    )
    db.commit()
    assert third == 0
    assert user.total_kxp == 25

    ledger_count = db.scalar(
        select(func.count(KxpLedger.id)).where(
            KxpLedger.user_id == user.id,
            KxpLedger.action == "rating",
            KxpLedger.ref_type == "item",
            KxpLedger.ref_id == "item-dup-1",
        )
    )
    assert ledger_count == 1


# ---------------------------------------------------------------------------
# MEDIUM-8 & LIGHT-2: Hidden/pending filtering & list pagination
# ---------------------------------------------------------------------------


def test_medium8_and_light2_hidden_pending_filtering_and_pagination(
    client: TestClient,
    db: Session,
    regular_user: dict,
    second_user: dict,
    sample_catalog: dict,
):
    # Pending category & subcategory
    pending_cat = Category(name="Pending Cat", status="pending", is_hidden=False)
    db.add(pending_cat)
    db.flush()
    pending_sub = Subcategory(
        name="Pending Sub", category_id=pending_cat.id, status="pending", is_hidden=False
    )
    db.add(pending_sub)
    db.commit()

    assert client.get(f"/api/v1/categories/{pending_cat.id}").status_code == 404
    assert client.get(f"/api/v1/subcategories/{pending_sub.id}").status_code == 404

    # Cannot create item in pending subcategory
    create_in_pending = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Blocked Item",
            "description": "Should fail",
            "subcategory_id": pending_sub.id,
        },
        files={"photo": ("poster.png", make_image_bytes("PNG"), "image/png")},
    )
    assert create_in_pending.status_code == 404

    # Hidden item filtered in create_rating, add_item_to_collection, and get_collection
    item = _create_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, "Will Hide Item"
    )
    col_resp = client.post(
        "/api/v1/collections",
        headers=regular_user["headers"],
        json={"title": "My List", "is_public": True},
    )
    assert col_resp.status_code == 201
    col_id = col_resp.json()["id"]

    add_ok = client.post(
        f"/api/v1/collections/{col_id}/items",
        headers=regular_user["headers"],
        json={"item_id": item["id"]},
    )
    assert add_ok.status_code == 200
    assert add_ok.json()["items_count"] == 1

    # Hide item
    db_item = db.get(Item, item["id"])
    assert db_item is not None
    db_item.is_hidden = True
    db.commit()

    # Hidden item is filtered out of get_collection for regular user
    col_after_hide = client.get(f"/api/v1/collections/{col_id}", headers=regular_user["headers"])
    assert col_after_hide.status_code == 200
    assert col_after_hide.json()["items_count"] == 0
    assert col_after_hide.json()["entries"] == []

    # Cannot rate hidden item
    rate_hidden = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 4,
            "quality": 4,
            "emotion": 4,
            "structure": 4,
            "meaning": 4,
            "re_experience": 4,
            "impression": 8,
        },
    )
    assert rate_hidden.status_code == 404

    # Cannot add hidden item to another collection
    col2_id = client.post(
        "/api/v1/collections",
        headers=second_user["headers"],
        json={"title": "Other List", "is_public": True},
    ).json()["id"]
    add_hidden = client.post(
        f"/api/v1/collections/{col2_id}/items",
        headers=second_user["headers"],
        json={"item_id": item["id"]},
    )
    assert add_hidden.status_code == 404

    # LIGHT-2: Pagination (`limit`/`offset`) on collections, item ratings, and comments
    cols_page = client.get("/api/v1/collections?limit=1&offset=1")
    assert cols_page.status_code == 200
    assert len(cols_page.json()) == 1

    vis_item = _create_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, "Paginated Item"
    )
    r1 = _create_rating(client, regular_user["headers"], vis_item["id"], "First")
    _create_rating(client, second_user["headers"], vis_item["id"], "Second")
    ratings_page = client.get(f"/api/v1/items/{vis_item['id']}/ratings?limit=1&offset=1")
    assert ratings_page.status_code == 200
    assert len(ratings_page.json()) == 1

    for idx in range(3):
        c_resp = client.post(
            f"/api/v1/ratings/{r1['id']}/comments",
            headers=second_user["headers"],
            json={"content": f"Comment {idx}"},
        )
        assert c_resp.status_code == 201
    comments_page = client.get(f"/api/v1/ratings/{r1['id']}/comments?limit=2&offset=1")
    assert comments_page.status_code == 200
    assert len(comments_page.json()) == 2


# ---------------------------------------------------------------------------
# LIGHT-3: Generic 409 on email vs username conflict
# ---------------------------------------------------------------------------


def test_light3_register_conflict_returns_identical_409_message(client: TestClient):
    ok = client.post(
        "/api/v1/auth/register",
        json={
            "username": "unique_person",
            "email": "unique_person@kockers.dev",
            "password": "password123",
        },
    )
    assert ok.status_code == 201

    email_conflict = client.post(
        "/api/v1/auth/register",
        json={
            "username": "different_person",
            "email": "unique_person@kockers.dev",
            "password": "password123",
        },
    )
    username_conflict = client.post(
        "/api/v1/auth/register",
        json={
            "username": "unique_person",
            "email": "different_person@kockers.dev",
            "password": "password123",
        },
    )
    assert email_conflict.status_code == 409
    assert username_conflict.status_code == 409
    assert email_conflict.json()["detail"] == username_conflict.json()["detail"]


# ---------------------------------------------------------------------------
# LIGHT-5: Revoked tokens purge
# ---------------------------------------------------------------------------


def test_light5_purge_expired_revoked_tokens(db: Session, regular_user: dict):
    now = datetime.now(timezone.utc)
    expired = RevokedToken(
        jti="expired-jti-1",
        user_id=regular_user["user"].id,
        expires_at=now - timedelta(hours=1),
    )
    active = RevokedToken(
        jti="active-jti-1",
        user_id=regular_user["user"].id,
        expires_at=now + timedelta(hours=1),
    )
    db.add_all([expired, active])
    db.commit()

    deleted = purge_expired_revoked_tokens(db)
    assert deleted == 1
    assert db.get(RevokedToken, "expired-jti-1") is None
    assert db.get(RevokedToken, "active-jti-1") is not None


# ---------------------------------------------------------------------------
# LIGHT-6: Path traversal protection in delete_photo_files
# ---------------------------------------------------------------------------


def test_light6_delete_photo_files_ignores_path_traversal(tmp_storage: Path):
    outside_file = tmp_storage.parent / "secret_outside.txt"
    outside_file.write_text("do-not-delete", encoding="utf-8")

    inside_file = tmp_storage / "items" / "safe.png"
    inside_file.write_bytes(b"ok")

    delete_photo_files(
        path="../secret_outside.txt",
        thumbnail_path="../../secret_outside.txt",
    )
    assert outside_file.exists(), "Path traversal must never delete files outside STORAGE_DIR"

    delete_photo_files(path="items/safe.png")
    assert not inside_file.exists()
