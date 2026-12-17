import re

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import _build_engine, get_db, reset_schema_recovery_state
from app.main import app as fastapi_app
from app.services import error_handling
from app.services.security import hash_password


def _install_broken_db(exc_factory):
    def _broken_get_db():
        raise exc_factory()
        yield

    fastapi_app.dependency_overrides[get_db] = _broken_get_db


def test_unhandled_exception_returns_friendly_500_json_with_cors(
    client: TestClient,
):
    _install_broken_db(
        lambda: RuntimeError("SQL error: SELECT secret_hash FROM users WHERE token='leak'")
    )

    allowed_origin = settings.cors_origins_list[0]
    response = client.get("/api/v1/categories", headers={"Origin": allowed_origin})

    assert response.status_code == 500
    assert response.headers["content-type"].startswith("application/json")
    assert response.headers.get("access-control-allow-origin") == allowed_origin
    assert "X-Incident-Id" in response.headers.get("access-control-expose-headers", "")

    payload = response.json()
    incident_id = payload["incident_id"]
    assert re.fullmatch(r"[A-F0-9]{6}", incident_id)
    assert response.headers["x-incident-id"] == incident_id
    assert payload == {
        "detail": "Internal server error",
        "error_code": "INTERNAL_ERROR",
        "incident_id": incident_id,
        "notified": False,
    }
    assert "secret_hash" not in response.text
    assert "Traceback" not in response.text


def test_unhandled_exception_runs_notify_hook_and_background_task(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
):
    _install_broken_db(lambda: RuntimeError("unexpected failure"))
    recorded: list[str] = []

    def _fake_notify(*, incident_id, exc, request, background_tasks):
        background_tasks.add_task(recorded.append, f"{incident_id}:{request.url.path}")
        return True

    monkeypatch.setattr(error_handling, "notify_backend_error", _fake_notify)

    response = client.get("/api/v1/categories")

    assert response.status_code == 500
    payload = response.json()
    assert payload["notified"] is True
    assert recorded == [f"{payload['incident_id']}:/api/v1/categories"]


def test_unhandled_exception_survives_broken_notify_hook(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
):
    _install_broken_db(lambda: RuntimeError("primary failure"))

    def _broken_notify(**kwargs):
        raise RuntimeError("alert subsystem crashed")

    monkeypatch.setattr(error_handling, "notify_backend_error", _broken_notify)

    response = client.get("/api/v1/categories")

    assert response.status_code == 500
    payload = response.json()
    assert payload["error_code"] == "INTERNAL_ERROR"
    assert payload["notified"] is False
    assert response.headers["x-incident-id"] == payload["incident_id"]


def test_http_and_validation_exceptions_keep_existing_contract(client: TestClient):
    not_found = client.get("/api/v1/items/999999")
    assert not_found.status_code == 404
    assert "detail" in not_found.json()
    assert "error_code" not in not_found.json()
    assert "x-incident-id" not in not_found.headers

    invalid = client.post("/api/v1/auth/login", json={})
    assert invalid.status_code == 422
    assert isinstance(invalid.json()["detail"], list)
    assert "x-incident-id" not in invalid.headers


def test_schema_recovery_runs_before_500_handler_and_falls_back_on_unrecoverable_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
):
    import app.main as main_module

    db_file = tmp_path / "legacy_error_handling.db"
    test_engine = _build_engine(f"sqlite:///{db_file.as_posix()}")
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    with test_engine.begin() as conn:
        conn.execute(
            text(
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
            text(
                """
                INSERT INTO users (id, username, email, password_hash, role)
                VALUES (:id, :username, :email, :password_hash, 'user')
                """
            ),
            {
                "id": "u-legacy-err",
                "username": "legacy_err_user",
                "email": "legacy-err@kockers.dev",
                "password_hash": hash_password("StrongPass123!"),
            },
        )

    def _override_get_db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    reset_schema_recovery_state()
    monkeypatch.setattr(settings, "RUN_SCHEMA_SYNC_ON_START", False)
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", False)
    monkeypatch.setattr(main_module, "engine", test_engine)
    monkeypatch.setattr(main_module, "SessionLocal", session_factory)
    monkeypatch.setattr(main_module, "seed_database", lambda _db: None)
    monkeypatch.setattr(main_module, "purge_expired_revoked_tokens", lambda _db: 0)
    fastapi_app.dependency_overrides[get_db] = _override_get_db

    try:
        with TestClient(fastapi_app) as test_client:
            recovered = test_client.post(
                "/api/v1/auth/login",
                json={"email": "legacy-err@kockers.dev", "password": "StrongPass123!"},
            )
            assert recovered.status_code == 200, recovered.text

            monkeypatch.setattr(main_module, "recover_schema_if_needed", lambda _eng: False)
            with test_engine.begin() as conn:
                conn.execute(text("DROP TABLE users"))

            unrecoverable = test_client.post(
                "/api/v1/auth/login",
                json={"email": "legacy-err@kockers.dev", "password": "StrongPass123!"},
            )
            assert unrecoverable.status_code == 500
            payload = unrecoverable.json()
            assert payload["error_code"] == "INTERNAL_ERROR"
            assert re.fullmatch(r"[A-F0-9]{6}", payload["incident_id"])
            assert "no such table" not in unrecoverable.text.lower()
    finally:
        fastapi_app.dependency_overrides.clear()
        reset_schema_recovery_state()
        test_engine.dispose()
