from pathlib import Path

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.catalog import Category, Item, Photo, Subcategory
from app.services.rate_limit import clear_memory_locks
from app.services.smart_unique import (
    is_similar_title,
    levenshtein_distance,
    normalize_and_tokenize,
)
from tests.conftest import make_image_bytes


# ---------------------------------------------------------------------------
# SmartUniqueTitle unit tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("candidate", "existing"),
    [
        ("Rock", "rock"),
        ("  Hip-Hop!! ", "hip hop"),
        ("Rock EP", "Rock"),
        ("Underground Tape feat", "Underground Tape"),
        ("Part One", "Part 1"),
        ("Matrix Two", "Matrix 2"),
        ("Episode Ten", "Episode 10"),
        ("Science Fiction", "Fiction Science"),
        ("Русский Рок", "русский рок"),
        ("Триллер Часть 1", "Триллер 1"),
        ("Глава 2 Хроники", "Хроники 2"),
        ("Фантастика", "Фантастико"),  # >4 chars, Levenshtein distance = 1 <= 3
        ("Cyberpunk", "Cybrepunk"),  # transposition typo within distance <= 3
    ],
)
def test_smart_unique_detects_duplicates(candidate: str, existing: str):
    assert is_similar_title(candidate, existing) is True


@pytest.mark.parametrize(
    ("candidate", "existing"),
    [
        ("Pop", "EDM"),
        ("Rap", "Pop"),
        ("R&B", "EDM"),
        ("Art", "Car"),
        ("Rock", "Jazz"),
        ("Films", "Anime"),
        ("Комедия", "Боевик"),
        ("Музыка", "Фильмы"),
    ],
)
def test_smart_unique_allows_distinct_names(candidate: str, existing: str):
    assert is_similar_title(candidate, existing) is False


def test_normalize_and_levenshtein_helpers():
    norm, tokens = normalize_and_tokenize("  Part One — Rock EP! ")
    assert norm == "1 rock"
    assert tokens == ["1", "rock"]
    assert levenshtein_distance("кино", "кино") == 0
    assert levenshtein_distance("кино", "вино") == 1
    assert levenshtein_distance("", "abc") == 3


# ---------------------------------------------------------------------------
# SmartUniqueTitle API tests
# ---------------------------------------------------------------------------


def test_category_smart_unique_api(client: TestClient, regular_user: dict):
    headers = regular_user["headers"]

    # Distinct short names MUST NOT collide
    assert client.post("/api/v1/categories", headers=headers, json={"name": "Pop"}).status_code == 201
    assert client.post("/api/v1/categories", headers=headers, json={"name": "EDM"}).status_code == 201

    # Base category for duplicate checks
    assert client.post("/api/v1/categories", headers=headers, json={"name": "Rock"}).status_code == 201
    # Stop-word duplicate
    assert client.post("/api/v1/categories", headers=headers, json={"name": "Rock EP"}).status_code == 409

    # Number-word duplicate
    assert client.post("/api/v1/categories", headers=headers, json={"name": "Part 1"}).status_code == 201
    assert client.post("/api/v1/categories", headers=headers, json={"name": "Part One"}).status_code == 409

    # Cyrillic duplicate
    assert client.post("/api/v1/categories", headers=headers, json={"name": "Русский Рок"}).status_code == 201
    assert client.post("/api/v1/categories", headers=headers, json={"name": "русский рок!"}).status_code == 409

    # Punctuation-only title rejected with 422
    assert client.post("/api/v1/categories", headers=headers, json={"name": "!!!"}).status_code == 422


def test_subcategory_smart_unique_is_scoped_per_category(
    client: TestClient, regular_user: dict
):
    headers = regular_user["headers"]
    cat_a = client.post("/api/v1/categories", headers=headers, json={"name": "Films"}).json()["id"]
    cat_b = client.post("/api/v1/categories", headers=headers, json={"name": "Anime"}).json()["id"]

    # Same subcategory name allowed across DIFFERENT categories
    assert (
        client.post(
            "/api/v1/subcategories",
            headers=headers,
            json={"name": "Action", "category_id": cat_a},
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/v1/subcategories",
            headers=headers,
            json={"name": "Action", "category_id": cat_b},
        ).status_code
        == 201
    )

    # Colliding subcategory inside the SAME category rejected with 409
    assert (
        client.post(
            "/api/v1/subcategories",
            headers=headers,
            json={"name": "Action EP", "category_id": cat_a},
        ).status_code
        == 409
    )


# ---------------------------------------------------------------------------
# Rate-limit tests
# ---------------------------------------------------------------------------


