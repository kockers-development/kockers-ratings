from fastapi.testclient import TestClient
import pytest

from app.services.ranking import calculate_result, get_rank_icon
from tests.conftest import make_image_bytes


# ---------------------------------------------------------------------------
# Rating formula & rank boundary unit tests
# ---------------------------------------------------------------------------


def test_rating_formula_bounds():
    # Minimum possible in v2.3: all 1s -> raw=4.80, penalty=9.60, clamped to 1.00
    assert calculate_result(1, 1, 1, 1, 1, 1, 1) == 1.00
    # All 1s except impression=2 -> raw=5.00, penalty=9.20, clamped to 1.00
    assert calculate_result(1, 1, 1, 1, 1, 1, 2) == 1.00
    # All 2s (no penalty): 2 * (1.0 + 0.9 + 0.8 + 0.7 + 0.6 + 0.6 + 0.2) = 9.60
    assert calculate_result(2, 2, 2, 2, 2, 2, 2) == 9.60
    # Maximum possible: six 5s + impression 10 -> 25.00
    assert calculate_result(5, 5, 5, 5, 5, 5, 10) == 25.00
    # Mixed mid-score: 0.8*4 + 1.0*5 + 0.9*3 + 0.7*4 + 0.6*2 + 0.6*3 + 0.2*7 = 18.10
    assert calculate_result(4, 5, 3, 4, 2, 3, 7) == 18.10


@pytest.mark.parametrize(
    ("score", "expected_icon"),
    [
        (1.00, "dirt"),
        (5.99, "dirt"),
        (6.00, "bronze"),
        (10.99, "bronze"),
        (11.00, "silver"),
        (15.49, "silver"),
        (15.50, "gold"),
        (19.49, "gold"),
        (19.50, "platinum"),
        (22.99, "platinum"),
        (23.00, "diamond"),
        (25.00, "diamond"),
    ],
)
def test_rank_icon_boundary_thresholds(score: float, expected_icon: str):
    assert get_rank_icon(score) == expected_icon


# ---------------------------------------------------------------------------
# Ratings API tests
# ---------------------------------------------------------------------------


def _create_test_item(client: TestClient, headers: dict, sub_id: str, title: str = "Test Object") -> str:
    resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={"title": title, "description": "Solid test object.", "subcategory_id": sub_id},
        files={"photo": ("cover.png", make_image_bytes("PNG"), "image/png")},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_rating_server_computation_validation_duplicate_and_already_rated(
    client: TestClient,
    regular_user: dict,
    sample_catalog: dict,
):
    headers = regular_user["headers"]
    item_id = _create_test_item(client, headers, sample_catalog["subcategory"].id)

    # Before rating: already-rated is False
    before = client.get(f"/api/v1/items/{item_id}/already-rated", headers=headers)
    assert before.status_code == 200
    assert before.json() == {"already_rated": False, "rating": None}

    # Out-of-range criteria rejected with 422
    invalid_payloads = [
        {"idea": 0, "quality": 3, "emotion": 3, "structure": 3, "meaning": 3, "re_experience": 3, "impression": 5},
        {"idea": 6, "quality": 3, "emotion": 3, "structure": 3, "meaning": 3, "re_experience": 3, "impression": 5},
        {"idea": 3, "quality": 3, "emotion": 3, "structure": 3, "meaning": 3, "re_experience": 0, "impression": 5},
        {"idea": 3, "quality": 3, "emotion": 3, "structure": 3, "meaning": 3, "re_experience": 3, "impression": 0},
        {"idea": 3, "quality": 3, "emotion": 3, "structure": 3, "meaning": 3, "re_experience": 3, "impression": 11},
    ]
    for bad_payload in invalid_payloads:
        bad_resp = client.post(
            f"/api/v1/items/{item_id}/ratings", headers=headers, json=bad_payload
        )
        assert bad_resp.status_code == 422

    # Submit valid rating WITH tampered `result` and `icon` -> server MUST ignore tampering!
    submit = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=headers,
        json={
            "idea": 1,
            "quality": 1,
            "emotion": 1,
            "structure": 1,
            "meaning": 1,
            "re_experience": 1,
            "impression": 1,
            "description": "  Honest low score  ",
            "result": 25.0,
            "icon": "diamond",
        },
    )
    assert submit.status_code == 201
    created = submit.json()
    assert created["result"] == 1.00
    assert created["raw_result"] == 4.80
    assert created["penalty"] == 9.60
    assert created["icon"] == "dirt"
    assert created["description"] == "Honest low score"
    assert created["user"]["id"] == regular_user["user"].id

    # Duplicate rating by same user on same item -> 409
    dup = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=headers,
        json={
            "idea": 5, "quality": 5, "emotion": 5, "structure": 5,
            "meaning": 5, "re_experience": 5, "impression": 10,
        },
    )
    assert dup.status_code == 409

    # already-rated now returns True + exact rating
    after = client.get(f"/api/v1/items/{item_id}/already-rated", headers=headers)
    assert after.status_code == 200
    after_data = after.json()
    assert after_data["already_rated"] is True
    assert after_data["rating"]["id"] == created["id"]
    assert after_data["rating"]["result"] == 1.00


