from collections.abc import Generator

from sqlalchemy import Engine, create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


def _build_engine(database_url: str):
    is_sqlite = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    eng = create_engine(database_url, connect_args=connect_args, future=True)

    if is_sqlite:

        @event.listens_for(eng, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return eng


engine = _build_engine(settings.resolved_database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base declarative class for all ORM models."""


def ensure_schema_upgrades(target_engine: Engine) -> None:
    """Safely add missing user profile columns to existing databases without data loss."""
    inspector = inspect(target_engine)
    if not inspector.has_table("users"):
        return

    existing_columns = {col["name"] for col in inspector.get_columns("users")}
    migrations = (
        ("bio", "ALTER TABLE users ADD COLUMN bio VARCHAR(280)"),
        ("avatar_url", "ALTER TABLE users ADD COLUMN avatar_url VARCHAR(500)"),
        (
            "card_theme",
            "ALTER TABLE users ADD COLUMN card_theme VARCHAR(20) NOT NULL DEFAULT 'diamond'",
        ),
    )

    missing_ddls = [
        ddl for column_name, ddl in migrations if column_name not in existing_columns
    ]
    if not missing_ddls:
        return

    with target_engine.begin() as conn:
        for ddl in missing_ddls:
            conn.execute(text(ddl))


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