def test_rate_limit_on_category_and_subcategory_creation(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    monkeypatch.setattr(settings, "RATE_LIMIT_SECONDS", 600)
    clear_memory_locks()

    # Category rate limit
    first_cat = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Books"},
    )
    assert first_cat.status_code == 201
    cat_id = first_cat.json()["id"]

    blocked_cat = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Games"},
    )
    assert blocked_cat.status_code == 429

    # Different user is NOT blocked by regular_user's lock
    other_user_cat = client.post(
        "/api/v1/categories",
        headers=second_user["headers"],
        json={"name": "Comics"},
    )
    assert other_user_cat.status_code == 201

    # Clearing locks lets regular_user create again
    clear_memory_locks()
    unblocked_cat = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Games"},
    )
    assert unblocked_cat.status_code == 201

    # Subcategory rate limit (independent key from category:create)
    first_sub = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Sci-Fi", "category_id": cat_id},
    )
    assert first_sub.status_code == 201

    blocked_sub = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Mystery", "category_id": cat_id},
    )
    assert blocked_sub.status_code == 429

    clear_memory_locks()
    unblocked_sub = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Mystery", "category_id": cat_id},
    )
    assert unblocked_sub.status_code == 201


# ---------------------------------------------------------------------------
# Catalog CRUD, RBAC, and Cascade Delete tests
# ---------------------------------------------------------------------------


def test_catalog_crud_rbac_and_cascade_delete(
    client: TestClient,
    db: Session,
    tmp_storage: Path,
    regular_user: dict,
    admin_user: dict,
    moderator_user: dict,
):
    # Create category and two subcategories
    cat = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Streetwear"},
    ).json()
    sub1 = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Sneakers", "category_id": cat["id"]},
    ).json()
    sub2 = client.post(
        "/api/v1/subcategories",
        headers=regular_user["headers"],
        json={"name": "Jackets", "category_id": cat["id"]},
    ).json()

    # Upload one item in each subcategory
    item1 = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={"title": "Dunk Low", "description": "Classic silhouette", "subcategory_id": sub1["id"]},
        files={"photo": ("shoe.png", make_image_bytes("PNG"), "image/png")},
    ).json()
    item2 = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={"title": "Bomber Jacket", "description": "Heavy nylon shell", "subcategory_id": sub2["id"]},
        files={"photo": ("jacket.jpg", make_image_bytes("JPEG"), "image/jpeg")},
    ).json()

    # Check read endpoints & counts
    cats_list = client.get("/api/v1/categories").json()
    assert len(cats_list) == 1
    assert cats_list[0]["subcategories_count"] == 2
    assert cats_list[0]["items_count"] == 2

    cat_detail = client.get(f"/api/v1/categories/{cat['id']}").json()
    assert cat_detail["name"] == "Streetwear"
    assert len(cat_detail["subcategories"]) == 2

    sub_list = client.get(f"/api/v1/categories/{cat['id']}/subcategories").json()
    assert len(sub_list) == 2

    sub_detail = client.get(f"/api/v1/subcategories/{sub1['id']}").json()
    assert sub_detail["category"]["name"] == "Streetwear"
    assert sub_detail["items_count"] == 1

    # Track disk files for both items
    item1_orig = tmp_storage / item1["photo"]["url"].removeprefix("/storage/")
    item1_thumb = tmp_storage / item1["photo"]["thumbnail_url"].removeprefix("/storage/")
    item2_orig = tmp_storage / item2["photo"]["url"].removeprefix("/storage/")
    item2_thumb = tmp_storage / item2["photo"]["thumbnail_url"].removeprefix("/storage/")
    assert item1_orig.is_file() and item1_thumb.is_file()
    assert item2_orig.is_file() and item2_thumb.is_file()

    # RBAC: guest -> 401, regular user -> 403
    assert client.delete(f"/api/v1/subcategories/{sub1['id']}").status_code == 401
    assert (
        client.delete(
            f"/api/v1/subcategories/{sub1['id']}", headers=regular_user["headers"]
        ).status_code
        == 403
    )
    assert (
        client.delete(
            f"/api/v1/categories/{cat['id']}", headers=regular_user["headers"]
        ).status_code
        == 403
    )

    # Moderator can delete subcategory -> cascades to item1 and cleans up item1 files
    del_sub = client.delete(
        f"/api/v1/subcategories/{sub1['id']}", headers=moderator_user["headers"]
    )
    assert del_sub.status_code == 200
    assert del_sub.json() == {"deleted": True}
    assert client.get(f"/api/v1/subcategories/{sub1['id']}").status_code == 404
    assert client.get(f"/api/v1/items/{item1['id']}").status_code == 404
    assert not item1_orig.exists() and not item1_thumb.exists()
    assert item2_orig.is_file() and item2_thumb.is_file()

    # Admin deletes category -> cascades to sub2, item2, orphan Photo rows, and disk files
    del_cat = client.delete(
        f"/api/v1/categories/{cat['id']}", headers=admin_user["headers"]
    )
    assert del_cat.status_code == 200
    assert del_cat.json() == {"deleted": True}
    assert client.get(f"/api/v1/categories/{cat['id']}").status_code == 404
    assert client.get(f"/api/v1/subcategories/{sub2['id']}").status_code == 404
    assert client.get(f"/api/v1/items/{item2['id']}").status_code == 404
    assert not item2_orig.exists() and not item2_thumb.exists()

    # Verify DB is completely clean of cascaded rows
    db.expire_all()
    assert db.scalars(select(Category)).all() == []
    assert db.scalars(select(Subcategory)).all() == []
    assert db.scalars(select(Item)).all() == []
    assert db.scalars(select(Photo)).all() == []
