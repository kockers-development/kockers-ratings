from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
import httpx
from PIL import Image
import pytest
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import Session

import app.main as main_module
from app.config import Settings, settings
from app.database import ensure_schema_upgrades
from app.models.catalog import Category
from app.models.moderation import AuditLog
from app.models.user import PasswordResetToken, User
from app.services import cache as cache_service
from app.services import mailer
from app.services.antispam import is_newcomer
from app.services.og_card import render_collection_og, render_site_og
from app.services.seeder import seed_database
from tests.conftest import make_image_bytes


# ---------------------------------------------------------------------------
# 1. Config, schema upgrades, and 24-hour ban removal
# ---------------------------------------------------------------------------


def test_default_settings_remove_24h_ban_and_enable_new_flags(tmp_path: Path):
    empty_env = tmp_path / ".env.empty"
    empty_env.write_text("", encoding="utf-8")
    cfg = Settings(_env_file=empty_env)
    assert cfg.TRUST_NEW_ACCOUNT_HOURS == 0
    assert cfg.TRUST_MIN_RATINGS == 0
    assert cfg.REQUIRE_REGISTRATION_APPROVAL is True
    assert cfg.RUN_SCHEMA_SYNC_ON_START is True
    assert cfg.CACHE_TTL_SECONDS == 60
    assert cfg.SMTP_PORT == 465
    assert cfg.SMTP_USE_SSL is True
    assert cfg.SMTP_USE_TLS is False


def test_is_newcomer_disabled_by_default_and_for_approved_when_hours_zero(
    db: Session,
    regular_user: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
):
    user = regular_user["user"]
    monkeypatch.setattr(settings, "TRUST_NEW_ACCOUNT_HOURS", 0)
    monkeypatch.setattr(settings, "TRUST_MIN_RATINGS", 0)
    assert is_newcomer(db, user) is False

    # Approved users are not blocked when TRUST_NEW_ACCOUNT_HOURS <= 0 even if TRUST_MIN_RATINGS > 0
    monkeypatch.setattr(settings, "TRUST_MIN_RATINGS", 3)
    assert is_newcomer(db, user) is False

    # Explicitly enabling 24h trust window still works as before
    monkeypatch.setattr(settings, "TRUST_NEW_ACCOUNT_HOURS", 24)
    assert is_newcomer(db, user) is True


def test_ensure_schema_upgrades_adds_user_approval_columns(tmp_path: Path):
    db_file = tmp_path / "legacy.db"
    eng = create_engine(f"sqlite:///{db_file.as_posix()}")
    with eng.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE users ("
                "id VARCHAR(36) PRIMARY KEY, "
                "username VARCHAR(64) NOT NULL, "
                "email VARCHAR(255) NOT NULL, "
                "password_hash VARCHAR(255) NOT NULL, "
                "role VARCHAR(20) NOT NULL DEFAULT 'user', "
                "created_at DATETIME NOT NULL)"
            )
        )
    ensure_schema_upgrades(eng)
    cols = {c["name"] for c in inspect(eng).get_columns("users")}
    eng.dispose()

    for expected_col in (
        "approval_status",
        "registration_reason",
        "rejection_reason",
        "approved_at",
        "approved_by_id",
    ):
        assert expected_col in cols


# ---------------------------------------------------------------------------
# 2. Registration approval & moderation queue
# ---------------------------------------------------------------------------


