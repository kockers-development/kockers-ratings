from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.moderation import AuditLog
from tests.conftest import make_image_bytes


def test_moderation_clear_avatar_and_bio_creates_audit_and_notifications(
    client: TestClient,
    db: Session,
    tmp_storage: Path,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
) -> None:
    user_id = regular_user["user"].id

    # User sets avatar and bio
    up_resp = client.post(
        "/api/v1/auth/profile/avatar",
        files={"file": ("ava.png", make_image_bytes("PNG", (400, 400)), "image/png")},
        headers=regular_user["headers"],
    )
    assert up_resp.status_code == 200, up_resp.text
    avatar_url = up_resp.json()["avatar_url"]
    assert avatar_url is not None
    avatar_file = tmp_storage / avatar_url.removeprefix("/storage/")
    assert avatar_file.is_file()

    bio_resp = client.patch(
        "/api/v1/auth/profile",
        json={"bio": "Inappropriate profile text"},
        headers=regular_user["headers"],
    )
    assert bio_resp.status_code == 200, bio_resp.text
    assert bio_resp.json()["bio"] == "Inappropriate profile text"

    # Moderator clears avatar
    clear_ava = client.post(
        f"/api/v1/moderation/users/{user_id}/avatar/clear",
        json={"reason": "NSFW avatar"},
        headers=moderator_user["headers"],
    )
    assert clear_ava.status_code == 200, clear_ava.text
    assert clear_ava.json() == {"id": user_id, "avatar_url": None}
    assert not avatar_file.exists()

    # Moderator clears bio
    clear_bio = client.post(
        f"/api/v1/moderation/users/{user_id}/bio/clear",
        json={"reason": "Spam links in bio"},
        headers=moderator_user["headers"],
    )
    assert clear_bio.status_code == 200, clear_bio.text
    assert clear_bio.json() == {"id": user_id, "bio": None}

    # Verify /auth/me reflects cleared fields
    me = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()
    assert me["avatar_url"] is None
    assert me["bio"] is None

    # Verify audit logs recorded
    db.expire_all()
    logs = db.scalars(
        select(AuditLog).where(
            AuditLog.target_type == "user",
            AuditLog.target_id == user_id,
        )
    ).all()
    actions = {log.action: log.reason for log in logs}
    assert actions.get("user:avatar_clear") == "NSFW avatar"
    assert actions.get("user:bio_clear") == "Spam links in bio"

    # Verify notifications sent to user
    notifs = client.get("/api/v1/notifications", headers=regular_user["headers"]).json()["items"]
    mod_notifs = [n for n in notifs if n["kind"] == "moderation"]
    assert len(mod_notifs) >= 2
    bodies = " | ".join(n["body"] for n in mod_notifs)
    assert "NSFW avatar" in bodies
    assert "Spam links in bio" in bodies


def test_moderation_avatar_lock_lifecycle_and_enforcement(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
) -> None:
    user_id = regular_user["user"].id

    # Locking without reason -> 422
    for bad_payload in ({"locked": True}, {"locked": True, "reason": ""}, {"locked": True, "reason": "   "}):
        r_bad = client.post(
            f"/api/v1/moderation/users/{user_id}/avatar/lock",
            json=bad_payload,
            headers=moderator_user["headers"],
        )
        assert r_bad.status_code == 422
        assert r_bad.json()["detail"] == "Lock reason is required"

    # Lock with reason -> 200
    reason = "Repeated rule-breaking avatars"
    r_lock = client.post(
        f"/api/v1/moderation/users/{user_id}/avatar/lock",
        json={"locked": True, "reason": reason},
        headers=moderator_user["headers"],
    )
    assert r_lock.status_code == 200, r_lock.text
    assert r_lock.json() == {
        "id": user_id,
        "avatar_locked": True,
        "avatar_lock_reason": reason,
    }

    # Visible in /auth/me and /moderation/users
    me = client.get("/api/v1/auth/me", headers=regular_user["headers"]).json()
    assert me["avatar_locked"] is True
    assert me["avatar_lock_reason"] == reason

    mod_users = client.get(
        "/api/v1/moderation/users", headers=moderator_user["headers"]
    ).json()["users"]
    target_row = next(u for u in mod_users if u["id"] == user_id)
    assert target_row["avatar_locked"] is True
    assert target_row["avatar_lock_reason"] == reason

    # User cannot upload or delete avatar while locked (403 with reason)
    r_upload = client.post(
        "/api/v1/auth/profile/avatar",
        files={"file": ("ava.png", make_image_bytes("PNG", (320, 320)), "image/png")},
        headers=regular_user["headers"],
    )
    assert r_upload.status_code == 403
    assert reason in r_upload.json()["detail"]

    r_delete = client.delete(
        "/api/v1/auth/profile/avatar",
        headers=regular_user["headers"],
    )
    assert r_delete.status_code == 403
    assert reason in r_delete.json()["detail"]

    # Unlock avatar -> 200 and user can upload again
    r_unlock = client.post(
        f"/api/v1/moderation/users/{user_id}/avatar/lock",
        json={"locked": False},
        headers=moderator_user["headers"],
    )
    assert r_unlock.status_code == 200, r_unlock.text
    assert r_unlock.json() == {
        "id": user_id,
        "avatar_locked": False,
        "avatar_lock_reason": None,
    }

    r_upload_ok = client.post(
        "/api/v1/auth/profile/avatar",
        files={"file": ("ava2.png", make_image_bytes("PNG", (320, 320)), "image/png")},
        headers=regular_user["headers"],
    )
    assert r_upload_ok.status_code == 200, r_upload_ok.text
    assert r_upload_ok.json()["avatar_url"] is not None


