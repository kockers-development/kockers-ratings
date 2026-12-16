import pytest
from fastapi.testclient import TestClient

from tests.conftest import make_image_bytes


def test_register_success_and_token_works(client: TestClient):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": "  NeonCritic  ",
            "email": "NEON@Kockers.DEV",
            "password": "supersecret123",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["token"]
    assert body["user"]["username"] == "NeonCritic"
    assert body["user"]["email"] == "neon@kockers.dev"
    assert body["user"]["role"] == "user"
    assert "id" in body["user"]
    assert "created_at" in body["user"]
    assert "password" not in body["user"]
    assert "password_hash" not in body["user"]

    me_resp = client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {body['token']}"}
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["id"] == body["user"]["id"]


def test_register_duplicate_email_and_username_rejected(client: TestClient):
    first = client.post(
        "/api/v1/auth/register",
        json={
            "username": "alpha_user",
            "email": "alpha@kockers.dev",
            "password": "password123",
        },
    )
    assert first.status_code == 201

    dup_email = client.post(
        "/api/v1/auth/register",
        json={
            "username": "beta_user",
            "email": "ALPHA@kockers.dev",
            "password": "password123",
        },
    )
    assert dup_email.status_code == 409

    dup_username = client.post(
        "/api/v1/auth/register",
        json={
            "username": "ALPHA_USER",
            "email": "beta@kockers.dev",
            "password": "password123",
        },
    )
    assert dup_username.status_code == 409


@pytest.mark.parametrize(
    "payload",
    [
        {"username": "valid_user", "email": "short@kockers.dev", "password": "1234567"},
        {"username": "valid_user", "email": "not-an-email", "password": "password123"},
        {"username": " ", "email": "blank@kockers.dev", "password": "password123"},
        {"username": "x", "email": "onechar@kockers.dev", "password": "password123"},
    ],
)
def test_register_validation_errors(client: TestClient, payload: dict):
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 422


def test_login_valid_and_invalid_credentials(client: TestClient, regular_user: dict):
    ok_resp = client.post(
        "/api/v1/auth/login",
        json={
            "email": regular_user["user"].email.upper(),
            "password": regular_user["password"],
        },
    )
    assert ok_resp.status_code == 200
    data = ok_resp.json()
    assert data["user"]["id"] == regular_user["user"].id
    assert data["token"]

    bad_pw = client.post(
        "/api/v1/auth/login",
        json={"email": regular_user["user"].email, "password": "wrongpassword"},
    )
    assert bad_pw.status_code == 401

    unknown = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@kockers.dev", "password": "password123"},
    )
    assert unknown.status_code == 401


def test_me_requires_valid_token(client: TestClient, regular_user: dict):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": "Bearer garbage.jwt.token"}).status_code
        == 401
    )

    ok = client.get("/api/v1/auth/me", headers=regular_user["headers"])
    assert ok.status_code == 200
    assert ok.json()["username"] == regular_user["user"].username


def test_profile_includes_user_stats_ratings_and_favorites(
    client: TestClient,
    regular_user: dict,
    sample_catalog: dict,
):
    sub_id = sample_catalog["subcategory"].id

    # Initially empty stats
    empty_profile = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert empty_profile.status_code == 200
    empty_data = empty_profile.json()
    assert empty_data["user"]["id"] == regular_user["user"].id
    assert empty_data["stats"] == {
        "ratings_count": 0,
        "avg_score_given": 0.0,
        "favorites_count": 0,
        "created_items_count": 0,
        "reviews_written_count": 0,
        "highest_score": None,
        "lowest_score": None,
        "tier_distribution": {
            "diamond": 0,
            "platinum": 0,
            "gold": 0,
            "silver": 0,
            "bronze": 0,
            "dirt": 0,
        },
        "avg_attributes": {
            "idea": 0.0,
            "quality": 0.0,
            "emotion": 0.0,
            "structure": 0.0,
            "meaning": 0.0,
            "re_experience": 0.0,
            "impression": 0.0,
        },
        "top_category": None,
    }
    assert empty_data["ratings"] == []
    assert empty_data["favorites"] == []
    assert empty_data["created_items"] == []

    # Create an item, rate it, and favorite it
    item_resp = client.post(
        "/api/v1/items",
        headers=regular_user["headers"],
        data={
            "title": "Profile Test Film",
            "description": "Sharp neo-noir thriller.",
            "subcategory_id": sub_id,
        },
        files={"photo": ("poster.png", make_image_bytes("PNG"), "image/png")},
    )
    assert item_resp.status_code == 201
    item_id = item_resp.json()["id"]

    rate_resp = client.post(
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
            "description": "Flawless masterpiece.",
        },
    )
    assert rate_resp.status_code == 201

    fav_resp = client.post(
        f"/api/v1/items/{item_id}/favorite", headers=regular_user["headers"]
    )
    assert fav_resp.status_code == 200
    assert fav_resp.json()["is_favorite"] is True

    profile_resp = client.get("/api/v1/auth/profile", headers=regular_user["headers"])
    assert profile_resp.status_code == 200
    profile = profile_resp.json()

    assert profile["user"]["username"] == regular_user["user"].username
    assert profile["user"]["card_theme"] == "diamond"
    assert profile["user"]["bio"] is None
    assert profile["user"]["avatar_url"] is None
    assert profile["stats"]["ratings_count"] == 1
    assert profile["stats"]["avg_score_given"] == 25.0
    assert profile["stats"]["favorites_count"] == 1
    assert profile["stats"]["created_items_count"] == 1
    assert profile["stats"]["reviews_written_count"] == 1
    assert profile["stats"]["highest_score"] == 25.0
    assert profile["stats"]["lowest_score"] == 25.0
    assert profile["stats"]["tier_distribution"]["diamond"] == 1
    assert profile["stats"]["top_category"] == sample_catalog["category"].name
    assert len(profile["ratings"]) == 1
    assert profile["ratings"][0]["result"] == 25.0
    assert profile["ratings"][0]["item"]["id"] == item_id
    assert profile["ratings"][0]["item"]["title"] == "Profile Test Film"
    assert profile["ratings"][0]["item"]["category_id"] == sample_catalog["category"].id
    assert len(profile["favorites"]) == 1
    assert profile["favorites"][0]["id"] == item_id
    assert profile["favorites"][0]["is_favorite"] is True
    assert len(profile["created_items"]) == 1
    assert profile["created_items"][0]["id"] == item_id