def test_registration_approval_flow_approve_and_reject(
    client: TestClient,
    db: Session,
    moderator_user: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(settings, "REQUIRE_REGISTRATION_APPROVAL", True)

    sent_events: list[tuple[str, tuple[Any, ...]]] = []

    def fake_approved(email: str, username: str) -> bool:
        sent_events.append(("approved", (email, username)))
        return True

    def fake_rejected(email: str, username: str, reason: str) -> bool:
        sent_events.append(("rejected", (email, username, reason)))
        return True

    monkeypatch.setattr("app.routers.moderation.send_registration_approved", fake_approved)
    monkeypatch.setattr("app.routers.moderation.send_registration_rejected", fake_rejected)

    # Missing or too short registration_reason -> 422
    no_reason = client.post(
        "/api/v1/auth/register",
        json={
            "username": "pending_one",
            "email": "pending1@kockers.dev",
            "password": "password123",
        },
    )
    assert no_reason.status_code == 422

    short_reason = client.post(
        "/api/v1/auth/register",
        json={
            "username": "pending_one",
            "email": "pending1@kockers.dev",
            "password": "password123",
            "registration_reason": "  hi  ",
        },
    )
    assert short_reason.status_code == 422

    # Valid registration -> 202 pending_approval, no token, no cookie
    reg_one = client.post(
        "/api/v1/auth/register",
        json={
            "username": "pending_one",
            "email": "pending1@kockers.dev",
            "password": "password123",
            "registration_reason": "Хочу оценивать фильмы и собирать коллекции.",
        },
    )
    assert reg_one.status_code == 202
    assert reg_one.json() == {
        "status": "pending_approval",
        "message": "Заявка отправлена на проверку администратору. Решение придёт на указанную почту.",
        "email": "pending1@kockers.dev",
    }
    assert "token" not in reg_one.json()
    assert not reg_one.cookies.get("kockers_refresh_token")

    reg_two = client.post(
        "/api/v1/auth/register",
        json={
            "username": "pending_two",
            "email": "pending2@kockers.dev",
            "password": "password123",
            "registration_reason": "Люблю аниме и музыку, хочу писать обзоры.",
        },
    )
    assert reg_two.status_code == 202

    # Login blocked for pending account
    pending_login = client.post(
        "/api/v1/auth/login",
        json={"email": "pending1@kockers.dev", "password": "password123"},
    )
    assert pending_login.status_code == 403

    # Moderation inbox & registrations listing show both pending accounts
    inbox = client.get("/api/v1/moderation/inbox", headers=moderator_user["headers"])
    assert inbox.status_code == 200
    inbox_data = inbox.json()
    assert inbox_data["counts"]["pending_registrations"] == 2
    assert [u["username"] for u in inbox_data["pending_registrations"]] == [
        "pending_one",
        "pending_two",
    ]

    reg_list = client.get(
        "/api/v1/moderation/registrations?status=pending",
        headers=moderator_user["headers"],
    )
    assert reg_list.status_code == 200
    assert reg_list.json()["total"] == 2

    user_one_id = inbox_data["pending_registrations"][0]["id"]
    user_two_id = inbox_data["pending_registrations"][1]["id"]

    # Even if a token is minted for a pending user, get_current_user rejects with 403
    from app.services.security import create_access_token

    u1_obj = db.get(User, user_one_id)
    assert u1_obj is not None
    minted_token, _, _ = create_access_token(u1_obj)
    assert (
        client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {minted_token}"}
        ).status_code
        == 403
    )

    # Approve user_one
    app_resp = client.post(
        f"/api/v1/moderation/users/{user_one_id}/approve",
        headers=moderator_user["headers"],
    )
    assert app_resp.status_code == 200
    assert app_resp.json() == {
        "status": "ok",
        "approval_status": "approved",
        "email_sent": True,
    }
    assert ("approved", ("pending1@kockers.dev", "pending_one")) in sent_events

    # User one can now log in
    ok_login = client.post(
        "/api/v1/auth/login",
        json={"email": "pending1@kockers.dev", "password": "password123"},
    )
    assert ok_login.status_code == 200
    assert ok_login.json()["user"]["approval_status"] == "approved"
    assert ok_login.json()["token"]

    # Reject user_two requires valid reason (>= 5 chars)
    bad_reject = client.post(
        f"/api/v1/moderation/users/{user_two_id}/reject",
        headers=moderator_user["headers"],
        json={"reason": "no"},
    )
    assert bad_reject.status_code == 422

    rej_resp = client.post(
        f"/api/v1/moderation/users/{user_two_id}/reject",
        headers=moderator_user["headers"],
        json={"reason": "Подозрение на спам-аккаунт"},
    )
    assert rej_resp.status_code == 200
    assert rej_resp.json() == {
        "status": "ok",
        "approval_status": "rejected",
        "email_sent": True,
    }
    assert (
        "rejected",
        ("pending2@kockers.dev", "pending_two", "Подозрение на спам-аккаунт"),
    ) in sent_events

    # Rejected user login returns 403 with rejection reason
    rej_login = client.post(
        "/api/v1/auth/login",
        json={"email": "pending2@kockers.dev", "password": "password123"},
    )
    assert rej_login.status_code == 403
    assert "Подозрение на спам-аккаунт" in rej_login.json()["detail"]

    # /moderation/users exposes approval fields and audit logs recorded approve_user/reject_user
    users_mod = client.get("/api/v1/moderation/users", headers=moderator_user["headers"])
    assert users_mod.status_code == 200
    by_name = {u["username"]: u for u in users_mod.json()["users"]}
    assert by_name["pending_one"]["approval_status"] == "approved"
    assert by_name["pending_two"]["approval_status"] == "rejected"
    assert by_name["pending_two"]["rejection_reason"] == "Подозрение на спам-аккаунт"

    actions = {
        a.action
        for a in db.scalars(select(AuditLog)).all()
    }
    assert "approve_user" in actions
    assert "reject_user" in actions