def test_moderation_bio_lock_lifecycle_and_profile_patch_enforcement(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
) -> None:
    user_id = regular_user["user"].id

    # Set initial bio
    init_bio = "Initial clean bio"
    r_init = client.patch(
        "/api/v1/auth/profile",
        json={"bio": init_bio},
        headers=regular_user["headers"],
    )
    assert r_init.status_code == 200

    # Locking without reason -> 422
    r_bad = client.post(
        f"/api/v1/moderation/users/{user_id}/bio/lock",
        json={"locked": True, "reason": "  "},
        headers=moderator_user["headers"],
    )
    assert r_bad.status_code == 422
    assert r_bad.json()["detail"] == "Lock reason is required"

    # Lock bio with reason -> 200
    reason = "Advertising prohibited"
    r_lock = client.post(
        f"/api/v1/moderation/users/{user_id}/bio/lock",
        json={"locked": True, "reason": reason},
        headers=moderator_user["headers"],
    )
    assert r_lock.status_code == 200, r_lock.text
    assert r_lock.json() == {
        "id": user_id,
        "bio_locked": True,
        "bio_lock_reason": reason,
    }

    # Changing bio fails with 403 containing reason
    r_bio_change = client.patch(
        "/api/v1/auth/profile",
        json={"bio": "Buy cheap followers"},
        headers=regular_user["headers"],
    )
    assert r_bio_change.status_code == 403
    assert reason in r_bio_change.json()["detail"]

    # Updating other profile settings (card_theme) without changing bio succeeds
    r_theme_only = client.patch(
        "/api/v1/auth/profile",
        json={"card_theme": "gold"},
        headers=regular_user["headers"],
    )
    assert r_theme_only.status_code == 200, r_theme_only.text
    assert r_theme_only.json()["card_theme"] == "gold"

    # Sending the exact same bio along with card_theme also succeeds
    r_same_bio = client.patch(
        "/api/v1/auth/profile",
        json={"card_theme": "platinum", "bio": init_bio},
        headers=regular_user["headers"],
    )
    assert r_same_bio.status_code == 200, r_same_bio.text
    assert r_same_bio.json()["card_theme"] == "platinum"
    assert r_same_bio.json()["bio"] == init_bio

    # Unlock bio -> user can edit bio again
    r_unlock = client.post(
        f"/api/v1/moderation/users/{user_id}/bio/lock",
        json={"locked": False},
        headers=moderator_user["headers"],
    )
    assert r_unlock.status_code == 200, r_unlock.text
    assert r_unlock.json() == {
        "id": user_id,
        "bio_locked": False,
        "bio_lock_reason": None,
    }

    r_bio_ok = client.patch(
        "/api/v1/auth/profile",
        json={"bio": "Updated bio after unlock"},
        headers=regular_user["headers"],
    )
    assert r_bio_ok.status_code == 200, r_bio_ok.text
    assert r_bio_ok.json()["bio"] == "Updated bio after unlock"


def test_moderation_profile_endpoints_rbac_and_role_hierarchy(
    client: TestClient,
    regular_user: dict[str, Any],
    second_user: dict[str, Any],
    moderator_user: dict[str, Any],
    admin_user: dict[str, Any],
) -> None:
    endpoints = (
        ("avatar/clear", {"reason": "test"}),
        ("bio/clear", {"reason": "test"}),
        ("avatar/lock", {"locked": True, "reason": "test"}),
        ("bio/lock", {"locked": True, "reason": "test"}),
    )

    # Regular user gets 403 on all 4 endpoints
    for suffix, payload in endpoints:
        resp = client.post(
            f"/api/v1/moderation/users/{second_user['user'].id}/{suffix}",
            json=payload,
            headers=regular_user["headers"],
        )
        assert resp.status_code == 403

    # Moderator cannot moderate admin or self (403)
    for target_id in (admin_user["user"].id, moderator_user["user"].id):
        for suffix, payload in endpoints:
            resp = client.post(
                f"/api/v1/moderation/users/{target_id}/{suffix}",
                json=payload,
                headers=moderator_user["headers"],
            )
            assert resp.status_code == 403

    # Admin can moderate both regular_user and moderator_user (200)
    for target_id in (regular_user["user"].id, moderator_user["user"].id):
        for suffix, payload in endpoints:
            resp = client.post(
                f"/api/v1/moderation/users/{target_id}/{suffix}",
                json=payload,
                headers=admin_user["headers"],
            )
            assert resp.status_code == 200, resp.text