def test_refresh_revokes_old_token_and_issues_working_new_token(
    client: TestClient, regular_user: dict
):
    # Refresh must NOT accept Bearer access token without refresh cookie
    assert client.post("/api/v1/auth/refresh", headers=regular_user["headers"]).status_code == 401

    # Login sets HttpOnly refresh cookie (`kockers_refresh_token`)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={
            "email": regular_user["user"].email,
            "password": regular_user["password"],
        },
    )
    assert login_resp.status_code == 200
    old_access_token = login_resp.json()["token"]
    old_refresh_cookie = login_resp.cookies.get("kockers_refresh_token")
    assert old_refresh_cookie
    assert "httponly" in login_resp.headers.get("set-cookie", "").lower()

    # Rotate refresh token using cookie
    refresh_resp = client.post("/api/v1/auth/refresh")
    assert refresh_resp.status_code == 200
    new_access_token = refresh_resp.json()["token"]
    new_refresh_cookie = refresh_resp.cookies.get("kockers_refresh_token")
    assert new_access_token != old_access_token
    assert new_refresh_cookie and new_refresh_cookie != old_refresh_cookie

    # Replaying the old refresh cookie is immediately rejected (revoked)
    client.cookies.clear()
    client.cookies.set("kockers_refresh_token", old_refresh_cookie, path="/api/v1/auth")
    replay_resp = client.post("/api/v1/auth/refresh")
    assert replay_resp.status_code == 401

    # New access token works cleanly
    new_headers = {"Authorization": f"Bearer {new_access_token}"}
    me_resp = client.get("/api/v1/auth/me", headers=new_headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["id"] == regular_user["user"].id


def test_logout_revokes_current_and_prior_tokens_and_allows_immediate_relogin(
    client: TestClient, regular_user: dict
):
    email = regular_user["user"].email
    password = regular_user["password"]

    # Issue two distinct active session tokens
    login_a = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_a.status_code == 200
    token_a = login_a.json()["token"]

    login_b = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_b.status_code == 200
    token_b = login_b.json()["token"]

    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_a}"}).status_code == 200
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_b}"}).status_code == 200

    # Logout using token_b -> must revoke BOTH token_b and earlier token_a (and fixture token)
    logout_resp = client.post(
        "/api/v1/auth/logout", headers={"Authorization": f"Bearer {token_b}"}
    )
    assert logout_resp.status_code == 200
    assert logout_resp.json() == {"success": True}

    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_b}"}).status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token_a}"}).status_code == 401
    assert client.get("/api/v1/auth/me", headers=regular_user["headers"]).status_code == 401

    # Immediate re-login must work cleanly (test repeatedly to catch sub-ms timestamp precision issues)
    for _ in range(5):
        relogin = client.post(
            "/api/v1/auth/login", json={"email": email, "password": password}
        )
        assert relogin.status_code == 200
        fresh_token = relogin.json()["token"]
        me_after = client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {fresh_token}"}
        )
        assert me_after.status_code == 200
        assert me_after.json()["id"] == regular_user["user"].id
        assert (
            client.post(
                "/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {fresh_token}"},
            ).status_code
            == 200
        )