# ---------------------------------------------------------------------------
# 3. Mailer service (Resend, SMTP, HTML escaping, fallback)
# ---------------------------------------------------------------------------


def test_mailer_transports_and_html_escaping(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "RESEND_API_KEY", "")
    monkeypatch.setattr(settings, "SMTP_HOST", "")
    monkeypatch.setattr(settings, "SMTP_USER", "")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "")

    # Unconfigured returns False cleanly without crashing
    assert mailer.send_registration_approved("u@example.com", "user1") is False

    # Resend API transport + XSS escaping
    captured_resend: dict[str, Any] = {}

    def fake_httpx_post(url: str, *, headers=None, json=None, timeout=None):
        captured_resend["url"] = url
        captured_resend["headers"] = headers
        captured_resend["json"] = json
        captured_resend["timeout"] = timeout
        req = httpx.Request("POST", url)
        return httpx.Response(200, request=req, json={"id": "email_123"})

    monkeypatch.setattr(settings, "RESEND_API_KEY", "re_test_key_123")
    monkeypatch.setattr(mailer.httpx, "post", fake_httpx_post)

    ok = mailer.send_registration_rejected(
        "target@example.com",
        "<script>alert(1)</script>",
        "Причина: <img src=x onerror=alert(1)>",
    )
    assert ok is True
    assert captured_resend["url"] == "https://api.resend.com/emails"
    assert captured_resend["headers"]["Authorization"] == "Bearer re_test_key_123"
    assert captured_resend["timeout"] == 10.0
    html_out = captured_resend["json"]["html"]
    assert "<script>" not in html_out
    assert "<img src=x" not in html_out
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_out
    assert "#F3F6FF" in html_out
    assert "#1646CE" in html_out
    assert "#FF4D8D" in html_out
    assert "logo-email.png" in html_out
    assert "KOCKERS RATINGS" in html_out

    # SMTP SSL transport
    monkeypatch.setattr(settings, "RESEND_API_KEY", "")
    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.example.com")
    monkeypatch.setattr(settings, "SMTP_PORT", 465)
    monkeypatch.setattr(settings, "SMTP_USER", "noreply@example.com")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "secret")
    monkeypatch.setattr(settings, "SMTP_USE_SSL", True)
    monkeypatch.setattr(settings, "SMTP_USE_TLS", False)

    smtp_calls: list[tuple[str, Any]] = []

    class FakeSMTPSSL:
        def __init__(self, host, port, timeout=None):
            smtp_calls.append(("init_ssl", (host, port, timeout)))

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def login(self, user, password):
            smtp_calls.append(("login", (user, password)))

        def send_message(self, msg):
            smtp_calls.append(("send_message", msg["To"]))

    monkeypatch.setattr(mailer.smtplib, "SMTP_SSL", FakeSMTPSSL)
    assert (
        mailer.send_password_reset(
            "reset@example.com",
            "critic",
            "https://kockers.app/reset-password?token=abc",
        )
        is True
    )
    assert ("login", ("noreply@example.com", "secret")) in smtp_calls
    assert ("send_message", "reset@example.com") in smtp_calls


