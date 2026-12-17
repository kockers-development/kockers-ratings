from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app import database
from app.config import settings
from app.database import get_db
from app.main import app as fastapi_app
from app.models.monitoring import ErrorAlertDedup
from app.services import error_alerts, mailer
from app.services.rate_limit import clear_memory_locks


@pytest.fixture(autouse=True)
def reset_alert_memory_between_tests():
    error_alerts.clear_error_alert_memory()
    yield
    error_alerts.clear_error_alert_memory()


def _enable_prod_alerts(
    monkeypatch: pytest.MonkeyPatch,
    db_session_factory: sessionmaker[Session],
    sent_emails: list[dict[str, Any]],
) -> None:
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "ERROR_ALERTS_ENABLED", True)
    monkeypatch.setattr(settings, "RESEND_API_KEY", "re_test_key")
    monkeypatch.setattr(settings, "ERROR_ALERT_DEDUP_SECONDS", 900)
    monkeypatch.setattr(settings, "ERROR_ALERT_TIMEOUT_SECONDS", 4.0)
    monkeypatch.setattr(settings, "ERROR_ALERT_EMAILS", [])
    monkeypatch.setattr(settings, "ADMIN_EMAIL", None)
    monkeypatch.setattr(database, "SessionLocal", db_session_factory)

    def _fake_send_email(to_email, subject, html_body, text_body, *, timeout=10.0):
        sent_emails.append(
            {
                "to": to_email,
                "subject": subject,
                "html": html_body,
                "text": text_body,
                "timeout": timeout,
            }
        )
        return True

    monkeypatch.setattr(mailer, "send_email", _fake_send_email)


def _install_broken_db(message: str = "DB crash <script>alert(1)</script>") -> None:
    def _broken_get_db():
        raise RuntimeError(message)
        yield

    fastapi_app.dependency_overrides[get_db] = _broken_get_db


