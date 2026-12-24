"""DB01, DB02, DB05: SQLite constraints, transactions and persistence."""

from __future__ import annotations

import sqlite3
import uuid

import pytest

from app.domain.errors import DatabaseError, DuplicateUsernameError
from app.repositories.sqlite_repository import SQLiteRepository

HASH = "x" * 64


@pytest.fixture
def repo(tmp_path) -> SQLiteRepository:
    r = SQLiteRepository(tmp_path / "repo.db")
    r.initialize()
    return r


def rid() -> str:
    return str(uuid.uuid4())


def test_records_and_lookups(repo):
    user = repo.create_user("alice", "hash")
    assert (user.id, user.username) == (1, "alice") and user.created_at.endswith("Z")
    assert repo.get_user_by_username("alice") == user
    assert repo.get_user_by_username("ALICE") is None
    assert repo.get_user_by_id(99) is None
    session = repo.create_session(user.id, HASH, "2099-01-01T00:00:00Z")
    assert repo.get_session_by_hash(HASH) == session
    assert repo.delete_session(HASH) is True and repo.delete_session(HASH) is False


def test_unique_username(repo):
    repo.create_user("alice", "h")
    with pytest.raises(DuplicateUsernameError):
        repo.create_user("alice", "h")


def test_foreign_keys_enforced(repo):
    with pytest.raises(DatabaseError):
        repo.save_chat(42, "q", "a", rid())
    with pytest.raises(DatabaseError):
        repo.create_session(42, HASH, "2099-01-01T00:00:00Z")


def test_delete_user_with_chats_is_restricted(repo, tmp_path):
    user = repo.create_user("alice", "h")
    repo.save_chat(user.id, "q", "a", rid())
    con = sqlite3.connect(tmp_path / "repo.db")
    con.execute("PRAGMA foreign_keys = ON")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("DELETE FROM users WHERE id = 1")


@pytest.mark.parametrize(
    "sql, params",
    [
        ("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)", ("ab", "h", "2026-01-01T00:00:00Z")),
        ("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)", ("bad-name", "h", "2026-01-01T00:00:00Z")),
        ("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)", ("good", "h", "2026-01-01 00:00:00")),
        ("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)", ("good", None, "2026-01-01T00:00:00Z")),
        ("INSERT INTO chats (user_id, question, answer, created_at, request_id) VALUES (1, ?, 'a', '2026-01-01T00:00:00Z', ?)", (" padded ", rid())),
        ("INSERT INTO chats (user_id, question, answer, created_at, request_id) VALUES (1, ?, 'a', '2026-01-01T00:00:00Z', ?)", ("x" * 2001, rid())),
        ("INSERT INTO chats (user_id, question, answer, created_at, request_id) VALUES (1, 'q', ?, '2026-01-01T00:00:00Z', ?)", ("  ", rid())),
        ("INSERT INTO chats (user_id, question, answer, created_at, request_id) VALUES (1, 'q', 'a', '2026-01-01T00:00:00Z', ?)", ("short",)),
        ("INSERT INTO chats (user_id, question, answer, created_at, request_id) VALUES ('one', 'q', 'a', '2026-01-01T00:00:00Z', ?)", (rid(),)),
    ],
)
def test_check_constraints_enforced_by_database(repo, tmp_path, sql, params):
    repo.create_user("owner", "h")
    con = sqlite3.connect(tmp_path / "repo.db")
    con.execute("PRAGMA foreign_keys = ON")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute(sql, params)


def test_request_id_unique_and_rollback(repo):
    user = repo.create_user("alice", "h")
    r = rid()
    repo.save_chat(user.id, "q1", "a1", r)
    with pytest.raises(DatabaseError):
        repo.save_chat(user.id, "q2", "a2", r)
    assert [c.question for c in repo.get_user_chats(user.id)] == ["q1"]


def test_recent_chats_oldest_first_and_user_filtered(repo):
    a = repo.create_user("alice", "h")
    b = repo.create_user("bobby", "h")
    for i in range(7):
        repo.save_chat(a.id, f"a{i}", "x", rid())
        repo.save_chat(b.id, f"b{i}", "x", rid())
    assert [c.question for c in repo.get_recent_chats(a.id, 5)] == ["a2", "a3", "a4", "a5", "a6"]
    page = repo.get_user_chats(a.id, 3)
    assert [c.question for c in page] == ["a6", "a5", "a4"]
    assert [c.question for c in repo.get_user_chats(a.id, 3, page[-1].id)] == ["a3", "a2", "a1"]


def test_not_found_is_distinct_from_db_error(tmp_path):
    broken = SQLiteRepository(tmp_path)  # a directory, not a database file
    with pytest.raises(DatabaseError):
        broken.get_user_by_id(1)


def test_persistence_across_instances(tmp_path):
    path = tmp_path / "persist.db"
    first = SQLiteRepository(path)
    first.initialize()
    user = first.create_user("alice", "h")
    first.save_chat(user.id, "q", "a", rid())
    second = SQLiteRepository(path)
    second.initialize()
    assert [c.question for c in second.get_user_chats(user.id)] == ["q"]


def test_unknown_schema_version_refused(tmp_path):
    path = tmp_path / "v.db"
    sqlite3.connect(path).execute("PRAGMA user_version = 7")
    with pytest.raises(DatabaseError):
        SQLiteRepository(path).initialize()


def test_unversioned_existing_tables_refused(tmp_path):
    path = tmp_path / "legacy.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE something (id INTEGER)")
    con.commit()
    with pytest.raises(DatabaseError):
        SQLiteRepository(path).initialize()


def test_exactly_three_tables(repo, tmp_path):
    con = sqlite3.connect(tmp_path / "repo.db")
    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    assert tables == {"users", "sessions", "chats"}