# ---------------------------------------------------------------------------
# 4. Forgot / Reset Password flow
# ---------------------------------------------------------------------------


def test_password_reset_flow_and_token_invalidation(
    client: TestClient,
    db: Session,
    regular_user: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
):
    sent_reset_urls: list[tuple[str, str]] = []

    def fake_send_reset(email: str, username: str, reset_url: str) -> bool:
        sent_reset_urls.append((email, reset_url))
        return True

    monkeypatch.setattr("app.routers.auth.send_password_reset", fake_send_reset)

    # Unknown email still returns generic 200 without creating tokens
    unknown_resp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nobody@kockers.dev"},
    )
    assert unknown_resp.status_code == 200
    assert sent_reset_urls == []

    # Valid user receives reset email and SHA-256 hash is stored
    forgot_resp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": regular_user["user"].email.upper()},
    )
    assert forgot_resp.status_code == 200
    assert len(sent_reset_urls) == 1
    sent_email, reset_url = sent_reset_urls[0]
    assert sent_email == regular_user["user"].email
    assert "/reset-password?token=" in reset_url
    raw_token = reset_url.split("token=")[1]
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    db_token = db.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
    )
    assert db_token is not None
    assert db_token.used_at is None

    # Authenticated request-password-reset also works
    assert client.post("/api/v1/auth/request-password-reset").status_code == 401
    auth_req = client.post(
        "/api/v1/auth/request-password-reset", headers=regular_user["headers"]
    )
    assert auth_req.status_code == 200
    assert auth_req.json()["email_sent"] is True
    assert len(sent_reset_urls) == 2
    second_raw_token = sent_reset_urls[1][1].split("token=")[1]

    # Reset password using first token
    reset_resp = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_token, "new_password": "newStrongPassword99"},
    )
    assert reset_resp.status_code == 200

    # Prior access token is invalidated via token_valid_after
    assert (
        client.get("/api/v1/auth/me", headers=regular_user["headers"]).status_code
        == 401
    )

    # Reusing the same reset token or earlier unused reset token fails with 400
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": raw_token, "new_password": "anotherPassword123"},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": second_raw_token, "new_password": "anotherPassword123"},
        ).status_code
        == 400
    )

    # Expired token fails with 400
    expired_raw = "expired-reset-token-0123456789"
    db.add(
        PasswordResetToken(
            user_id=regular_user["user"].id,
            token_hash=hashlib.sha256(expired_raw.encode("utf-8")).hexdigest(),
            expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        )
    )
    db.commit()
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": expired_raw, "new_password": "anotherPassword123"},
        ).status_code
        == 400
    )

    # Login works with new password and rejects old password
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": regular_user["user"].email, "password": regular_user["password"]},
        ).status_code
        == 401
    )
    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": regular_user["user"].email, "password": "newStrongPassword99"},
    )
    assert new_login.status_code == 200


# ---------------------------------------------------------------------------
# 5. Cache headers, invalidation, seeder early exit, schema sync toggle
# ---------------------------------------------------------------------------


def test_cache_headers_and_invalidation(
    client: TestClient,
    regular_user: dict[str, Any],
    sample_catalog: dict[str, Any],
):
    cache_service.clear_cache()

    anon_cats = client.get("/api/v1/categories")
    assert anon_cats.status_code == 200
    assert anon_cats.headers["cache-control"] == "public, s-maxage=30, stale-while-revalidate=120"
    assert "Authorization" in anon_cats.headers["vary"]
    assert len(anon_cats.json()) == 1
    assert cache_service.cache_get_json("categories:list") is not None

    auth_cats = client.get("/api/v1/categories", headers=regular_user["headers"])
    assert auth_cats.status_code == 200
    assert auth_cats.headers["cache-control"] == "private, no-store"
    assert "Authorization" in auth_cats.headers["vary"]

    # Creating a category invalidates cached list
    created_cat = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Anime"},
    )
    assert created_cat.status_code == 201
    after_cats = client.get("/api/v1/categories")
    assert len(after_cats.json()) == 2

    # Popular item caches None cleanly and invalidates on item creation
    assert client.get("/api/v1/items/popular").json() is None
    item_resp = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Cached Item",
            "description": "Cache invalidation check",
            "subcategory_id": sample_catalog["subcategory"].id,
        },
        files={"photo": ("cover.png", make_image_bytes("PNG"), "image/png")},
    )
    assert item_resp.status_code == 201
    pop = client.get("/api/v1/items/popular")
    assert pop.status_code == 200
    assert pop.json()["id"] == item_resp.json()["id"]
    assert pop.json()["is_favorite"] is False

    # Toggling favorite invalidates per-user popular cache
    pop_auth_before = client.get("/api/v1/items/popular", headers=regular_user["headers"])
    assert pop_auth_before.json()["is_favorite"] is False
    assert (
        client.post(
            f"/api/v1/items/{item_resp.json()['id']}/favorite",
            headers=regular_user["headers"],
        ).status_code
        == 200
    )
    pop_auth_after = client.get("/api/v1/items/popular", headers=regular_user["headers"])
    assert pop_auth_after.json()["is_favorite"] is True