def test_backend_500_sends_alert_only_to_admins_with_sanitization(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    make_user,
    regular_user,
    moderator_user,
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    second_admin = make_user("admin_two", "admin2@kockers.dev", "adminpass123", "admin")
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", admin_user["user"].email.upper())
    _install_broken_db("Exploded <script>alert(1)</script>")

    response = client.get(
        "/api/v1/categories?page=2&token=super-secret-token&password=my-pass",
        headers={
            "Authorization": f"Bearer {regular_user['token']}",
            "Cookie": "refresh_token=secret-cookie-value",
            "User-Agent": "KockersTestAgent/1.0",
        },
    )

    assert response.status_code == 500
    payload = response.json()
    assert payload["notified"] is True
    incident_id = payload["incident_id"]

    recipients = [mail["to"] for mail in sent_emails]
    assert set(recipients) == {admin_user["user"].email, second_admin["user"].email}
    assert len(recipients) == 2
    assert moderator_user["user"].email not in recipients
    assert regular_user["user"].email not in recipients

    mail = sent_emails[0]
    assert mail["timeout"] == 4.0
    assert incident_id in mail["subject"]
    assert incident_id in mail["html"]
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in mail["html"]
    assert "<script>alert(1)</script>" not in mail["html"]
    assert "page=2" in mail["text"]
    assert "token=[REDACTED]" in mail["text"]
    assert "password=[REDACTED]" in mail["text"]
    assert "super-secret-token" not in mail["text"]
    assert "my-pass" not in mail["text"]
    assert "secret-cookie-value" not in mail["text"]
    assert regular_user["token"] not in mail["text"]
    assert f"@{regular_user['user'].username}" in mail["text"]


def test_backend_500_deduplicates_within_15_minutes_and_resends_with_count_after_window(
    client: TestClient,
    db: Session,
    db_session_factory: sessionmaker[Session],
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    _install_broken_db("Repeatable backend crash")

    first = client.get("/api/v1/categories")
    second = client.get("/api/v1/categories")
    third = client.get("/api/v1/categories")

    assert first.status_code == 500
    assert second.status_code == 500
    assert third.status_code == 500
    assert len(sent_emails) == 1

    dedup_rows = db.scalars(select(ErrorAlertDedup)).all()
    assert len(dedup_rows) == 1
    assert dedup_rows[0].occurrences_since_alert == 3

    dedup_rows[0].last_sent_at = datetime.now(timezone.utc) - timedelta(minutes=16)
    db.commit()

    fourth = client.get("/api/v1/categories")
    assert fourth.status_code == 500
    assert len(sent_emails) == 2
    assert "Повторов с прошлого письма: 2" in sent_emails[1]["text"]


def test_db_outage_falls_back_to_env_emails_and_memory_dedup(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", "fallback-admin@kockers.dev")
    monkeypatch.setattr(settings, "ERROR_ALERT_EMAILS", ["oncall@kockers.dev", "fallback-admin@kockers.dev"])

    def _broken_session_factory():
        raise RuntimeError("PostgreSQL connection refused")

    monkeypatch.setattr(database, "SessionLocal", _broken_session_factory)
    _install_broken_db("PostgreSQL unavailable")

    first = client.get("/api/v1/categories")
    second = client.get("/api/v1/categories")

    assert first.status_code == 500
    assert second.status_code == 500
    assert {m["to"] for m in sent_emails} == {"fallback-admin@kockers.dev", "oncall@kockers.dev"}
    assert len(sent_emails) == 2


def test_alerts_disabled_outside_production_or_by_flag(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    _install_broken_db("Non-prod failure")

    monkeypatch.setattr(settings, "APP_ENV", "development")
    dev_resp = client.get("/api/v1/categories")
    assert dev_resp.status_code == 500
    assert dev_resp.json()["notified"] is False
    assert sent_emails == []

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "ERROR_ALERTS_ENABLED", False)
    off_resp = client.get("/api/v1/categories")
    assert off_resp.status_code == 500
    assert off_resp.json()["notified"] is False
    assert sent_emails == []


def test_client_errors_endpoint_validation_origin_rate_limit_and_delivery(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    admin_user,
    regular_user,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    clear_memory_locks()

    allowed_origin = settings.cors_origins_list[0]

    bad_payload = client.post(
        "/api/v1/client-errors",
        json={"incident_id": "bad-id!", "error_name": "TypeError", "message": "oops", "route": "/"},
        headers={"Origin": allowed_origin},
    )
    assert bad_payload.status_code == 422

    bad_origin = client.post(
        "/api/v1/client-errors",
        json={
            "incident_id": "A1B2C3",
            "error_name": "TypeError",
            "message": "Cannot read property",
            "route": "/login",
        },
        headers={"Origin": "https://evil.example.com"},
    )
    assert bad_origin.status_code == 403

    missing_origin = client.post(
        "/api/v1/client-errors",
        json={
            "incident_id": "A1B2C4",
            "error_name": "TypeError",
            "message": "No origin header",
            "route": "/login",
        },
    )
    assert missing_origin.status_code == 403

    ok_resp = client.post(
        "/api/v1/client-errors",
        json={
            "incident_id": "A1B2C3",
            "error_name": "TypeError",
            "message": "Cannot read properties of undefined",
            "stack": "TypeError: boom\n  at LoginPage.vue:42",
            "route": "/login",
            "component": "LoginPage",
            "release": "0.2.0",
        },
        headers={
            "Origin": allowed_origin,
            "Authorization": f"Bearer {regular_user['token']}",
            "User-Agent": "Mozilla/5.0 Test",
        },
    )
    assert ok_resp.status_code == 202
    assert ok_resp.json() == {
        "accepted": True,
        "incident_id": "A1B2C3",
        "notified": True,
    }
    assert len(sent_emails) == 1
    assert "Сбой фронтенда" in sent_emails[0]["subject"]
    assert "A1B2C3" in sent_emails[0]["subject"]
    assert f"@{regular_user['user'].username}" in sent_emails[0]["text"]

    for i in range(4):
        r = client.post(
            "/api/v1/client-errors",
            json={
                "incident_id": f"AA000{i}",
                "error_name": "TypeError",
                "message": f"msg {i}",
                "route": f"/page-{i}",
            },
            headers={"Origin": allowed_origin},
        )
        assert r.status_code == 202

    throttled = client.post(
        "/api/v1/client-errors",
        json={
            "incident_id": "FF9999",
            "error_name": "TypeError",
            "message": "sixth request",
            "route": "/page-6",
        },
        headers={"Origin": allowed_origin},
    )
    assert throttled.status_code == 429


def test_send_email_exception_never_breaks_response_or_recurses(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    attempts = 0

    def _exploding_send_email(*args, **kwargs):
        nonlocal attempts
        attempts += 1
        raise RuntimeError("SMTP socket exploded")

    monkeypatch.setattr(mailer, "send_email", _exploding_send_email)
    _install_broken_db("Primary backend boom")

    resp = client.get("/api/v1/categories")
    assert resp.status_code == 500
    assert resp.json()["error_code"] == "INTERNAL_ERROR"
    assert attempts == 1


def test_500_on_client_errors_route_never_schedules_recursive_alert(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    from app.routers import client_errors as client_errors_module

    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)

    def _boom(*args, **kwargs):
        raise RuntimeError("Client error router failed")

    monkeypatch.setattr(client_errors_module, "schedule_frontend_error_alert", _boom)

    allowed_origin = settings.cors_origins_list[0]
    resp = client.post(
        "/api/v1/client-errors",
        json={
            "incident_id": "CAFE01",
            "error_name": "Error",
            "message": "boom",
            "route": "/",
        },
        headers={"Origin": allowed_origin},
    )
    assert resp.status_code == 500
    assert resp.json()["notified"] is False
    assert sent_emails == []


def test_missing_dedup_table_is_autocreated_on_demand(
    client: TestClient,
    db: Session,
    db_session_factory: sessionmaker[Session],
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    from sqlalchemy import inspect as sa_inspect, text as sa_text

    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)

    db.execute(sa_text("DROP TABLE error_alert_dedup"))
    db.commit()
    assert not sa_inspect(db.get_bind()).has_table("error_alert_dedup")

    _install_broken_db("First line\nSecond line\rThird")

    first = client.get("/api/v1/categories")
    second = client.get("/api/v1/categories")

    assert first.status_code == 500
    assert second.status_code == 500
    assert len(sent_emails) == 1
    assert "\n" not in sent_emails[0]["subject"]
    assert "\r" not in sent_emails[0]["subject"]
    assert sa_inspect(db.get_bind()).has_table("error_alert_dedup")


def test_client_errors_succeeds_for_authenticated_user_even_when_db_is_down(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    regular_user,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", "fallback-admin@kockers.dev")

    def _broken_session_factory():
        raise RuntimeError("DB down")

    monkeypatch.setattr(database, "SessionLocal", _broken_session_factory)
    allowed_origin = settings.cors_origins_list[0]

    resp = client.post(
        "/api/v1/client-errors",
        json={
            "incident_id": "BEEF01",
            "error_name": "TypeError",
            "message": "render crash\nmultiline",
            "route": "/profile",
        },
        headers={
            "Origin": allowed_origin,
            "Authorization": f"Bearer {regular_user['token']}",
        },
    )

    assert resp.status_code == 202
    assert resp.json()["notified"] is True
    assert len(sent_emails) == 1
    assert sent_emails[0]["to"] == "fallback-admin@kockers.dev"
    assert f"user_id={regular_user['user'].id}" in sent_emails[0]["text"]
    assert "\n" not in sent_emails[0]["subject"]


def test_failed_mail_delivery_releases_dedup_slot_and_redacts_db_credentials(
    client: TestClient,
    db_session_factory: sessionmaker[Session],
    admin_user,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_emails: list[dict[str, Any]] = []
    _enable_prod_alerts(monkeypatch, db_session_factory, sent_emails)
    call_count = 0

    def _flaky_send_email(to_email, subject, html_body, text_body, *, timeout=10.0):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return False
        sent_emails.append({"to": to_email, "subject": subject, "text": text_body})
        return True

    monkeypatch.setattr(mailer, "send_email", _flaky_send_email)
    _install_broken_db(
        "OperationalError: postgresql://admin:TopSecret99@db.local:5432/kockers "
        "[parameters: {'password': 'plain-password'}]"
    )

    first = client.get("/api/v1/categories")
    second = client.get("/api/v1/categories")

    assert first.status_code == 500
    assert second.status_code == 500
    assert call_count == 2
    assert len(sent_emails) == 1
    assert "TopSecret99" not in sent_emails[0]["subject"]
    assert "TopSecret99" not in sent_emails[0]["text"]
    assert "plain-password" not in sent_emails[0]["text"]
    assert "[REDACTED]" in sent_emails[0]["text"]
