from collections.abc import Generator
import logging
import os
import threading
import time
from typing import Any

from sqlalchemy import Engine, create_engine, event, inspect, text
from sqlalchemy.exc import IntegrityError, OperationalError, ProgrammingError, SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import settings

logger = logging.getLogger("kockers.database")

_POSTGRES_SCHEMA_LOCK_KEY = 748291043
_SCHEMA_RECOVERY_COOLDOWN_SECONDS = 15.0
_schema_recovery_lock = threading.Lock()
_last_schema_recovery_at = 0.0


def normalize_database_url(database_url: str) -> str:
    """Normalize PostgreSQL URLs to use the psycopg v3 SQLAlchemy driver."""
    url = database_url.strip()
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def _build_engine(database_url: str):
    normalized_url = normalize_database_url(database_url)
    is_sqlite = normalized_url.startswith("sqlite")
    engine_kwargs: dict[str, Any] = {"future": True}
    if is_sqlite:
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        engine_kwargs["pool_pre_ping"] = True
        if os.environ.get("VERCEL"):
            engine_kwargs["poolclass"] = NullPool

    eng = create_engine(normalized_url, **engine_kwargs)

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


def ensure_schema_upgrades(target_engine: Engine) -> bool:
    """Safely add missing columns to existing tables without data loss."""
    inspector = inspect(target_engine)
    is_sqlite = target_engine.dialect.name == "sqlite"
    dt_type = (
        "TIMESTAMP WITH TIME ZONE"
        if target_engine.dialect.name == "postgresql"
        else "DATETIME"
    )

    table_migrations: dict[str, tuple[tuple[str, str], ...]] = {
        "users": (
            ("bio", "ALTER TABLE users ADD COLUMN bio VARCHAR(280)"),
            ("avatar_url", "ALTER TABLE users ADD COLUMN avatar_url VARCHAR(500)"),
            (
                "card_theme",
                "ALTER TABLE users ADD COLUMN card_theme VARCHAR(20) NOT NULL DEFAULT 'diamond'",
            ),
            (
                "is_shadowbanned",
                "ALTER TABLE users ADD COLUMN is_shadowbanned BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            ("frozen_until", f"ALTER TABLE users ADD COLUMN frozen_until {dt_type}"),
            (
                "freeze_reason",
                "ALTER TABLE users ADD COLUMN freeze_reason VARCHAR(280)",
            ),
            (
                "warnings_count",
                "ALTER TABLE users ADD COLUMN warnings_count INTEGER NOT NULL DEFAULT 0",
            ),
            (
                "low_fx_mode",
                "ALTER TABLE users ADD COLUMN low_fx_mode BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "total_kxp",
                "ALTER TABLE users ADD COLUMN total_kxp INTEGER NOT NULL DEFAULT 0",
            ),
            (
                "current_streak",
                "ALTER TABLE users ADD COLUMN current_streak INTEGER NOT NULL DEFAULT 0",
            ),
            (
                "longest_streak",
                "ALTER TABLE users ADD COLUMN longest_streak INTEGER NOT NULL DEFAULT 0",
            ),
            (
                "last_rating_date",
                "ALTER TABLE users ADD COLUMN last_rating_date VARCHAR(10)",
            ),
            (
                "uniform_rating_streak",
                "ALTER TABLE users ADD COLUMN uniform_rating_streak INTEGER NOT NULL DEFAULT 0",
            ),
            (
                "profile_banner_theme",
                "ALTER TABLE users ADD COLUMN profile_banner_theme VARCHAR(64) NOT NULL DEFAULT 'default'",
            ),
            (
                "avatar_frame",
                "ALTER TABLE users ADD COLUMN avatar_frame VARCHAR(64) NOT NULL DEFAULT 'none'",
            ),
            (
                "equipped_title",
                "ALTER TABLE users ADD COLUMN equipped_title VARCHAR(80)",
            ),
            (
                "profile_accent",
                "ALTER TABLE users ADD COLUMN profile_accent VARCHAR(32) NOT NULL DEFAULT 'auto'",
            ),
            (
                "pinned_trophies_json",
                "ALTER TABLE users ADD COLUMN pinned_trophies_json TEXT NOT NULL DEFAULT '[]'",
            ),
            (
                "pinned_badges_json",
                "ALTER TABLE users ADD COLUMN pinned_badges_json TEXT NOT NULL DEFAULT '[]'",
            ),
            (
                "profile_layout_json",
                "ALTER TABLE users ADD COLUMN profile_layout_json TEXT NOT NULL DEFAULT '{}'",
            ),
            (
                "approval_status",
                "ALTER TABLE users ADD COLUMN approval_status VARCHAR(20) NOT NULL DEFAULT 'approved'",
            ),
            (
                "registration_reason",
                "ALTER TABLE users ADD COLUMN registration_reason TEXT",
            ),
            (
                "rejection_reason",
                "ALTER TABLE users ADD COLUMN rejection_reason TEXT",
            ),
            (
                "approved_at",
                f"ALTER TABLE users ADD COLUMN approved_at {dt_type}",
            ),
            (
                "approved_by_id",
                "ALTER TABLE users ADD COLUMN approved_by_id VARCHAR(36)",
            ),
            (
                "avatar_locked",
                "ALTER TABLE users ADD COLUMN avatar_locked BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "avatar_lock_reason",
                "ALTER TABLE users ADD COLUMN avatar_lock_reason VARCHAR(280)",
            ),
            (
                "bio_locked",
                "ALTER TABLE users ADD COLUMN bio_locked BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "bio_lock_reason",
                "ALTER TABLE users ADD COLUMN bio_lock_reason VARCHAR(280)",
            ),
        ),
        "categories": (
            (
                "status",
                "ALTER TABLE categories ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'approved'",
            ),
            ("created_by", "ALTER TABLE categories ADD COLUMN created_by VARCHAR(36)"),
            (
                "is_hidden",
                "ALTER TABLE categories ADD COLUMN is_hidden BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "rubric_preset",
                "ALTER TABLE categories ADD COLUMN rubric_preset VARCHAR(32) NOT NULL DEFAULT 'media'",
            ),
            (
                "custom_criteria_json",
                "ALTER TABLE categories ADD COLUMN custom_criteria_json TEXT",
            ),
            (
                "meta_template",
                "ALTER TABLE categories ADD COLUMN meta_template VARCHAR(32) NOT NULL DEFAULT 'none'",
            ),
        ),
        "subcategories": (
            (
                "status",
                "ALTER TABLE subcategories ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'approved'",
            ),
            (
                "created_by",
                "ALTER TABLE subcategories ADD COLUMN created_by VARCHAR(36)",
            ),
            (
                "is_hidden",
                "ALTER TABLE subcategories ADD COLUMN is_hidden BOOLEAN NOT NULL DEFAULT FALSE",
            ),
        ),
        "items": (
            (
                "is_hidden",
                "ALTER TABLE items ADD COLUMN is_hidden BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "item_kind",
                "ALTER TABLE items ADD COLUMN item_kind VARCHAR(20) NOT NULL DEFAULT 'item'",
            ),
            ("parent_id", "ALTER TABLE items ADD COLUMN parent_id VARCHAR(36)"),
            ("position", "ALTER TABLE items ADD COLUMN position INTEGER"),
            ("release_year", "ALTER TABLE items ADD COLUMN release_year INTEGER"),
            ("creator_id", "ALTER TABLE items ADD COLUMN creator_id VARCHAR(36)"),
            ("meta_json", "ALTER TABLE items ADD COLUMN meta_json TEXT"),
        ),
        "ratings": (
            (
                "is_hidden",
                "ALTER TABLE ratings ADD COLUMN is_hidden BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "needs_review",
                "ALTER TABLE ratings ADD COLUMN needs_review BOOLEAN NOT NULL DEFAULT FALSE",
            ),
            (
                "flagged_reason",
                "ALTER TABLE ratings ADD COLUMN flagged_reason VARCHAR(200)",
            ),
            ("updated_at", f"ALTER TABLE ratings ADD COLUMN updated_at {dt_type}"),
            (
                "raw_result",
                "ALTER TABLE ratings ADD COLUMN raw_result FLOAT NOT NULL DEFAULT 0.0",
            ),
            (
                "penalty",
                "ALTER TABLE ratings ADD COLUMN penalty FLOAT NOT NULL DEFAULT 0.0",
            ),
        ),
    }

    missing_ddls: list[str] = []
    for table_name, migrations in table_migrations.items():
        if not inspector.has_table(table_name):
            continue
        existing_columns = {col["name"] for col in inspector.get_columns(table_name)}
        for column_name, ddl in migrations:
            if column_name not in existing_columns:
                if not is_sqlite:
                    ddl = ddl.replace("ADD COLUMN ", "ADD COLUMN IF NOT EXISTS ", 1)
                missing_ddls.append(ddl)

    if inspector.has_table("kxp_ledger"):
        if not is_sqlite:
            for col in inspector.get_columns("kxp_ledger"):
                if col["name"] == "ref_id":
                    col_len = getattr(col["type"], "length", None)
                    if col_len is not None and col_len < 128:
                        missing_ddls.append(
                            "ALTER TABLE kxp_ledger ALTER COLUMN ref_id TYPE VARCHAR(128)"
                        )
                    break
        existing_indexes = {
            idx["name"] for idx in inspector.get_indexes("kxp_ledger")
        }
        if "uq_kxp_ledger_unique_ref" not in existing_indexes:
            missing_ddls.append(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_kxp_ledger_unique_ref "
                "ON kxp_ledger (user_id, action, ref_type, ref_id) "
                "WHERE ref_id IS NOT NULL"
            )

    if not missing_ddls:
        return False

    with target_engine.begin() as conn:
        if not is_sqlite:
            conn.execute(text(f"SELECT pg_advisory_xact_lock({_POSTGRES_SCHEMA_LOCK_KEY})"))
        for ddl in missing_ddls:
            if ddl.startswith("CREATE UNIQUE INDEX"):
                try:
                    with conn.begin_nested():
                        conn.execute(text(ddl))
                except (IntegrityError, SQLAlchemyError) as exc:
                    logger.warning("Skipping optional index DDL due to DB error: %s", exc)
            else:
                conn.execute(text(ddl))
    return True


def is_missing_schema_error(exc: BaseException) -> bool:
    """Return True if an exception indicates a missing DB column or table."""
    if not isinstance(exc, (ProgrammingError, OperationalError)):
        return False
    orig = getattr(exc, "orig", None)
    sqlstate = getattr(orig, "sqlstate", None) or getattr(orig, "pgcode", None)
    if sqlstate is not None:
        return sqlstate in {"42703", "42P01"}
    msg = f"{exc} {orig or ''}".lower()
    if "no such column" in msg or "no such table" in msg:
        return True
    if "does not exist" in msg and ("column " in msg or "relation " in msg):
        return True
    return False


def reset_schema_recovery_state() -> None:
    global _last_schema_recovery_at
    with _schema_recovery_lock:
        _last_schema_recovery_at = 0.0


def recover_schema_if_needed(target_engine: Engine) -> bool:
    """Run idempotent schema sync once when a request hits a missing column/table."""
    global _last_schema_recovery_at
    with _schema_recovery_lock:
        now = time.monotonic()
        if _last_schema_recovery_at and (now - _last_schema_recovery_at) < _SCHEMA_RECOVERY_COOLDOWN_SECONDS:
            return True
        try:
            Base.metadata.create_all(bind=target_engine)
            ensure_schema_upgrades(target_engine)
            _last_schema_recovery_at = time.monotonic()
            logger.warning("Recovered database schema on demand after missing column/table error")
            return True
        except Exception:
            logger.exception("On-demand database schema recovery failed")
            return False


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
