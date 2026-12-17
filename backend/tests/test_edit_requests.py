from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from PIL import Image

from tests.conftest import make_image_bytes


def _storage_file(tmp_storage: Path, url: str) -> Path:
    assert url.startswith("/storage/")
    return tmp_storage / url.removeprefix("/storage/")


def _create_category(client: TestClient, headers: dict[str, str], name: str) -> dict[str, Any]:
    resp = client.post("/api/v1/categories", json={"name": name}, headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_subcategory(
    client: TestClient, headers: dict[str, str], category_id: str, name: str
) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/subcategories",
        json={"category_id": category_id, "name": name},
        headers=headers,
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_item(
    client: TestClient,
    headers: dict[str, str],
    subcategory_id: str,
    title: str = "Cyberpunk",
    description: str = "Initial item description",
    color: tuple[int, int, int] = (20, 140, 220),
) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/items",
        data={
            "title": title,
            "description": description,
            "subcategory_id": subcategory_id,
        },
        files={"photo": ("cover.png", make_image_bytes("PNG", (800, 1200), color), "image/png")},
        headers=headers,
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# 1. Direct editing (PATCH categories / subcategories / items)
# ---------------------------------------------------------------------------


def test_direct_edit_permissions_and_created_by_fields(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
    admin_user: dict[str, Any],
) -> None:
    cat = _create_category(client, regular_user["headers"], "Video Games")
    sub = _create_subcategory(client, regular_user["headers"], cat["id"], "Action RPG")
    item = _create_item(client, regular_user["headers"], sub["id"], title="Cyberpunk")

    creator_id = regular_user["user"].id
    assert cat["created_by"] == creator_id
    assert sub["created_by"] == creator_id
    assert item["created_by"] == creator_id

    # Verify created_by is exposed across category/subcategory read endpoints
    cats_list = client.get("/api/v1/categories").json()
    assert next(c for c in cats_list if c["id"] == cat["id"])["created_by"] == creator_id

    cat_detail = client.get(f"/api/v1/categories/{cat['id']}").json()
    assert cat_detail["created_by"] == creator_id
    assert cat_detail["subcategories"][0]["created_by"] == creator_id

    subs_list = client.get(f"/api/v1/categories/{cat['id']}/subcategories").json()
    assert subs_list[0]["created_by"] == creator_id

    sub_detail = client.get(f"/api/v1/subcategories/{sub['id']}").json()
    assert sub_detail["created_by"] == creator_id

    # Regular user (even creator) gets 403 on all direct PATCH endpoints
    assert (
        client.patch(
            f"/api/v1/categories/{cat['id']}",
            json={"name": "PC Games"},
            headers=regular_user["headers"],
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/v1/subcategories/{sub['id']}",
            json={"name": "Open World RPG"},
            headers=regular_user["headers"],
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/v1/items/{item['id']}",
            data={"title": "Cyberpunk 2077"},
            headers=regular_user["headers"],
        ).status_code
        == 403
    )

    # Moderator can directly edit category, subcategory, and item
    r_cat = client.patch(
        f"/api/v1/categories/{cat['id']}",
        json={"name": "Video Games Hub"},
        headers=moderator_user["headers"],
    )
    assert r_cat.status_code == 200
    assert r_cat.json()["name"] == "Video Games Hub"
    assert r_cat.json()["created_by"] == creator_id

    r_sub = client.patch(
        f"/api/v1/subcategories/{sub['id']}",
        json={"name": "Action RPGs"},
        headers=moderator_user["headers"],
    )
    assert r_sub.status_code == 200
    assert r_sub.json()["name"] == "Action RPGs"
    assert r_sub.json()["created_by"] == creator_id

    r_item = client.patch(
        f"/api/v1/items/{item['id']}",
        data={"title": "Cyberpunk 2077", "description": "Updated by moderator"},
        headers=moderator_user["headers"],
    )
    assert r_item.status_code == 200
    assert r_item.json()["title"] == "Cyberpunk 2077"
    assert r_item.json()["description"] == "Updated by moderator"

    # Admin can also directly edit
    r_admin_cat = client.patch(
        f"/api/v1/categories/{cat['id']}",
        json={"name": "Games"},
        headers=admin_user["headers"],
    )
    assert r_admin_cat.status_code == 200
    assert r_admin_cat.json()["name"] == "Games"

    r_admin_sub = client.patch(
        f"/api/v1/subcategories/{sub['id']}",
        json={"name": "Story RPG"},
        headers=admin_user["headers"],
    )
    assert r_admin_sub.status_code == 200
    assert r_admin_sub.json()["name"] == "Story RPG"

    r_admin_item = client.patch(
        f"/api/v1/items/{item['id']}",
        data={"title": "Cyberpunk 2077 Phantom Liberty"},
        headers=admin_user["headers"],
    )
    assert r_admin_item.status_code == 200
    assert r_admin_item.json()["title"] == "Cyberpunk 2077 Phantom Liberty"


def test_direct_edit_typo_fix_and_duplicate_conflict(
    client: TestClient,
    admin_user: dict[str, Any],
) -> None:
    cat1 = _create_category(client, admin_user["headers"], "Cyberpunk")
    _create_category(client, admin_user["headers"], "Board Games")

    # Typo fix on self succeeds
    r_cat_fix = client.patch(
        f"/api/v1/categories/{cat1['id']}",
        json={"name": "Cyberpunk 2077"},
        headers=admin_user["headers"],
    )
    assert r_cat_fix.status_code == 200
    assert r_cat_fix.json()["name"] == "Cyberpunk 2077"

    # Renaming into a similar (non-exact) category name is allowed
    r_cat_similar = client.patch(
        f"/api/v1/categories/{cat1['id']}",
        json={"name": "Board Game"},
        headers=admin_user["headers"],
    )
    assert r_cat_similar.status_code == 200
    assert r_cat_similar.json()["name"] == "Board Game"

    # Renaming into an EXACT existing category name triggers 409
    r_cat_exact_dup = client.patch(
        f"/api/v1/categories/{cat1['id']}",
        json={"name": "Board Games"},
        headers=admin_user["headers"],
    )
    assert r_cat_exact_dup.status_code == 409
    assert r_cat_exact_dup.json()["detail"] == "Category with this name already exists"

    sub1 = _create_subcategory(client, admin_user["headers"], cat1["id"], "Sci-Fi")
    _create_subcategory(client, admin_user["headers"], cat1["id"], "Detective")

    r_sub_fix = client.patch(
        f"/api/v1/subcategories/{sub1['id']}",
        json={"name": "Sci-Fi Noir"},
        headers=admin_user["headers"],
    )
    assert r_sub_fix.status_code == 200
    assert r_sub_fix.json()["name"] == "Sci-Fi Noir"

    # Renaming subcategory to a similar or even identical name is allowed
    r_sub_similar = client.patch(
        f"/api/v1/subcategories/{sub1['id']}",
        json={"name": "Detectives"},
        headers=admin_user["headers"],
    )
    assert r_sub_similar.status_code == 200
    assert r_sub_similar.json()["name"] == "Detectives"

    item1 = _create_item(client, admin_user["headers"], sub1["id"], title="Cyberpunk")
    _create_item(client, admin_user["headers"], sub1["id"], title="Witcher 3")

    # Typo fix "Cyberpunk" -> "Cyberpunk 2077" succeeds
    r_item_fix = client.patch(
        f"/api/v1/items/{item1['id']}",
        data={"title": "Cyberpunk 2077"},
        headers=admin_user["headers"],
    )
    assert r_item_fix.status_code == 200
    assert r_item_fix.json()["title"] == "Cyberpunk 2077"

    # Renaming item to a similar title in the same subcategory is allowed
    r_item_similar = client.patch(
        f"/api/v1/items/{item1['id']}",
        data={"title": "Witcher three"},
        headers=admin_user["headers"],
    )
    assert r_item_similar.status_code == 200
    assert r_item_similar.json()["title"] == "Witcher three"


def test_edit_request_and_moderation_approve_category_exact_duplicate_conflict(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
) -> None:
    cat1 = _create_category(client, regular_user["headers"], "Cinema")
    _create_category(client, regular_user["headers"], "Theater")
    cat3 = _create_category(client, regular_user["headers"], "Radio")

    # Submitting an edit request with a similar (non-exact) category name succeeds
    r_similar = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat1["id"],
            "proposed_name": "Theaters",
            "reason": "Plural form",
        },
        headers=regular_user["headers"],
    )
    assert r_similar.status_code == 201, r_similar.text

    # Submitting an edit request with an EXACT duplicate category name returns 409
    r_exact = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat3["id"],
            "proposed_name": "Theater",
            "reason": "Exact duplicate test",
        },
        headers=regular_user["headers"],
    )
    assert r_exact.status_code == 409
    assert r_exact.json()["detail"] == "Category with this name already exists"

    # Deferred conflict: category created while edit request is pending -> approve returns 409
    r_pending = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat3["id"],
            "proposed_name": "Podcasts",
            "reason": "Rename Radio to Podcasts",
        },
        headers=regular_user["headers"],
    )
    assert r_pending.status_code == 201, r_pending.text
    pending_id = r_pending.json()["id"]

    # Another category takes the exact name "Podcasts" before moderation approves
    _create_category(client, moderator_user["headers"], "Podcasts")

    r_approve_conflict = client.post(
        f"/api/v1/moderation/edit-requests/{pending_id}/approve",
        headers=moderator_user["headers"],
    )
    assert r_approve_conflict.status_code == 409
    assert r_approve_conflict.json()["detail"] == "Category with this name already exists"
    assert client.get(f"/api/v1/categories/{cat3['id']}").json()["name"] == "Radio"


