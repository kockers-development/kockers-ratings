from io import BytesIO
import json
from pathlib import Path

from fastapi import Request
from PIL import Image
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

import app.main as main_module
from app.config import settings
from app.database import normalize_database_url
from app.models.catalog import Category, Item
from app.models.user import User
from app.services.media import resolve_media_url
from app.services.og_card import render_rating_og, render_user_og, strip_markdown
from app.services.rate_limit import get_client_ip
from app.services.seeder import seed_database
from tests.conftest import make_image_bytes


def _create_item(client, headers, subcat_id: str, title: str, desc: str = "Great movie description") -> dict:
    resp = client.post(
        "/api/v1/items",
        headers=headers,
        data={"title": title, "description": desc, "subcategory_id": subcat_id},
        files={"photo": ("cover.png", make_image_bytes(), "image/png")},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _rate_item(
    client,
    headers,
    item_id: str,
    scores=(5, 5, 5, 5, 5, 5, 10),
    description: str | None = "Awesome review",
) -> dict:
    idea, quality, emotion, structure, meaning, re_exp, impression = scores
    resp = client.post(
        f"/api/v1/items/{item_id}/ratings",
        headers=headers,
        json={
            "idea": idea,
            "quality": quality,
            "emotion": emotion,
            "structure": structure,
            "meaning": meaning,
            "re_experience": re_exp,
            "impression": impression,
            "description": description,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_production_seeder_has_no_demo_users_or_items(db: Session, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "SEED_CATALOG_ON_START", True)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", None)
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", None)

    seed_database(db)

    assert len(db.scalars(select(Category)).all()) == 4
    assert len(db.scalars(select(User)).all()) == 0
    assert len(db.scalars(select(Item)).all()) == 0

    # Optional env-based admin creation
    monkeypatch.setattr(settings, "ADMIN_EMAIL", "owner@prod.example")
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "SuperSecret123!")
    monkeypatch.setattr(settings, "ADMIN_USERNAME", "prod_owner")
    seed_database(db)

    users = db.scalars(select(User)).all()
    assert len(users) == 1
    assert users[0].role == "admin"
    assert users[0].email == "owner@prod.example"


def test_social_profiles_follow_feed_compatibility_reactions_comments_notifications(
    client, regular_user, second_user, sample_catalog
):
    sub_id = sample_catalog["subcategory"].id
    item = _create_item(client, regular_user["headers"], sub_id, "Blade Runner 2049")

    r1 = _rate_item(client, regular_user["headers"], item["id"], (5, 5, 5, 5, 5, 5, 10), "Masterpiece visuals")
    _rate_item(client, second_user["headers"], item["id"], (4, 5, 4, 4, 4, 4, 8), "Very solid sci-fi")

    # Follow + feed
    f_resp = client.post(
        f"/api/v1/users/{regular_user['user'].username}/follow",
        headers=second_user["headers"],
    )
    assert f_resp.status_code == 200
    assert f_resp.json()["is_following"] is True

    feed_resp = client.get("/api/v1/feed", headers=second_user["headers"])
    assert feed_resp.status_code == 200
    assert len(feed_resp.json()) == 1
    assert feed_resp.json()[0]["id"] == r1["id"]

    # Public profile + taste compatibility
    pub = client.get(
        f"/api/v1/users/{regular_user['user'].username}",
        headers=second_user["headers"],
    )
    assert pub.status_code == 200
    pub_data = pub.json()
    assert pub_data["is_following"] is True
    assert pub_data["compatibility"]["shared_count"] == 1
    assert pub_data["compatibility"]["percentage"] > 50
    assert len(pub_data["achievements"]) >= 8

    # Reactions & Comments
    react = client.post(
        f"/api/v1/ratings/{r1['id']}/react",
        headers=second_user["headers"],
        json={"value": 1},
    )
    assert react.status_code == 200
    assert react.json()["likes_count"] == 1

    comment = client.post(
        f"/api/v1/ratings/{r1['id']}/comments",
        headers=second_user["headers"],
        json={"content": "Полностью согласен с оценкой!"},
    )
    assert comment.status_code == 201
    comment_id = comment.json()["id"]

    comments_list = client.get(f"/api/v1/ratings/{r1['id']}/comments")
    assert comments_list.status_code == 200
    assert len(comments_list.json()) == 1

    # Regular user received notifications for follower, like, and comment
    notifs = client.get("/api/v1/notifications", headers=regular_user["headers"])
    assert notifs.status_code == 200
    assert notifs.json()["unread_count"] >= 3

    assert client.post("/api/v1/notifications/read-all", headers=regular_user["headers"]).status_code == 200
    notifs_after = client.get("/api/v1/notifications", headers=regular_user["headers"])
    assert notifs_after.json()["unread_count"] == 0

    # Delete comment
    assert client.delete(f"/api/v1/comments/{comment_id}", headers=second_user["headers"]).status_code == 200


def test_collections_compare_search_filters_export_recap_and_og(
    client, regular_user, second_user, sample_catalog
):
    sub_id = sample_catalog["subcategory"].id
    it1 = _create_item(client, regular_user["headers"], sub_id, "Alpha Film")
    it2 = _create_item(client, regular_user["headers"], sub_id, "Beta Film")

    r1 = _rate_item(client, regular_user["headers"], it1["id"], (5, 5, 5, 5, 5, 5, 10), "Top tier")
    _rate_item(client, regular_user["headers"], it2["id"], (1, 1, 1, 1, 1, 1, 1), None)

    # Collection + tierlist
    col_resp = client.post(
        "/api/v1/collections",
        headers=regular_user["headers"],
        json={"title": "Топ года", "kind": "tierlist", "is_public": False},
    )
    assert col_resp.status_code == 201
    col_id = col_resp.json()["id"]

    assert client.get(f"/api/v1/collections/{col_id}", headers=second_user["headers"]).status_code == 403
    add_res = client.post(
        f"/api/v1/collections/{col_id}/items",
        headers=regular_user["headers"],
        json={"item_id": it1["id"], "tier_label": "S"},
    )
    assert add_res.status_code == 200
    assert len(add_res.json()["entries"]) == 1

    # VS Compare
    cmp_resp = client.get(f"/api/v1/items/compare?ids={it1['id']},{it2['id']}")
    assert cmp_resp.status_code == 200
    cmp_data = cmp_resp.json()
    assert len(cmp_data["items"]) == 2
    assert len(cmp_data["criteria_comparison"]) == 7
    assert cmp_data["overall_winner_ids"] == [it1["id"]]

    # Extended search filters
    s_resp = client.get("/api/v1/items/search?min_score=20&has_reviews=true&period=week&sort=top_rated")
    assert s_resp.status_code == 200
    assert s_resp.json()["total"] == 1
    assert s_resp.json()["items"][0]["id"] == it1["id"]

    # Edit rating + history
    patch_r = client.patch(
        f"/api/v1/ratings/{r1['id']}",
        headers=regular_user["headers"],
        json={"impression": 8, "description": "Updated review text"},
    )
    assert patch_r.status_code == 200
    hist = client.get(f"/api/v1/ratings/{r1['id']}/history")
    assert hist.status_code == 200
    assert len(hist.json()) == 1
    assert hist.json()[0]["old_result"] == 25.0

    # Recap + JSON/CSV Export + Low-FX profile flag
    recap = client.get("/api/v1/auth/profile/recap?period=year", headers=regular_user["headers"])
    assert recap.status_code == 200
    assert recap.json()["ratings_count"] == 2

    exp_json = client.get("/api/v1/auth/profile/export?format=json", headers=regular_user["headers"])
    assert exp_json.status_code == 200
    assert exp_json.json()["count"] == 2

    exp_csv = client.get("/api/v1/auth/profile/export?format=csv", headers=regular_user["headers"])
    assert exp_csv.status_code == 200
    assert "Alpha Film" in exp_csv.text

    low_fx = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"low_fx_mode": True},
    )
    assert low_fx.status_code == 200
    assert low_fx.json()["low_fx_mode"] is True

    # OG PNG generation (1200x630)
    for url in (
        f"/api/v1/og/rating/{r1['id']}.png",
        f"/api/v1/og/item/{it1['id']}.png",
        f"/api/v1/og/user/{regular_user['user'].username}.png",
    ):
        og_resp = client.get(url)
        assert og_resp.status_code == 200
        with Image.open(BytesIO(og_resp.content)) as img:
            assert img.size == (1200, 630)


