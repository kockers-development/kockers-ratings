from collections.abc import Generator
from io import BytesIO
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from PIL import Image
import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from app.database import Base, _build_engine, get_db
from app.main import app as fastapi_app
import app.models  # noqa: F401
from app.models.catalog import Category, Subcategory
from app.models.user import User
from app.services.cache import clear_cache
from app.services.rate_limit import clear_memory_locks
from app.services.security import create_access_token, hash_password


def make_image_bytes(
    fmt: str = "PNG",
    size: tuple[int, int] = (600, 900),
    color: tuple[int, int, int] | tuple[int, int, int, int] = (163, 216, 66),
    mode: str = "RGB",
) -> bytes:
    """Generate real in-memory image bytes using Pillow."""
    buf = BytesIO()
    img = Image.new(mode, size, color)
    img.save(buf, format=fmt)
    return buf.getvalue()


@pytest.fixture(autouse=True)
def configure_test_security_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Force isolated test environment and strong SECRET_KEY before any fixture runs."""
    monkeypatch.setattr(settings, "APP_ENV", "test")
    monkeypatch.setattr(
        settings,
        "SECRET_KEY",
        "test-suite-strong-secret-key-at-least-32-bytes-long-0123456789",
    )
    monkeypatch.setattr(settings, "REQUIRE_REGISTRATION_APPROVAL", False)


@pytest.fixture()
def tmp_storage(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[Path, None, None]:
    """Provide an isolated temporary storage directory and bind `/storage` StaticFiles to it."""
    storage_root = tmp_path / "storage"
    (storage_root / "items" / "thumbnails").mkdir(parents=True, exist_ok=True)
    (storage_root / "avatars").mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(settings, "STORAGE_DIR", str(storage_root))

    storage_mount = next((r for r in fastapi_app.routes if getattr(r, "name", None) == "storage"), None)
    original_dir = None
    original_all_dirs = None
    if storage_mount is not None and hasattr(storage_mount, "app"):
        static_app = storage_mount.app
        original_dir = static_app.directory
        original_all_dirs = static_app.all_directories
        static_app.directory = str(storage_root)
        static_app.all_directories = static_app.get_directories(str(storage_root), None)

    try:
        yield storage_root
    finally:
        if storage_mount is not None and hasattr(storage_mount, "app") and original_dir is not None:
            static_app = storage_mount.app
            static_app.directory = original_dir
            static_app.all_directories = original_all_dirs


@pytest.fixture()
def db_session_factory(tmp_path: Path) -> Generator[sessionmaker[Session], None, None]:
    """Create a fresh isolated SQLite database with foreign keys enabled per test."""
    db_file = tmp_path / "test_kockers.db"
    test_engine = _build_engine(f"sqlite:///{db_file.as_posix()}")
    Base.metadata.create_all(bind=test_engine)
    factory = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    try:
        yield factory
    finally:
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


@pytest.fixture()
def db(db_session_factory: sessionmaker[Session]) -> Generator[Session, None, None]:
    """Yield a direct SQLAlchemy session bound to the isolated test DB."""
    session = db_session_factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(
    db_session_factory: sessionmaker[Session],
    tmp_storage: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient wired to the isolated temp DB and temp storage."""
    monkeypatch.setattr(settings, "REDIS_URL", None)
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", False)
    monkeypatch.setattr(settings, "TRUST_NEW_ACCOUNT_HOURS", 0)
    monkeypatch.setattr(settings, "TRUST_MIN_RATINGS", 0)
    clear_memory_locks()
    clear_cache()

    def _override_get_db() -> Generator[Session, None, None]:
        session = db_session_factory()
        try:
            yield session
        finally:
            session.close()

    fastapi_app.dependency_overrides[get_db] = _override_get_db
    test_client = TestClient(fastapi_app)
    try:
        yield test_client
    finally:
        test_client.close()
        fastapi_app.dependency_overrides.clear()
        clear_memory_locks()
        clear_cache()


@pytest.fixture()
def make_user(db: Session):
    """Factory fixture to insert a user directly into the test DB and return credentials."""

    def _create(
        username: str,
        email: str,
        password: str = "password123",
        role: str = "user",
    ) -> dict[str, Any]:
        user = User(
            username=username,
            email=email.lower(),
            password_hash=hash_password(password),
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        token, _, _ = create_access_token(user)
        return {
            "user": user,
            "password": password,
            "token": token,
            "headers": {"Authorization": f"Bearer {token}"},
        }

    return _create


@pytest.fixture()
def regular_user(make_user) -> dict[str, Any]:
    return make_user("regular_critic", "regular@kockers.dev", "password123", "user")


@pytest.fixture()
def second_user(make_user) -> dict[str, Any]:
    return make_user("second_critic", "second@kockers.dev", "password123", "user")


@pytest.fixture()
def admin_user(make_user) -> dict[str, Any]:
    return make_user("admin_boss", "admin@kockers.dev", "admin12345", "admin")


@pytest.fixture()
def moderator_user(make_user) -> dict[str, Any]:
    return make_user("mod_critic", "mod@kockers.dev", "modpass123", "moderator")


@pytest.fixture()
def sample_catalog(db: Session) -> dict[str, Any]:
    """Create a minimal Category + Subcategory hierarchy directly in the test DB."""
    category = Category(name="Films")
    db.add(category)
    db.flush()
    subcategory = Subcategory(name="Thriller", category_id=category.id)
    db.add(subcategory)
    db.commit()
    db.refresh(category)
    db.refresh(subcategory)
    return {"category": category, "subcategory": subcategory}