def test_direct_item_photo_replacement_creates_webp_and_deletes_old_files(
    client: TestClient,
    moderator_user: dict[str, Any],
    tmp_storage: Path,
) -> None:
    cat = _create_category(client, moderator_user["headers"], "Movies")
    sub = _create_subcategory(client, moderator_user["headers"], cat["id"], "Neo-Noir")
    item = _create_item(client, moderator_user["headers"], sub["id"], title="Blade Runner")

    old_orig = _storage_file(tmp_storage, item["photo"]["url"])
    old_thumb = _storage_file(tmp_storage, item["photo"]["thumbnail_url"])
    assert old_orig.is_file()
    assert old_thumb.is_file()

    new_photo_bytes = make_image_bytes("JPEG", (1200, 1600), (240, 80, 40))
    resp = client.patch(
        f"/api/v1/items/{item['id']}",
        files={"photo": ("new_cover.jpg", new_photo_bytes, "image/jpeg")},
        headers=moderator_user["headers"],
    )
    assert resp.status_code == 200, resp.text
    updated = resp.json()

    assert updated["photo"]["url"].endswith(".webp")
    assert updated["photo"]["thumbnail_url"].endswith(".webp")
    assert updated["photo"]["url"] != item["photo"]["url"]

    new_orig = _storage_file(tmp_storage, updated["photo"]["url"])
    new_thumb = _storage_file(tmp_storage, updated["photo"]["thumbnail_url"])
    assert new_orig.is_file()
    assert new_thumb.is_file()

    with Image.open(new_thumb) as thumb_img:
        assert thumb_img.format == "WEBP"
        assert thumb_img.size == (600, 800)

    # Old files must be cleaned up from disk
    assert not old_orig.exists()
    assert not old_thumb.exists()


