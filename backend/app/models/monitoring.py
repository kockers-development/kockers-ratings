from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ErrorAlertDedup(Base):
    __tablename__ = "error_alert_dedup"

    fingerprint: Mapped[str] = mapped_column(String(64), primary_key=True)
    last_sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    occurrences_since_alert: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    last_incident_id: Mapped[str] = mapped_column(String(16), nullable=False)
    sample_title: Mapped[str] = mapped_column(String(240), nullable=False)
