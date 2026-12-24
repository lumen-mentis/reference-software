"""HIST01–HIST03 (integration)."""

import pytest

from tests.conftest import ask, signup_and_login


@pytest.fixture
def seeded(client_factory):
    a, b = client_factory(), client_factory()
    signup_and_login(a, "alice")
    signup_and_login(b, "bobby")
    for i in range(25):
        assert ask(a, f"a-{i}").status_code == 200
        if i % 5 == 0:
            ask(b, f"b-{i}")
    return a, b


def test_default_page_is_latest_20_of_own_records(seeded):
    a, _ = seeded
    data = a.get("/api/me/chats").json()["data"]
    assert len(data["items"]) == 20
    ids = [i["chat_id"] for i in data["items"]]
    assert ids == sorted(ids, reverse=True)
    assert all(i["question"].startswith("a-") for i in data["items"])
    assert data["items"][0]["question"] == "a-24"
    assert data["next_cursor"] == ids[-1]
    assert set(data["items"][0]) == {"chat_id", "question", "answer", "created_at"}


def test_cursor_walk_has_no_duplicates_and_ends_with_null(seeded):
    a, _ = seeded
    seen, cursor, pages = [], None, 0
    while True:
        url = "/api/me/chats?limit=7" + (f"&before_id={cursor}" if cursor else "")
        data = a.get(url).json()["data"]
        seen += [i["chat_id"] for i in data["items"]]
        pages += 1
        cursor = data["next_cursor"]
        if cursor is None:
            break
    assert pages == 4 and len(seen) == len(set(seen)) == 25


@pytest.mark.parametrize("limit, count", [(1, 1), (100, 25), (25, 25)])
def test_limit_bounds(seeded, limit, count):
    a, _ = seeded
    data = a.get(f"/api/me/chats?limit={limit}").json()["data"]
    assert len(data["items"]) == count
    assert (data["next_cursor"] is None) == (count == 25)


def test_before_id_returns_older_only(seeded):
    a, _ = seeded
    first = a.get("/api/me/chats?limit=3").json()["data"]
    older = a.get(f"/api/me/chats?limit=3&before_id={first['next_cursor']}").json()["data"]
    assert all(i["chat_id"] < first["next_cursor"] for i in older["items"])


def test_empty_history(client):
    signup_and_login(client, "newbie")
    r = client.get("/api/me/chats")
    assert r.json() == {"success": True, "data": {"items": [], "next_cursor": None}, "error": None}


def test_other_users_records_never_returned(seeded):
    _, b = seeded
    data = b.get("/api/me/chats?limit=100").json()["data"]
    assert len(data["items"]) == 5 and all(i["question"].startswith("b-") for i in data["items"])
    # before_id pointing at another user's id range leaks nothing either
    data = b.get("/api/me/chats?before_id=999999").json()["data"]
    assert all(i["question"].startswith("b-") for i in data["items"])


@pytest.mark.parametrize(
    "query",
    ["limit=0", "limit=101", "limit=-1", "limit=abc", "limit=1.5", "limit=", "before_id=0", "before_id=-3",
     "before_id=x", "before_id=1.0", "foo=1", "limit=5&limit=6", "limit=5%0A", "before_id=3%0A", "limit=%205"],
)
def test_invalid_query_is_422(client, query):
    signup_and_login(client, "hong")
    r = client.get(f"/api/me/chats?{query}")
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"