# ---------------------------------------------------------------------------
# 2. User edit requests (POST /api/v1/edit-requests, GET /mine)
# ---------------------------------------------------------------------------


def test_edit_request_creation_permissions_validation_and_mine_list(
    client: TestClient,
    regular_user: dict[str, Any],
    second_user: dict[str, Any],
) -> None:
    cat = _create_category(client, regular_user["headers"], "Music")
    sub = _create_subcategory(client, regular_user["headers"], cat["id"], "Hip Hop")
    item = _create_item(
        client,
        regular_user["headers"],
        sub["id"],
        title="Illmatic",
        description="Classic debut album",
    )

    # Non-creator gets 403 for category, subcategory, and item
    for entity_type, entity_id, proposed_name in (
        ("category", cat["id"], "Music Vault"),
        ("subcategory", sub["id"], "East Coast Hip Hop"),
        ("item", item["id"], "Illmatic XX"),
    ):
        r_forbidden = client.post(
            "/api/v1/edit-requests",
            data={
                "entity_type": entity_type,
                "entity_id": entity_id,
                "proposed_name": proposed_name,
                "reason": "Not my entry",
            },
            headers=second_user["headers"],
        )
        assert r_forbidden.status_code == 403

    # Request without actual changes -> 422
    r_no_changes = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "item",
            "entity_id": item["id"],
            "proposed_name": "Illmatic",
            "proposed_description": "Classic debut album",
            "reason": "Nothing really changed",
        },
        headers=regular_user["headers"],
    )
    assert r_no_changes.status_code == 422

    # Photo upload for non-item entity -> 422
    r_photo_on_cat = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat["id"],
            "proposed_name": "Music Archive",
            "reason": "Testing photo on category",
        },
        files={"photo": ("bad.png", make_image_bytes(), "image/png")},
        headers=regular_user["headers"],
    )
    assert r_photo_on_cat.status_code == 422

    # Creator submits edit requests for category, subcategory, and item (with new cover)
    r_cat_req = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat["id"],
            "proposed_name": "Music Releases",
            "reason": "More accurate category name",
        },
        headers=regular_user["headers"],
    )
    assert r_cat_req.status_code == 201, r_cat_req.text
    cat_req = r_cat_req.json()
    assert cat_req["status"] == "pending"
    assert cat_req["current_name"] == "Music"
    assert cat_req["proposed_name"] == "Music Releases"

    # Duplicate pending edit request on the same entity -> 409
    r_dup_pending = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat["id"],
            "proposed_name": "Music Stuff",
            "reason": "Second pending request",
        },
        headers=regular_user["headers"],
    )
    assert r_dup_pending.status_code == 409

    r_sub_req = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "subcategory",
            "entity_id": sub["id"],
            "proposed_name": "Boom Bap",
            "reason": "Narrow down genre",
        },
        headers=regular_user["headers"],
    )
    assert r_sub_req.status_code == 201, r_sub_req.text

    r_item_req = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "item",
            "entity_id": item["id"],
            "proposed_name": "Illmatic (1994)",
            "proposed_description": "Nas debut studio album released in 1994",
            "reason": "Add release year and crisp cover",
        },
        files={"photo": ("hd.png", make_image_bytes("PNG", (900, 1200), (255, 200, 0)), "image/png")},
        headers=regular_user["headers"],
    )
    assert r_item_req.status_code == 201, r_item_req.text
    item_req = r_item_req.json()
    assert item_req["proposed_photo_url"].endswith(".webp")
    assert item_req["proposed_thumbnail_url"].endswith(".webp")

    # GET /api/v1/edit-requests/mine returns all 3 requests for regular_user, 0 for second_user
    mine_resp = client.get("/api/v1/edit-requests/mine", headers=regular_user["headers"])
    assert mine_resp.status_code == 200
    mine_ids = {r["id"] for r in mine_resp.json()}
    assert mine_ids == {cat_req["id"], r_sub_req.json()["id"], item_req["id"]}

    other_mine = client.get("/api/v1/edit-requests/mine", headers=second_user["headers"])
    assert other_mine.status_code == 200
    assert other_mine.json() == []


