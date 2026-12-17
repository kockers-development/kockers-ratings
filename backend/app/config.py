import json
import os
from pathlib import Path
from typing import Annotated
from urllib.parse import urlparse

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent

INSECURE_SECRET_KEYS = frozenset(
    {
        "dev-kockers-secret-change-in-production",
        "change-this-secret-key-in-production",
        "secret",
        "changeme",
    }
)


def _extract_host(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    if "://" in cleaned:
        return urlparse(cleaned).hostname
    host = cleaned.split("/", 1)[0].split(":", 1)[0].strip()
    return host or None


def _extract_origin(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = raw.strip().rstrip("/")
    if not cleaned:
        return None
    if "://" in cleaned:
        parsed = urlparse(cleaned)
        if parsed.scheme and parsed.netloc:
            return f"{parsed.scheme}://{parsed.netloc}"
        return None
    host = cleaned.split("/", 1)[0].strip()
    return f"https://{host}" if host else None


class Settings(BaseSettings):
    """Application settings loaded from environment variables and `.env`."""

    APP_NAME: str = "Kockers Ratings API"
    APP_ENV: str = "production"
    APP_VERSION: str = "0.2.0"
    DATABASE_URL: str = "sqlite:///./kockers.db"
    SECRET_KEY: str = "dev-kockers-secret-change-in-production"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14
    REDIS_URL: str | None = None
    RATE_LIMIT_SECONDS: int = 600
    RATE_LIMIT_ENABLED: bool = True
    CORS_ORIGINS: Annotated[list[str], NoDecode] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]
    ALLOWED_HOSTS: Annotated[list[str], NoDecode] = ["localhost", "127.0.0.1", "testserver"]
    STORAGE_DIR: str = "storage"
    BLOB_READ_WRITE_TOKEN: str = ""
    TRUST_PROXY_HEADERS: bool = False
    MAX_UPLOAD_SIZE_MB: int = 10
    SEED_CATALOG_ON_START: bool = True
    ADMIN_EMAIL: str | None = None
    ADMIN_PASSWORD: str | None = None
    ADMIN_USERNAME: str = "admin"
    TMDB_API_KEY: str | None = None
    TRUST_NEW_ACCOUNT_HOURS: int = 0
    TRUST_MIN_RATINGS: int = 0
    REQUIRE_REGISTRATION_APPROVAL: bool = True
    RUN_SCHEMA_SYNC_ON_START: bool = True
    CACHE_TTL_SECONDS: int = 60
    RESEND_API_KEY: str = ""
    SMTP_HOST: str = ""
    SMTP_PORT: int = 465
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_USE_SSL: bool = True
    SMTP_USE_TLS: bool = False
    MAIL_FROM: str = "Kockers Ratings <noreply@kockers.app>"
    PUBLIC_BASE_URL: str = ""
    DISABLE_DOCS: bool | None = None
    ERROR_ALERTS_ENABLED: bool = True
    ERROR_ALERT_EMAILS: Annotated[list[str], NoDecode] = []
    ERROR_ALERT_DEDUP_SECONDS: int = 900
    ERROR_ALERT_TIMEOUT_SECONDS: float = 4.0

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("DISABLE_DOCS", mode="before")
    @classmethod
    def _empty_str_to_none(cls, value):
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("CORS_ORIGINS", "ALLOWED_HOSTS", "ERROR_ALERT_EMAILS", mode="before")
    @classmethod
    def _parse_str_list(cls, value):
        if isinstance(value, str):
            trimmed = value.strip()
            if not trimmed:
                return []
            if trimmed.startswith("["):
                parsed = json.loads(trimmed)
                if isinstance(parsed, list):
                    return [str(v).strip() for v in parsed if str(v).strip()]
            return [part.strip() for part in trimmed.split(",") if part.strip()]
        return value

    @property
    def docs_disabled(self) -> bool:
        """Disable Swagger/ReDoc/OpenAPI automatically in production unless explicitly overridden."""
        if self.DISABLE_DOCS is not None:
            return self.DISABLE_DOCS
        return self.APP_ENV.lower() == "production"

    @property
    def storage_path(self) -> Path:
        """Resolve STORAGE_DIR relative to `backend/` if not absolute."""
        raw = Path(self.STORAGE_DIR)
        return raw if raw.is_absolute() else (BACKEND_DIR / raw).resolve()

    @property
    def resolved_database_url(self) -> str:
        """Resolve relative SQLite paths (`sqlite:///./...`) against `backend/`."""
        prefix = "sqlite:///./"
        if self.DATABASE_URL.startswith(prefix):
            rel = self.DATABASE_URL[len(prefix) :]
            return f"sqlite:///{(BACKEND_DIR / rel).resolve().as_posix()}"
        return self.DATABASE_URL

    @property
    def cors_origins_list(self) -> list[str]:
        """Return effective CORS origins including PUBLIC_BASE_URL and Vercel deployment URLs."""
        origins = [o.strip().rstrip("/") for o in self.CORS_ORIGINS if o and o.strip()]
        for candidate in (
            self.PUBLIC_BASE_URL,
            os.environ.get("VERCEL_URL"),
            os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"),
        ):
            origin = _extract_origin(candidate)
            if origin:
                origins.append(origin)
        return list(dict.fromkeys(origins))

    @property
    def allowed_hosts_list(self) -> list[str]:
        """Return effective TrustedHost hostnames including PUBLIC_BASE_URL and Vercel URLs."""
        hosts = [h.strip() for h in self.ALLOWED_HOSTS if h and h.strip()]
        for candidate in (
            self.PUBLIC_BASE_URL,
            os.environ.get("VERCEL_URL"),
            os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"),
        ):
            host = _extract_host(candidate)
            if host:
                hosts.append(host)
        if not hosts:
            return ["localhost", "127.0.0.1", "testserver"]
        return list(dict.fromkeys(hosts))

    def validate_runtime_security(self) -> None:
        """Validate critical runtime security settings for this settings instance."""
        validate_runtime_security(self)


def validate_runtime_security(settings_obj: Settings) -> None:
    """Fail fast in production when SECRET_KEY is missing, weak, or a known default."""
    if settings_obj.APP_ENV.lower() != "production":
        return
    secret = settings_obj.SECRET_KEY or ""
    if (
        not secret.strip()
        or len(secret.encode("utf-8")) < 32
        or secret in INSECURE_SECRET_KEYS
        or secret.strip() in INSECURE_SECRET_KEYS
    ):
        raise RuntimeError(
            "Unsafe SECRET_KEY in production mode. "
            "Configure a strong random SECRET_KEY (>= 32 bytes) in environment."
        )


settings = Settings()
