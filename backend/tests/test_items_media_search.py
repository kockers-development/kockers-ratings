from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image
import pytest

from app.config import settings
from tests.conftest import make_image_bytes


@pytest.mark.parametrize(
    ("fmt", "filename", "mime", "mode", "color"),
    [
        ("PNG", "cover.png", "image/png", "RGBA", (200, 80, 40, 180)),
        ("JPEG", "cover.jpg", "image/jpeg", "RGB", (40, 120, 220)),
        ("WEBP", "cover.webp", "image/webp", "RGB", (163, 216, 66)),
    ],
)
def test_create_item_with_valid_formats_generates_400x700_jpeg_thumbnail(
    client: TestClient,
    tmp_storage: Path,
    regular_user: dict,
    sample_catalog: dict,
    fmt: str,
    filename: str,
    mime: str,
    mode: str,
    color: tuple,
):
    sub_id = sample_catalog["subcategory"].id
    img_bytes = make_image_bytes(fmt=fmt, size=(900, 600), color=color, mode=mode)

    resp = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": f"Poster {fmt}",
            "description": f"Valid {fmt} upload test.",
            "subcategory_id": sub_id,
        },
        files={"photo": (filename, img_bytes, mime)},
    )
    assert resp.status_code == 201
    item = resp.json()
    assert item["photo"] is not None
    assert item["photo"]["url"].startswith("/storage/items/")
    assert item["photo"]["thumbnail_url"].startswith("/storage/items/thumbnails/")
    assert item["photo"]["thumbnail_url"].endswith(".webp")

    orig_path = tmp_storage / item["photo"]["url"].removeprefix("/storage/")
    thumb_path = tmp_storage / item["photo"]["thumbnail_url"].removeprefix("/storage/")
    assert orig_path.is_file()
    assert thumb_path.is_file()

    with Image.open(thumb_path) as thumb:
        assert thumb.format == "WEBP"
        assert thumb.size == (600, 800)

    # Verify static serving + CORS headers for node-vibrant
    static_resp = client.get(item["photo"]["thumbnail_url"])
    assert static_resp.status_code == 200
    assert static_resp.headers.get("access-control-allow-origin") == "*"


@pytest.mark.parametrize(
    ("filename", "content", "mime"),
    [
        ("evil.svg", b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>", "image/svg+xml"),
        ("notes.txt", b"just plain text, not an image", "text/plain"),
        ("fake.jpg", b"\xff\xd8\xffcorrupted-bytes", "image/jpeg"),
        ("empty.png", b"", "image/png"),
    ],
)
def test_create_item_rejects_invalid_files(
    client: TestClient,
    tmp_storage: Path,
    regular_user: dict,
    sample_catalog: dict,
    filename: str,
    content: bytes,
    mime: str,
):
    resp = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Bad Upload Item",
            "description": "Should be rejected cleanly.",
            "subcategory_id": sample_catalog["subcategory"].id,
        },
        files={"photo": (filename, content, mime)},
    )
    assert resp.status_code == 400
    # Ensure no files were leaked to storage
    saved_files = [p for p in (tmp_storage / "items").rglob("*") if p.is_file()]
    assert saved_files == []


def test_create_item_rejects_oversized_upload(
    client: TestClient,
    regular_user: dict,
    sample_catalog: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 1)
    oversized = b"\x00" * (1 * 1024 * 1024 + 64)

    resp = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Too Big Item",
            "description": "Exceeds size cap.",
            "subcategory_id": sample_catalog["subcategory"].id,
        },
        files={"photo": ("huge.jpg", oversized, "image/jpeg")},
    )
    assert resp.status_code == 413


def test_item_deletion_rbac_and_disk_cleanup(
    client: TestClient,
    tmp_storage: Path,
    regular_user: dict,
    admin_user: dict,
    sample_catalog: dict,
):
    created = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Deletable Poster",
            "description": "Will be removed by admin.",
            "subcategory_id": sample_catalog["subcategory"].id,
        },
        files={"photo": ("del.png", make_image_bytes("PNG"), "image/png")},
    ).json()

    orig_path = tmp_storage / created["photo"]["url"].removeprefix("/storage/")
    thumb_path = tmp_storage / created["photo"]["thumbnail_url"].removeprefix("/storage/")
    assert orig_path.is_file() and thumb_path.is_file()

    # Non-admin & unauthenticated forbidden/unauthorized
    assert client.delete(f"/api/v1/items/{created['id']}").status_code == 401
    assert (
        client.delete(
            f"/api/v1/items/{created['id']}", headers=regular_user["headers"]
        ).status_code
        == 403
    )
    assert orig_path.is_file() and thumb_path.is_file()

    # Admin deletes item -> 200 and files deleted from disk
    del_resp = client.delete(
        f"/api/v1/items/{created['id']}", headers=admin_user["headers"]
    )
    assert del_resp.status_code == 200
    assert del_resp.json() == {
        "detail": "Item deleted",
        "deleted_ratings_count": 0,
        "deleted_children_count": 0,
    }
    assert client.get(f"/api/v1/items/{created['id']}").status_code == 404
    assert not orig_path.exists()
    assert not thumb_path.exists()


