"""Registration, login, logout and session authentication."""

from __future__ import annotations

import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.domain.clock import add_seconds, format_ts, parse_ts, utc_now
from app.domain.errors import AppError, DatabaseError, DuplicateUsernameError, ErrorCode
from app.domain.records import UserRecord
from app.repositories.sqlite_repository import SQLiteRepository

SESSION_TTL_SECONDS = 86400
MAX_TOKEN_LENGTH = 256


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class AuthService:
    def __init__(self, repository: SQLiteRepository, hasher: PasswordHasher | None = None) -> None:
        self._repo = repository
        self._hasher = hasher or PasswordHasher()  # Argon2id with random salt
        # Verified against when the username does not exist, so the response
        # time does not reveal whether an account exists.
        self._dummy_hash = self._hasher.hash(secrets.token_urlsafe(16))

    def register(self, username: str, password: str) -> UserRecord:
        password_hash = self._hasher.hash(password)
        try:
            return self._repo.create_user(username, password_hash)
        except DuplicateUsernameError:
            raise AppError(ErrorCode.USERNAME_EXISTS) from None
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None

    def login(self, username: str, password: str) -> tuple[UserRecord, str]:
        """Return the user and the raw session token (sent only as a cookie)."""
        try:
            user = self._repo.get_user_by_username(username)
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None
        if user is None:
            self._verify(self._dummy_hash, password)
            raise AppError(ErrorCode.INVALID_CREDENTIALS)
        if not self._verify(user.password_hash, password):
            raise AppError(ErrorCode.INVALID_CREDENTIALS)
        token = secrets.token_urlsafe(32)
        expires_at = format_ts(add_seconds(utc_now(), SESSION_TTL_SECONDS))
        try:
            self._repo.create_session(user.id, hash_token(token), expires_at)
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None
        return user, token

    def _verify(self, password_hash: str, password: str) -> bool:
        try:
            return self._hasher.verify(password_hash, password)
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False

    def authenticate(self, token: str | None) -> UserRecord:
        if not token or len(token) > MAX_TOKEN_LENGTH:
            raise AppError(ErrorCode.UNAUTHORIZED)
        token_hash = hash_token(token)
        try:
            session = self._repo.get_session_by_hash(token_hash)
            if session is None:
                raise AppError(ErrorCode.UNAUTHORIZED)
            if parse_ts(session.expires_at) <= utc_now():
                self._repo.delete_session(token_hash)
                raise AppError(ErrorCode.UNAUTHORIZED)
            user = self._repo.get_user_by_id(session.user_id)
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None
        if user is None:
            raise AppError(ErrorCode.UNAUTHORIZED)
        return user

    def logout(self, token: str) -> None:
        try:
            deleted = self._repo.delete_session(hash_token(token))
        except DatabaseError:
            raise AppError(ErrorCode.DB_ERROR) from None
        if not deleted:
            raise AppError(ErrorCode.UNAUTHORIZED)