def test_seeder_early_exit_skips_extra_queries(
    db: Session, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(settings, "SEED_CATALOG_ON_START", True)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", None)
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", None)

    seed_database(db)
    assert len(db.scalars(select(Category)).all()) == 4

    executed_sql: list[str] = []
    orig_scalar = db.scalar

    def counting_scalar(statement, *args, **kwargs):
        executed_sql.append(str(statement))
        return orig_scalar(statement, *args, **kwargs)

    monkeypatch.setattr(db, "scalar", counting_scalar)
    seed_database(db)
    assert len(executed_sql) == 1


def test_lifespan_respects_run_schema_sync_on_start_false(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(settings, "RUN_SCHEMA_SYNC_ON_START", False)
    called = {"create_all": False, "upgrade": False}

    def fail_create_all(*args, **kwargs):
        called["create_all"] = True

    def fail_upgrade(*args, **kwargs):
        called["upgrade"] = True

    monkeypatch.setattr(main_module.Base.metadata, "create_all", fail_create_all)
    monkeypatch.setattr(main_module, "ensure_schema_upgrades", fail_upgrade)
    monkeypatch.setattr(main_module, "seed_database", lambda db: None)
    monkeypatch.setattr(main_module, "purge_expired_revoked_tokens", lambda db: 0)

    with TestClient(main_module.app):
        pass

    assert called == {"create_all": False, "upgrade": False}


# ---------------------------------------------------------------------------
# 6. OG cards (site, collection), OG HTML preview, bot fallback, vercel.json
# ---------------------------------------------------------------------------


def test_og_site_collection_preview_and_vercel_bot_fallback(
    client: TestClient,
    regular_user: dict[str, Any],
    sample_catalog: dict[str, Any],
    db_session_factory,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    cat = sample_catalog["category"]
    sub = sample_catalog["subcategory"]

    item_resp = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Dune Part Two",
            "description": "**Эпическая** _фантастика_ с мощным звуком",
            "subcategory_id": sub.id,
        },
        files={"photo": ("dune.png", make_image_bytes("PNG"), "image/png")},
    )
    assert item_resp.status_code == 201
    item = item_resp.json()

    rate_resp = client.post(
        f"/api/v1/items/{item['id']}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 5,
            "structure": 5,
            "meaning": 5,
            "re_experience": 5,
            "impression": 10,
            "description": "**Шедевр** визуала",
        },
    )
    assert rate_resp.status_code == 201
    rating = rate_resp.json()

    pub_col = client.post(
        "/api/v1/collections",
        headers=regular_user["headers"],
        json={
            "title": "Лучшее кино",
            "description": "**Топ** подборки года",
            "is_public": True,
            "kind": "tierlist",
        },
    )
    assert pub_col.status_code == 201
    pub_col_id = pub_col.json()["id"]
    assert (
        client.post(
            f"/api/v1/collections/{pub_col_id}/items",
            headers=regular_user["headers"],
            json={"item_id": item["id"], "tier_label": "S"},
        ).status_code
        == 200
    )

    priv_col = client.post(
        "/api/v1/collections",
        headers=regular_user["headers"],
        json={"title": "Секретный список", "is_public": False, "kind": "list"},
    )
    assert priv_col.status_code == 201
    priv_col_id = priv_col.json()["id"]

    # Render unit checks (1200x630 PNG)
    for png_bytes in (
        render_site_og(),
        render_site_og(title="Фильмы", subtitle="Каталог"),
        render_collection_og("Лучшее кино", "critic", 3, kind="tierlist", description="Топ"),
    ):
        with Image.open(BytesIO(png_bytes)) as img:
            assert img.format == "PNG"
            assert img.size == (1200, 630)

    # HTTP endpoints: site.png & collection/{id}.png
    site_png = client.get("/api/v1/og/site.png")
    assert site_png.status_code == 200
    assert site_png.headers["content-type"] == "image/png"
    with Image.open(BytesIO(site_png.content)) as img:
        assert img.size == (1200, 630)

    col_png = client.get(f"/api/v1/og/collection/{pub_col_id}.png")
    assert col_png.status_code == 200
    assert col_png.headers["content-type"] == "image/png"
    with Image.open(BytesIO(col_png.content)) as img:
        assert img.size == (1200, 630)

    # Private collection OG image is 404
    assert client.get(f"/api/v1/og/collection/{priv_col_id}.png").status_code == 404

    # OG preview HTML endpoint for all link types
    cases = [
        ("/", "/api/v1/og/site.png", "Kockers Ratings"),
        (f"/categories/{cat.id}", "/api/v1/og/site.png?title=Films", "Films"),
        (f"/categories/{cat.id}/{sub.id}", "/api/v1/og/site.png?title=Thriller", "Thriller"),
        (f"/categories/{cat.id}/{sub.id}/{item['id']}/rate", f"/api/v1/og/item/{item['id']}.png", "Dune Part Two"),
        (f"/u/{regular_user['user'].username}", f"/api/v1/og/user/{regular_user['user'].username}.png", regular_user["user"].username),
        (f"/share/rating/{rating['id']}", f"/api/v1/og/rating/{rating['id']}.png", "Dune Part Two"),
        (f"/collections/{pub_col_id}", f"/api/v1/og/collection/{pub_col_id}.png", "Лучшее кино"),
    ]
    for path, expected_img_part, expected_title_part in cases:
        prev = client.get("/api/v1/og/preview", params={"path": path})
        assert prev.status_code == 200
        body = prev.text
        assert expected_img_part in body
        assert expected_title_part in body
        assert 'property="og:image:width" content="1200"' in body
        assert 'property="og:image:height" content="630"' in body
        assert 'name="twitter:card" content="summary_large_image"' in body
        assert "**" not in body

    # Private collection preview falls back to site OG without leaking private title
    priv_prev = client.get("/api/v1/og/preview", params={"path": f"/collections/{priv_col_id}"})
    assert priv_prev.status_code == 200
    assert "Секретный список" not in priv_prev.text
    assert "/api/v1/og/site.png" in priv_prev.text

    # Vercel serverless catch-all fallback (when frontend/dist is missing)
    monkeypatch.setattr(main_module, "FRONTEND_DIST_DIR", tmp_path / "missing_dist")
    monkeypatch.setattr(main_module, "SessionLocal", db_session_factory)
    bot_resp = client.get(f"/collections/{pub_col_id}")
    assert bot_resp.status_code == 200
    assert f"/api/v1/og/collection/{pub_col_id}.png" in bot_resp.text
    assert client.get("/api/v1/unknown-endpoint").status_code == 404

    # vercel.json bot rewrite precedes catch-all frontend rewrite
    vercel_path = Path(__file__).resolve().parents[2] / "vercel.json"
    vercel_cfg = json.loads(vercel_path.read_text(encoding="utf-8"))
    rewrites = vercel_cfg["rewrites"]
    bot_idx = next(
        i
        for i, r in enumerate(rewrites)
        if r.get("destination") == {"service": "backend"}
        and any("TelegramBot" in h.get("value", "") for h in r.get("has", []))
    )
    fe_idx = next(
        i
        for i, r in enumerate(rewrites)
        if r.get("source") == "/(.*)" and r.get("destination") == {"service": "frontend"}
    )
    assert bot_idx < fe_idx