def test_moderation_inbox_merge_shadowban_freeze_antispam_and_trust_level(
    client, regular_user, second_user, moderator_user, admin_user, sample_catalog, monkeypatch: pytest.MonkeyPatch
):
    sub_id = sample_catalog["subcategory"].id
    it_main = _create_item(client, regular_user["headers"], sub_id, "Cyberpunk 2077")
    it_dup = _create_item(client, second_user["headers"], sub_id, "Киберпанк 2077")

    r_main = _rate_item(client, regular_user["headers"], it_main["id"], (5, 5, 5, 5, 5, 5, 10), "Check https://spam.example link")
    _rate_item(client, second_user["headers"], it_dup["id"], (3, 3, 3, 3, 3, 3, 6), "Moved on merge")

    # Report duplicate
    rep = client.post(
        "/api/v1/reports",
        headers=regular_user["headers"],
        json={"target_type": "item", "target_id": it_dup["id"], "reason": "duplicate", "details": "Same game"},
    )
    assert rep.status_code == 201
    report_id = rep.json()["id"]

    # Inbox contains report + auto-flag for link
    inbox = client.get("/api/v1/moderation/inbox", headers=moderator_user["headers"])
    assert inbox.status_code == 200
    assert inbox.json()["counts"]["reports"] >= 1
    assert any(f["flag_type"] == "review_link" for f in inbox.json()["auto_flags"])

    # One-click resolve report
    act = client.post(
        f"/api/v1/moderation/reports/{report_id}/action",
        headers=moderator_user["headers"],
        json={"action": "approve", "note": "Verified"},
    )
    assert act.status_code == 200

    # Merge duplicate into main
    merge = client.post(
        "/api/v1/moderation/items/merge",
        headers=moderator_user["headers"],
        json={"source_item_id": it_dup["id"], "target_item_id": it_main["id"], "reason": "Duplicate entry"},
    )
    assert merge.status_code == 200
    assert merge.json()["moved_ratings"] == 1
    assert client.get(f"/api/v1/items/{it_dup['id']}").status_code == 404

    # Shadowban regular_user: they still see own rating, others don't, avg_result excludes it
    sb = client.post(
        f"/api/v1/moderation/users/{regular_user['user'].id}/shadowban",
        headers=moderator_user["headers"],
        json={"enabled": True, "reason": "Spam"},
    )
    assert sb.status_code == 200

    ratings_as_guest = client.get(f"/api/v1/items/{it_main['id']}/ratings").json()
    assert all(r["id"] != r_main["id"] for r in ratings_as_guest)
    ratings_as_self = client.get(f"/api/v1/items/{it_main['id']}/ratings", headers=regular_user["headers"]).json()
    assert any(r["id"] == r_main["id"] for r in ratings_as_self)

    # Freeze second_user -> read-only blocks new collections/comments
    fr = client.post(
        f"/api/v1/moderation/users/{second_user['user'].id}/freeze",
        headers=moderator_user["headers"],
        json={"days": 3, "reason": "Cooldown"},
    )
    assert fr.status_code == 200
    blocked = client.post(
        "/api/v1/collections",
        headers=second_user["headers"],
        json={"title": "Blocked list"},
    )
    assert blocked.status_code == 403

    # Role change: moderator forbidden, admin allowed
    assert (
        client.patch(
            f"/api/v1/moderation/users/{second_user['user'].id}/role",
            headers=moderator_user["headers"],
            json={"role": "moderator"},
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/v1/moderation/users/{second_user['user'].id}/role",
            headers=admin_user["headers"],
            json={"role": "moderator", "reason": "Promoted"},
        ).status_code
        == 200
    )

    # Audit log recorded actions
    logs = client.get("/api/v1/moderation/audit-logs", headers=moderator_user["headers"])
    assert logs.status_code == 200
    assert logs.json()["total"] >= 4

    # Trust Level blocks newcomer from creating categories
    monkeypatch.setattr(settings, "TRUST_NEW_ACCOUNT_HOURS", 24)
    monkeypatch.setattr(settings, "TRUST_MIN_RATINGS", 3)
    tl_resp = client.post(
        "/api/v1/categories",
        headers=regular_user["headers"],
        json={"name": "Newcomer Category"},
    )
    assert tl_resp.status_code == 403


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("****Зайбись****", "Зайбись"),
        ("**bold** текст", "bold текст"),
        ("_italic_ текст", "italic текст"),
        ("Отзыв от @kockers_critic без порчи ника", "Отзыв от @kockers_critic без порчи ника"),
        ("Смотри [текст](https://example.com) тут", "Смотри текст тут"),
        ("# Заголовок\n## Подзаголовок", "Заголовок Подзаголовок"),
        ("> цитата критика\n> вторая строка", "цитата критика вторая строка"),
        ("Inline `код` и ```py\nprint(1)\n```", "Inline код и print(1)"),
        ("Строка 1\r\nСтрока 2\n\nСтрока 3", "Строка 1 Строка 2 Строка 3"),
        (None, ""),
        ("", ""),
    ],
)
def test_strip_markdown_edge_cases(raw: str | None, expected: str):
    assert strip_markdown(raw) == expected