def test_delete_rating_rbac_and_avg_recalculation(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
    admin_user: dict,
    sample_catalog: dict,
):
    item_id = _create_test_item(
        client, regular_user["headers"], sample_catalog["subcategory"].id, "Recalc Film"
    )

    # regular_user rates 25.00 (diamond)
    r1 = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5, "quality": 5, "emotion": 5, "structure": 5,
            "meaning": 5, "re_experience": 5, "impression": 10,
        },
    ).json()

    # second_user rates 5.00 (dirt)
    r2 = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=second_user["headers"],
        json={
            "idea": 1, "quality": 1, "emotion": 1, "structure": 1,
            "meaning": 1, "re_experience": 1, "impression": 2,
        },
    ).json()

    # Combined average: (25.00 + 1.00) / 2 = 13.00 (silver)
    mid_item = client.get(f"/api/v1/items/{item_id}").json()
    assert mid_item["avg_result"] == 13.0
    assert mid_item["ratings_count"] == 2
    assert mid_item["icon"] == "silver"

    # Another regular user CANNOT delete regular_user's rating -> 403
    assert (
        client.delete(
            f"/api/v1/ratings/{r1['id']}", headers=second_user["headers"]
        ).status_code
        == 403
    )

    # Owner CAN delete their own rating -> 200
    owner_del = client.delete(
        f"/api/v1/ratings/{r1['id']}", headers=regular_user["headers"]
    )
    assert owner_del.status_code == 200
    assert owner_del.json() == {"deleted": True}

    # Item avg_result cleanly recalculates to second_user's 1.00 (dirt)
    after_owner_del = client.get(f"/api/v1/items/{item_id}").json()
    assert after_owner_del["avg_result"] == 1.0
    assert after_owner_del["ratings_count"] == 1
    assert after_owner_del["icon"] == "dirt"

    # Owner's already-rated is now False again
    assert (
        client.get(
            f"/api/v1/items/{item_id}/already-rated", headers=regular_user["headers"]
        ).json()["already_rated"]
        is False
    )

    # Admin CAN delete second_user's rating -> 200
    admin_del = client.delete(
        f"/api/v1/ratings/{r2['id']}", headers=admin_user["headers"]
    )
    assert admin_del.status_code == 200
    assert admin_del.json() == {"deleted": True}

    # Item avg_result cleanly resets to 0.0 / 0 ratings
    after_all_del = client.get(f"/api/v1/items/{item_id}").json()
    assert after_all_del["avg_result"] == 0.0
    assert after_all_del["ratings_count"] == 0
    assert after_all_del["icon"] == "dirt"


# ---------------------------------------------------------------------------
# Favorites tests
# ---------------------------------------------------------------------------


def test_favorites_toggle_and_persistence(
    client: TestClient,
    regular_user: dict,
    second_user: dict,
    sample_catalog: dict,
):
    sub_id = sample_catalog["subcategory"].id
    item_a = _create_test_item(client, regular_user["headers"], sub_id, "Blade Runner")
    item_b = _create_test_item(client, regular_user["headers"], sub_id, "Akira 1988")

    # Unauthenticated blocked
    assert client.get("/api/v1/favorites").status_code == 401
    assert client.post(f"/api/v1/items/{item_a}/favorite").status_code == 401

    # Unknown item -> 404
    assert (
        client.post(
            "/api/v1/items/does-not-exist/favorite", headers=regular_user["headers"]
        ).status_code
        == 404
    )

    # Toggle ON for A and B
    t1 = client.post(f"/api/v1/items/{item_a}/favorite", headers=regular_user["headers"])
    assert t1.status_code == 200
    assert t1.json() == {"item_id": item_a, "is_favorite": True}

    t2 = client.post(f"/api/v1/items/{item_b}/favorite", headers=regular_user["headers"])
    assert t2.status_code == 200
    assert t2.json() == {"item_id": item_b, "is_favorite": True}

    favs = client.get("/api/v1/favorites", headers=regular_user["headers"]).json()
    assert {f["id"] for f in favs} == {item_a, item_b}
    assert all(f["is_favorite"] is True for f in favs)

    # Favorites are isolated per user
    assert client.get("/api/v1/favorites", headers=second_user["headers"]).json() == []

    # Toggle OFF for A -> only B remains
    t3 = client.post(f"/api/v1/items/{item_a}/favorite", headers=regular_user["headers"])
    assert t3.status_code == 200
    assert t3.json() == {"item_id": item_a, "is_favorite": False}

    favs_after = client.get("/api/v1/favorites", headers=regular_user["headers"]).json()
    assert [f["id"] for f in favs_after] == [item_b]
    assert (
        client.get(f"/api/v1/items/{item_a}", headers=regular_user["headers"]).json()[
            "is_favorite"
        ]
        is False
    )


def test_long_markdown_review_enforces_length_cap(
    client: TestClient, regular_user: dict, sample_catalog: dict
):
    sub_id = sample_catalog["subcategory"].id
    item_id = _create_test_item(client, regular_user["headers"], sub_id, "Long Review Item")
    prefix = "# Deep Dive\n\n**Standout craft** and _pacing_.\n\n"

    too_long_markdown = prefix + ("A" * (5001 - len(prefix)))
    assert len(too_long_markdown) == 5001
    rejected = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 4,
            "structure": 5,
            "meaning": 4,
            "re_experience": 4,
            "impression": 9,
            "description": too_long_markdown,
        },
    )
    assert rejected.status_code == 422

    max_allowed_markdown = prefix + ("A" * (5000 - len(prefix)))
    assert len(max_allowed_markdown) == 5000
    res = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=regular_user["headers"],
        json={
            "idea": 5,
            "quality": 5,
            "emotion": 4,
            "structure": 5,
            "meaning": 4,
            "re_experience": 4,
            "impression": 9,
            "description": max_allowed_markdown,
        },
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["description"] == max_allowed_markdown
    assert len(body["description"]) == 5000