def test_catalog_endpoints_return_real_aggregates_and_favorite_flag(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
    sample_catalog: dict,
):
    sub_id = sample_catalog["subcategory"].id

    item = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Neon Concrete",
            "description": "Midnight brutalist cinema.",
            "subcategory_id": sub_id,
        },
        files={"photo": ("neon.jpg", make_image_bytes("JPEG"), "image/jpeg")},
    ).json()
    item_id = item["id"]

    # Unrated check: avg_result is real float 0.0 (NOT null!)
    assert isinstance(item["avg_result"], float)
    assert item["avg_result"] == 0.0
    assert item["ratings_count"] == 0
    assert item["icon"] == "dirt"
    assert item["is_favorite"] is False

    # Two users rate the item
    r1 = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 5,
            "structure": 5,
            "meaning": 5,
            "re_experience": 5,
            "impression": 10,
        },
    ).json()
    r2 = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=second_user["headers"],
        json={
            "idea": 4,
            "quality": 4,
            "emotion": 4,
            "structure": 4,
            "meaning": 4,
            "re_experience": 4,
            "impression": 8,
        },
    ).json()
    expected_avg = round((r1["result"] + r2["result"]) / 2, 2)

    # Regular user favorites the item
    assert (
        client.post(
            f"/api/v1/items/{item_id}/favorite", headers=regular_user["headers"]
        ).json()["is_favorite"]
        is True
    )

    def _assert_item_payload(payload: dict, expected_fav: bool):
        assert isinstance(payload["avg_result"], float)
        assert payload["avg_result"] == expected_avg
        assert payload["ratings_count"] == 2
        assert payload["icon"] == "platinum"  # avg of 25.0 and 20.0 = 22.50 -> platinum in v2.3
        assert payload["is_favorite"] is expected_fav
        attrs = payload["avg_attributes"]
        assert attrs == {
            "idea": 4.5,
            "quality": 4.5,
            "emotion": 4.5,
            "structure": 4.5,
            "meaning": 4.5,
            "re_experience": 4.5,
            "impression": 9.0,
        }

    # 1) GET /items/{id}
    _assert_item_payload(
        client.get(f"/api/v1/items/{item_id}", headers=regular_user["headers"]).json(),
        expected_fav=True,
    )
    _assert_item_payload(client.get(f"/api/v1/items/{item_id}").json(), expected_fav=False)

    # 2) GET /items/popular
    _assert_item_payload(
        client.get("/api/v1/items/popular", headers=regular_user["headers"]).json(),
        expected_fav=True,
    )

    # 3) GET /subcategories/{id}/items
    sub_items = client.get(
        f"/api/v1/subcategories/{sub_id}/items", headers=regular_user["headers"]
    ).json()
    assert len(sub_items) == 1
    _assert_item_payload(sub_items[0], expected_fav=True)

    # 4) GET /categories/popular
    pop_cats = client.get(
        "/api/v1/categories/popular", headers=regular_user["headers"]
    ).json()
    assert len(pop_cats) == 1
    assert len(pop_cats[0]["items"]) == 1
    _assert_item_payload(pop_cats[0]["items"][0], expected_fav=True)
    _assert_item_payload(pop_cats[0]["subcategories"][0]["items"][0], expected_fav=True)