def test_og_cards_render_cyrillic_and_markdown_1200x630(
    client, regular_user, sample_catalog
):
    sub_id = sample_catalog["subcategory"].id
    long_title = "Очень длинный кириллический заголовок фильма для проверки переноса строк и рендера обложки"
    md_review = "# Вердикт\n> ****Зайбись****! **Очень** _сильное_ кино от @kockers_critic, [подробнее](https://example.com) `10/10`"

    item = _create_item(client, regular_user["headers"], sub_id, long_title, md_review)
    rating = _rate_item(client, regular_user["headers"], item["id"], (5, 5, 5, 5, 5, 5, 10), md_review)

    prof = client.patch(
        "/api/v1/auth/profile",
        headers=regular_user["headers"],
        json={"bio": "**Кинокритик** _ночной смены_ `kockers` [блог](https://example.com)"},
    )
    assert prof.status_code == 200

    for png_bytes in (
        render_rating_og(long_title, 25.0, "diamond", "kockers_critic", excerpt=md_review, cover_rel_path=None),
        render_user_og("kockers_critic", "diamond", 42, 21.5, bio=md_review, avatar_url=None),
    ):
        with Image.open(BytesIO(png_bytes)) as img:
            assert img.format == "PNG"
            assert img.size == (1200, 630)

    for url in (
        f"/api/v1/og/rating/{rating['id']}.png",
        f"/api/v1/og/item/{item['id']}.png",
        f"/api/v1/og/user/{regular_user['user'].username}.png",
    ):
        resp = client.get(url)
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "image/png"
        with Image.open(BytesIO(resp.content)) as img:
            assert img.size == (1200, 630)


