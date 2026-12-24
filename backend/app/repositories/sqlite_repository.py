"""SQLite implementation of the B<->C repository contract (internal/repository.md).

Three tables (users, sessions, chats) with database-enforced constraints.
Each operation opens a short-lived connection with ``PRAGMA foreign_keys=ON``
so no transaction is held while the AI provider is being called. Writes return
only after ``COMMIT`` succeeds. All SQL uses bound parameters.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.domain.clock import format_ts, utc_now
from app.domain.errors import DatabaseError, DuplicateUsernameError
from app.domain.records import ChatRecord, SessionRecord, UserRecord

SCHEMA_VERSION = 1
_TS_GLOB = "'[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9]Z'"
_WS = "' ' || char(9, 10, 11, 12, 13)"

SCHEMA = f"""
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id > 0),
    username      TEXT    NOT NULL UNIQUE COLLATE BINARY
                  CHECK (length(username) BETWEEN 3 AND 30
                         AND username NOT GLOB '*[^A-Za-z0-9_]*'),
    password_hash TEXT    NOT NULL CHECK (length(password_hash) > 0),
    created_at    TEXT    NOT NULL CHECK (created_at GLOB {_TS_GLOB})
) STRICT;

CREATE TABLE sessions (
    token_hash TEXT    NOT NULL PRIMARY KEY CHECK (length(token_hash) = 64),
    user_id    INTEGER NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    created_at TEXT    NOT NULL CHECK (created_at GLOB {_TS_GLOB}),
    expires_at TEXT    NOT NULL CHECK (expires_at GLOB {_TS_GLOB})
) STRICT;

CREATE TABLE chats (
    id         INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id > 0),
    user_id    INTEGER NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    question   TEXT    NOT NULL
               CHECK (length(question) BETWEEN 1 AND 2000
                      AND length(trim(question, {_WS})) = length(question)),
    answer     TEXT    NOT NULL CHECK (length(trim(answer, {_WS})) > 0),
    created_at TEXT    NOT NULL CHECK (created_at GLOB {_TS_GLOB}),
    request_id TEXT    NOT NULL UNIQUE CHECK (length(request_id) = 36)
) STRICT;

CREATE INDEX idx_sessions_user_id ON sessions (user_id);
CREATE INDEX idx_sessions_expires_at ON sessions (expires_at);
CREATE INDEX idx_chats_user_id_id ON chats (user_id, id);

PRAGMA user_version = {SCHEMA_VERSION};
"""

_USER_COLUMNS = "id, username, password_hash, created_at"
_SESSION_COLUMNS = "token_hash, user_id, created_at, expires_at"
_CHAT_COLUMNS = "id, user_id, question, answer, created_at, request_id"


class SQLiteRepository:
    def __init__(self, path: Path) -> None:
        self._path = Path(path)

    @property
    def path(self) -> Path:
        return self._path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        try:
            conn = sqlite3.connect(self._path, timeout=5.0, isolation_level=None)
        except sqlite3.Error as exc:
            raise DatabaseError("database connection failed") from exc
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA busy_timeout = 5000")
            yield conn
        except (sqlite3.Error, UnicodeEncodeError, OverflowError) as exc:
            raise DatabaseError("database operation failed") from exc
        finally:
            conn.close()

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                yield conn
            except BaseException:
                conn.execute("ROLLBACK")
                raise
            conn.execute("COMMIT")

    # -- lifecycle -------------------------------------------------------
    def initialize(self) -> None:
        """Create the schema on an empty database; refuse unknown versions."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                tables = conn.execute(
                    "SELECT count(*) FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
                ).fetchone()[0]
                if tables:
                    raise DatabaseError("database has tables but no schema version")
                conn.executescript(f"BEGIN IMMEDIATE;{SCHEMA}COMMIT;")
            elif version != SCHEMA_VERSION:
                raise DatabaseError("unsupported database schema version")
            if conn.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise DatabaseError("SQLite foreign key enforcement is unavailable")

    # -- users -----------------------------------------------------------
    def create_user(self, username: str, password_hash: str) -> UserRecord:
        created_at = format_ts(utc_now())
        try:
            with self._transaction() as conn:
                row = conn.execute(
                    f"INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?) "
                    f"RETURNING {_USER_COLUMNS}",
                    (username, password_hash, created_at),
                ).fetchall()[0]
        except DatabaseError as exc:
            cause = exc.__cause__
            if isinstance(cause, sqlite3.IntegrityError) and "users.username" in str(cause):
                raise DuplicateUsernameError("username already exists") from cause
            raise
        return UserRecord(*row)

    def get_user_by_username(self, username: str) -> UserRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                f"SELECT {_USER_COLUMNS} FROM users WHERE username = ?", (username,)
            ).fetchone()
        return UserRecord(*row) if row else None

    def get_user_by_id(self, user_id: int) -> UserRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                f"SELECT {_USER_COLUMNS} FROM users WHERE id = ?", (user_id,)
            ).fetchone()
        return UserRecord(*row) if row else None

    # -- sessions --------------------------------------------------------
    def create_session(self, user_id: int, token_hash: str, expires_at: str) -> SessionRecord:
        created_at = format_ts(utc_now())
        with self._transaction() as conn:
            row = conn.execute(
                f"INSERT INTO sessions (token_hash, user_id, created_at, expires_at) "
                f"VALUES (?, ?, ?, ?) RETURNING {_SESSION_COLUMNS}",
                (token_hash, user_id, created_at, expires_at),
            ).fetchall()[0]
        return SessionRecord(*row)

    def get_session_by_hash(self, token_hash: str) -> SessionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                f"SELECT {_SESSION_COLUMNS} FROM sessions WHERE token_hash = ?", (token_hash,)
            ).fetchone()
        return SessionRecord(*row) if row else None

    def delete_session(self, token_hash: str) -> bool:
        with self._transaction() as conn:
            cursor = conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
            deleted = cursor.rowcount > 0
        return deleted

    # -- chats -----------------------------------------------------------
    def get_recent_chats(self, user_id: int, limit: int = 5) -> list[ChatRecord]:
        """Most recent ``limit`` chats of the user, returned oldest first."""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT {_CHAT_COLUMNS} FROM chats WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [ChatRecord(*row) for row in reversed(rows)]

    def get_user_chats(
        self, user_id: int, limit: int = 20, before_id: int | None = None
    ) -> list[ChatRecord]:
        """Chats of the user with id < before_id (if given), newest first."""
        with self._connect() as conn:
            if before_id is None:
                rows = conn.execute(
                    f"SELECT {_CHAT_COLUMNS} FROM chats WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                    (user_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    f"SELECT {_CHAT_COLUMNS} FROM chats WHERE user_id = ? AND id < ? "
                    f"ORDER BY id DESC LIMIT ?",
                    (user_id, before_id, limit),
                ).fetchall()
        return [ChatRecord(*row) for row in rows]

    def save_chat(self, user_id: int, question: str, answer: str, request_id: str) -> ChatRecord:
        created_at = format_ts(utc_now())
        with self._transaction() as conn:
            row = conn.execute(
                f"INSERT INTO chats (user_id, question, answer, created_at, request_id) "
                f"VALUES (?, ?, ?, ?, ?) RETURNING {_CHAT_COLUMNS}",
                (user_id, question, answer, created_at, request_id),
            ).fetchall()[0]
        return ChatRecord(*row)