def test_search_items_filters_sorting_and_pagination(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
    admin_user: dict,
):
    headers = regular_user["headers"]

    # Create two categories and subcategories
    cat_films = client.post("/api/v1/categories", headers=headers, json={"name": "Films"}).json()
    cat_music = client.post("/api/v1/categories", headers=headers, json={"name": "Music"}).json()

    sub_thriller = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Thriller", "category_id": cat_films["id"]},
    ).json()
    sub_drama = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "Drama", "category_id": cat_films["id"]},
    ).json()
    sub_edm = client.post(
        "/api/v1/subcategories",
        headers=headers,
        json={"name": "EDM", "category_id": cat_music["id"]},
    ).json()

    def _upload(title: str, desc: str, sub_id: str) -> str:
        r = client.post(
            "/api/v1/items",
            headers=headers,
            data={"title": title, "description": desc, "subcategory_id": sub_id},
            files={"photo": ("p.png", make_image_bytes("PNG"), "image/png")},
        )
        assert r.status_code == 201
        return r.json()["id"]

    # Item 1: Diamond (25.00), 1 rating
    id_diamond = _upload("Neon Drift", "High-octane midnight chase", sub_thriller["id"])
    client.post(
        f"/api/v1/items/{id_diamond}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5, "quality": 5, "emotion": 5, "structure": 5,
            "meaning": 5, "re_experience": 5, "impression": 10,
        },
    )

    # Item 2: Silver (14.60), 3 ratings (most rated!)
    id_silver = _upload("Concrete Echo", "Quiet urban drama study", sub_drama["id"])
    for u in (regular_user, second_user, admin_user):
        client.post(
            f"/api/v1/items/{id_silver}/ratings",
            headers=u["headers"],
            json={
                "idea": 3, "quality": 3, "emotion": 3, "structure": 3,
                "meaning": 3, "re_experience": 3, "impression": 4,
            },
        )

    # Item 3: Dirt (4.80), 1 rating, in Music/EDM
    id_dirt = _upload("Static Acid", "100% noisy midnight bass", sub_edm["id"])
    client.post(
        f"/api/v1/items/{id_dirt}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 1, "quality": 1, "emotion": 1, "structure": 1,
            "meaning": 1, "re_experience": 1, "impression": 1,
        },
    )

    # 1) Text search (matches title or description, case-insensitive)
    q_res = client.get("/api/v1/items/search", params={"q": "midnight"}).json()
    assert q_res["total"] == 2
    assert {it["id"] for it in q_res["items"]} == {id_diamond, id_dirt}

    # Escaped LIKE wildcard '%' should only match literal '%'
    pct_res = client.get("/api/v1/items/search", params={"q": "100%"}).json()
    assert pct_res["total"] == 1
    assert pct_res["items"][0]["id"] == id_dirt

    # 2) Category and subcategory filters
    cat_res = client.get(
        "/api/v1/items/search", params={"category_id": cat_films["id"]}
    ).json()
    assert cat_res["total"] == 2
    assert {it["id"] for it in cat_res["items"]} == {id_diamond, id_silver}

    sub_res = client.get(
        "/api/v1/items/search", params={"subcategory_id": sub_drama["id"]}
    ).json()
    assert sub_res["total"] == 1
    assert sub_res["items"][0]["id"] == id_silver

    # 3) Rank filters
    assert [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"rank": "diamond"}).json()["items"]
    ] == [id_diamond]
    assert [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"rank": "silver"}).json()["items"]
    ] == [id_silver]
    assert [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"rank": "dirt"}).json()["items"]
    ] == [id_dirt]
    assert client.get("/api/v1/items/search", params={"rank": "gold"}).json()["total"] == 0

    # 4) Sorting: top_rated, most_rated, newest
    top_ids = [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"sort": "top_rated"}).json()["items"]
    ]
    assert top_ids == [id_diamond, id_silver, id_dirt]

    most_ids = [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"sort": "most_rated"}).json()["items"]
    ]
    assert most_ids[0] == id_silver

    newest_ids = [
        it["id"]
        for it in client.get("/api/v1/items/search", params={"sort": "newest"}).json()["items"]
    ]
    assert newest_ids == [id_dirt, id_silver, id_diamond]

    # 5) Pagination: limit + offset
    page1 = client.get(
        "/api/v1/items/search", params={"sort": "top_rated", "limit": 2, "offset": 0}
    ).json()
    assert page1["total"] == 3
    assert [it["id"] for it in page1["items"]] == [id_diamond, id_silver]

    page2 = client.get(
        "/api/v1/items/search", params={"sort": "top_rated", "limit": 2, "offset": 2}
    ).json()
    assert page2["total"] == 3
    assert [it["id"] for it in page2["items"]] == [id_dirt]


def test_popular_item_balances_score_and_vote_count(
    client: TestClient,
    sample_catalog: dict,
    regular_user: dict,
    second_user: dict,
    admin_user: dict,
):
    sub_id = sample_catalog["subcategory"].id

    def _create(title: str) -> str:
        res = client.post(
            "/api/v1/items",
            headers=regular_user["headers"],
            data={"title": title, "description": "desc", "subcategory_id": sub_id},
            files={"photo": ("p.jpg", make_image_bytes("JPEG"), "image/jpeg")},
        )
        assert res.status_code == 201
        return res.json()["id"]

    def _rate(item_id: str, user_headers: dict, val: int, imp: int):
        res = client.post(
            f"/api/v1/items/{item_id}/ratings",
            headers=user_headers,
            json={
                "idea": val,
                "quality": val,
                "emotion": val,
                "structure": val,
                "meaning": val,
                "re_experience": val,
                "impression": imp,
            },
        )
        assert res.status_code == 201

    # Item A: single perfect vote (25.00, 1 vote)
    id_single_high = _create("Single High")
    _rate(id_single_high, regular_user["headers"], 5, 10)

    # Item B: high score with 2 votes (21.60 avg, 2 votes) — should beat single 25.00
    id_multi_high = _create("Multi High")
    _rate(id_multi_high, regular_user["headers"], 4, 9)
    _rate(id_multi_high, second_user["headers"], 5, 8)

    # Item C: many votes (3 votes) but low score (dirt) — should NOT win
    id_many_low = _create("Many Low")
    _rate(id_many_low, regular_user["headers"], 1, 2)
    _rate(id_many_low, second_user["headers"], 1, 2)
    _rate(id_many_low, admin_user["headers"], 1, 2)

    popular = client.get("/api/v1/items/popular").json()
    assert popular is not None
    assert popular["id"] == id_multi_high
    assert popular["ratings_count"] == 2