def test_inject_og_tags_and_share_rating_ssr_strip_markdown(
    client, regular_user, sample_catalog, db_session_factory, monkeypatch: pytest.MonkeyPatch
):
    raw_html = "<!doctype html><html><head><title>Kockers</title></head><body></body></html>"
    injected = main_module._inject_og_tags(
        raw_html,
        title="Тест — 25.00/25 (DIAMOND)",
        description="****Зайбись**** **жирный** _курсив_ [ссылка](https://example.com) от @kockers_critic",
        image_url="https://kockers.dev/api/v1/og/rating/1.png",
    )
    assert 'property="og:description" content="Зайбись жирный курсив ссылка от @kockers_critic"' in injected
    assert "****" not in injected
    assert "**" not in injected

    sub_id = sample_catalog["subcategory"].id
    item = _create_item(client, regular_user["headers"], sub_id, "Кириллический шедевр")
    rating = _rate_item(
        client,
        regular_user["headers"],
        item["id"],
        (5, 5, 5, 5, 5, 5, 10),
        "****Зайбись**** и **топ** от @kockers_critic",
    )

    if (main_module.FRONTEND_DIST_DIR / "index.html").is_file():
        monkeypatch.setattr(main_module, "SessionLocal", db_session_factory)
        ssr = client.get(f"/share/rating/{rating['id']}")
        assert ssr.status_code == 200
        assert 'property="og:description"' in ssr.text
        assert "Зайбись и топ от @kockers_critic" in ssr.text
        assert "****" not in ssr.text
        assert "**" not in ssr.text


