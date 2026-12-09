from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables and `.env`."""

    APP_NAME: str = "Kockers Ratings API"
    DATABASE_URL: str = "sqlite:///./kockers.db"
    SECRET_KEY: str = "dev-kockers-secret-change-in-production"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24
    REDIS_URL: str | None = None
    RATE_LIMIT_SECONDS: int = 600
    RATE_LIMIT_ENABLED: bool = True
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]
    STORAGE_DIR: str = "storage"
    MAX_UPLOAD_SIZE_MB: int = 10

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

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


settings = Settings()
