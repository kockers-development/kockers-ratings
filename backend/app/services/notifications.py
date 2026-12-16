from sqlalchemy.orm import Session

from app.models.social import Notification


def create_notification(
    db: Session,
    user_id: str,
    kind: str,
    title: str,
    body: str,
    link: str | None = None,
) -> Notification:
    """Queue an in-app notification for a user (caller commits)."""
    notif = Notification(
        user_id=user_id,
        kind=kind,
        title=title[:160],
        body=body,
        link=link[:300] if link else None,
    )
    db.add(notif)
    return notif