# ---------------------------------------------------------------------------
# 3. Moderation of edit requests (inbox, list, approve, reject)
# ---------------------------------------------------------------------------


def test_moderation_inbox_and_approve_edit_request_with_photo_cleanup(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
    tmp_storage: Path,
) -> None:
    cat = _create_category(client, regular_user["headers"], "Anime")
    sub = _create_subcategory(client, regular_user["headers"], cat["id"], "Mecha")
    item = _create_item(
        client,
        regular_user["headers"],
        sub["id"],
        title="Evangelion",
        description="Old description",
        color=(50, 50, 200),
    )

    old_orig = _storage_file(tmp_storage, item["photo"]["url"])
    old_thumb = _storage_file(tmp_storage, item["photo"]["thumbnail_url"])
    assert old_orig.is_file()
    assert old_thumb.is_file()

    req_cat = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "category",
            "entity_id": cat["id"],
            "proposed_name": "Anime & OVA",
            "reason": "Include OVA releases",
        },
        headers=regular_user["headers"],
    ).json()

    req_item = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "item",
            "entity_id": item["id"],
            "proposed_name": "Neon Genesis Evangelion",
            "proposed_description": "Full official title and synopsis",
            "reason": "Fix full title and replace cover",
        },
        files={"photo": ("eva.png", make_image_bytes("PNG", (1000, 1400), (180, 40, 220)), "image/png")},
        headers=regular_user["headers"],
    ).json()

    draft_orig = _storage_file(tmp_storage, req_item["proposed_photo_url"])
    draft_thumb = _storage_file(tmp_storage, req_item["proposed_thumbnail_url"])
    assert draft_orig.is_file()
    assert draft_thumb.is_file()

    # Regular user cannot access moderation endpoints
    assert (
        client.get("/api/v1/moderation/edit-requests", headers=regular_user["headers"]).status_code
        == 403
    )

    # Inbox reflects 2 pending edit requests
    inbox = client.get("/api/v1/moderation/inbox", headers=moderator_user["headers"]).json()
    assert inbox["counts"]["pending_edit_requests"] == 2

    pending_list = client.get(
        "/api/v1/moderation/edit-requests?status=pending",
        headers=moderator_user["headers"],
    ).json()
    assert {r["id"] for r in pending_list} == {req_cat["id"], req_item["id"]}

    # Approve item edit request
    approve_resp = client.post(
        f"/api/v1/moderation/edit-requests/{req_item['id']}/approve",
        headers=moderator_user["headers"],
    )
    assert approve_resp.status_code == 200, approve_resp.text
    approved = approve_resp.json()
    assert approved["status"] == "approved"
    assert approved["reviewer_id"] == moderator_user["user"].id
    assert approved["reviewed_at"] is not None

    # Double-approve is rejected with 400
    assert (
        client.post(
            f"/api/v1/moderation/edit-requests/{req_item['id']}/approve",
            headers=moderator_user["headers"],
        ).status_code
        == 400
    )

    # Item entity is updated with new title, description, and cover
    updated_item = client.get(f"/api/v1/items/{item['id']}").json()
    assert updated_item["title"] == "Neon Genesis Evangelion"
    assert updated_item["description"] == "Full official title and synopsis"
    assert updated_item["photo"]["url"] == req_item["proposed_photo_url"]
    assert updated_item["photo"]["thumbnail_url"] == req_item["proposed_thumbnail_url"]

    # Old photo files deleted, new WebP files remain valid
    assert not old_orig.exists()
    assert not old_thumb.exists()
    assert draft_orig.is_file()
    assert draft_thumb.is_file()
    with Image.open(draft_thumb) as thumb_img:
        assert thumb_img.format == "WEBP"
        assert thumb_img.size == (600, 800)

    # Approve category edit request as well
    r_approve_cat = client.post(
        f"/api/v1/moderation/edit-requests/{req_cat['id']}/approve",
        headers=moderator_user["headers"],
    )
    assert r_approve_cat.status_code == 200
    assert client.get(f"/api/v1/categories/{cat['id']}").json()["name"] == "Anime & OVA"

    # Inbox count drops to 0 and status=approved lists both
    inbox_after = client.get("/api/v1/moderation/inbox", headers=moderator_user["headers"]).json()
    assert inbox_after["counts"]["pending_edit_requests"] == 0

    approved_list = client.get(
        "/api/v1/moderation/edit-requests?status=approved",
        headers=moderator_user["headers"],
    ).json()
    assert {r["id"] for r in approved_list} == {req_cat["id"], req_item["id"]}

    # Requester received moderation_edit_approved notifications
    notifs = client.get("/api/v1/notifications", headers=regular_user["headers"]).json()["items"]
    approved_notifs = [n for n in notifs if n["kind"] == "moderation_edit_approved"]
    assert len(approved_notifs) == 2