@pytest.mark.parametrize(
    ("raw_url", "expected"),
    [
        (
            "postgres://user:pass@db.example.com:5432/kockers?sslmode=require",
            "postgresql+psycopg://user:pass@db.example.com:5432/kockers?sslmode=require",
        ),
        (
            "postgresql://user:pass@db.example.com:5432/kockers",
            "postgresql+psycopg://user:pass@db.example.com:5432/kockers",
        ),
        (
            "postgresql+psycopg://user:pass@db.example.com:5432/kockers",
            "postgresql+psycopg://user:pass@db.example.com:5432/kockers",
        ),
        (
            "  postgres://user:pass@localhost/kockers  ",
            "postgresql+psycopg://user:pass@localhost/kockers",
        ),
        (
            "sqlite:///./kockers.db",
            "sqlite:///./kockers.db",
        ),
    ],
)
def test_normalize_database_url(raw_url: str, expected: str):
    assert normalize_database_url(raw_url) == expected


@pytest.mark.parametrize(
    ("path_or_url", "expected"),
    [
        (None, None),
        ("", None),
        ("   ", None),
        ("/", None),
        (
            "https://abc123.public.blob.vercel-storage.com/items/poster.jpg",
            "https://abc123.public.blob.vercel-storage.com/items/poster.jpg",
        ),
        (
            "http://cdn.example.com/items/poster.jpg",
            "http://cdn.example.com/items/poster.jpg",
        ),
        ("/storage/items/a.jpg", "/storage/items/a.jpg"),
        ("items/a.jpg", "/storage/items/a.jpg"),
        ("/items/a.jpg", "/storage/items/a.jpg"),
    ],
)
def test_resolve_media_url(path_or_url: str | None, expected: str | None):
    assert resolve_media_url(path_or_url) == expected


def _make_request(
    client_host: str = "198.51.100.10",
    headers: dict[str, str] | None = None,
) -> Request:
    raw_headers = [
        (k.lower().encode("latin-1"), v.encode("latin-1"))
        for k, v in (headers or {}).items()
    ]
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/api/v1/health",
        "headers": raw_headers,
        "client": (client_host, 12345),
    }
    return Request(scope)


def test_get_client_ip_proxy_headers_and_vercel(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", False)

    # Untrusted non-localhost host ignores forwarded headers
    untrusted_req = _make_request(
        client_host="198.51.100.10",
        headers={
            "x-real-ip": "203.0.113.5",
            "x-forwarded-for": "203.0.113.1, 203.0.113.2",
        },
    )
    assert get_client_ip(untrusted_req) == "198.51.100.10"

    # TRUST_PROXY_HEADERS=True honors x-real-ip, then last hop of x-forwarded-for
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    assert get_client_ip(untrusted_req) == "203.0.113.5"

    xff_only_req = _make_request(
        client_host="198.51.100.10",
        headers={"x-forwarded-for": "203.0.113.1, 203.0.113.2"},
    )
    assert get_client_ip(xff_only_req) == "203.0.113.2"

    # VERCEL=1 honors proxy headers even when TRUST_PROXY_HEADERS=False
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", False)
    monkeypatch.setenv("VERCEL", "1")
    assert get_client_ip(untrusted_req) == "203.0.113.5"
    assert get_client_ip(xff_only_req) == "203.0.113.2"


def test_vercel_json_defines_frontend_and_backend_services():
    repo_root = Path(__file__).resolve().parents[2]
    vercel_path = repo_root / "vercel.json"
    assert vercel_path.is_file(), f"Missing {vercel_path}"

    data = json.loads(vercel_path.read_text(encoding="utf-8"))
    services = data.get("services")
    assert isinstance(services, dict)
    assert "frontend" in services
    assert "backend" in services
    assert services["frontend"].get("root") == "frontend"
    assert services["frontend"].get("framework") == "vite"
    assert services["backend"].get("root") == "backend"
    assert services["backend"].get("entrypoint") == "app.main:app"