def test_moderation_reject_edit_request_validates_comment_cleans_draft_and_notifies(
    client: TestClient,
    regular_user: dict[str, Any],
    moderator_user: dict[str, Any],
    tmp_storage: Path,
) -> None:
    cat = _create_category(client, regular_user["headers"], "Books")
    sub = _create_subcategory(client, regular_user["headers"], cat["id"], "Sci-Fi")
    item = _create_item(
        client,
        regular_user["headers"],
        sub["id"],
        title="Dune",
        description="Original Dune description",
    )

    orig_file = _storage_file(tmp_storage, item["photo"]["url"])
    orig_thumb = _storage_file(tmp_storage, item["photo"]["thumbnail_url"])

    req = client.post(
        "/api/v1/edit-requests",
        data={
            "entity_type": "item",
            "entity_id": item["id"],
            "proposed_name": "Dune Messiah",
            "reason": "Wrong sequel cover",
        },
        files={"photo": ("draft.png", make_image_bytes("PNG", (700, 1000), (10, 200, 100)), "image/png")},
        headers=regular_user["headers"],
    ).json()

    draft_orig = _storage_file(tmp_storage, req["proposed_photo_url"])
    draft_thumb = _storage_file(tmp_storage, req["proposed_thumbnail_url"])
    assert draft_orig.is_file()
    assert draft_thumb.is_file()

    # Comment shorter than 3 chars (or whitespace) -> 422
    for bad_comment in ("", "  ", "no"):
        r_bad = client.post(
            f"/api/v1/moderation/edit-requests/{req['id']}/reject",
            json={"comment": bad_comment},
            headers=moderator_user["headers"],
        )
        assert r_bad.status_code == 422

    # Draft files still exist while request is pending
    assert draft_orig.is_file()
    assert draft_thumb.is_file()

    reject_reason = "Это другая книга, создайте отдельный объект"
    r_reject = client.post(
        f"/api/v1/moderation/edit-requests/{req['id']}/reject",
        json={"comment": reject_reason},
        headers=moderator_user["headers"],
    )
    assert r_reject.status_code == 200, r_reject.text
    rejected = r_reject.json()
    assert rejected["status"] == "rejected"
    assert rejected["review_comment"] == reject_reason
    assert rejected["reviewer_id"] == moderator_user["user"].id
    assert rejected["reviewed_at"] is not None

    # Draft cover files are removed from disk; original item photo & title remain intact
    assert not draft_orig.exists()
    assert not draft_thumb.exists()
    assert orig_file.is_file()
    assert orig_thumb.is_file()

    current_item = client.get(f"/api/v1/items/{item['id']}").json()
    assert current_item["title"] == "Dune"
    assert current_item["description"] == "Original Dune description"

    # Notification created with kind=moderation_edit_rejected and rejection reason in body
    notifs = client.get("/api/v1/notifications", headers=regular_user["headers"]).json()["items"]
    rejected_notifs = [n for n in notifs if n["kind"] == "moderation_edit_rejected"]
    assert len(rejected_notifs) == 1
    assert reject_reason in rejected_notifs[0]["body"]

    # Inbox count is back to 0
    inbox = client.get("/api/v1/moderation/inbox", headers=moderator_user["headers"]).json()
    assert inbox["counts"]["pending_edit_requests"] == 0
