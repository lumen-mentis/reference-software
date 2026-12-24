"""Startup configuration from environment variables (docs/03 §5.3).

Every problem is collected and reported by variable name only (never by value)
and aborts startup. There is no silent default for the profile or origin.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"
APP_ENVS = ("local", "test", "production")
AI_PROVIDERS = ("anthropic", "fake")
AI_EFFORTS = ("low", "medium", "high", "xhigh", "max")
_BOOL_TRUE = {"1", "true", "yes", "on"}
_BOOL_FALSE = {"0", "false", "no", "off"}
_MODEL_PATTERN = re.compile(r"^[a-z0-9][a-z0-9.\-]{1,99}$")


class ConfigurationError(Exception):
    """Invalid or missing startup configuration."""


@dataclass(frozen=True)
class Settings:
    app_env: str
    allowed_origins: tuple[str, ...]
    database_path: Path
    profile_id: str
    config_dir: Path
    ai_provider: str
    ai_api_key: str
    ai_model: str
    ai_timeout_seconds: float
    ai_max_output_tokens: int
    ai_effort: str | None
    ai_refusal_fallback: bool
    cookie_secure: bool
    log_level: str

    def __repr__(self) -> str:  # never include the API key
        return (
            f"Settings(app_env={self.app_env!r}, profile_id={self.profile_id!r}, "
            f"ai_provider={self.ai_provider!r}, ai_model={self.ai_model!r})"
        )

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Settings:
        problems: list[str] = []

        def get(name: str, default: str | None = None) -> str | None:
            value = env.get(name)
            if value is None or value.strip() == "":
                return default
            return value.strip()

        def require(name: str) -> str:
            value = get(name)
            if value is None:
                problems.append(f"{name} is required")
                return ""
            return value

        def parse_bool(name: str, default: bool) -> bool:
            raw = get(name)
            if raw is None:
                return default
            if raw.lower() in _BOOL_TRUE:
                return True
            if raw.lower() in _BOOL_FALSE:
                return False
            problems.append(f"{name} must be a boolean")
            return default

        app_env = get("APP_ENV", "local") or "local"
        if app_env not in APP_ENVS:
            problems.append(f"APP_ENV must be one of {', '.join(APP_ENVS)}")

        origins: list[str] = []
        for raw in require("APP_ORIGIN").split(","):
            origin = raw.strip()
            if not origin:
                continue
            parts = urlsplit(origin)
            if (
                parts.scheme not in ("http", "https")
                or not parts.hostname
                or parts.path not in ("", "/")
                or parts.query
                or parts.fragment
                or parts.username
            ):
                problems.append("APP_ORIGIN entries must be scheme://host[:port]")
                continue
            try:
                port = parts.port
            except ValueError:
                problems.append("APP_ORIGIN entries must have a valid port")
                continue
            host = parts.hostname.lower()
            if ":" in host:  # IPv6 literal
                host = f"[{host}]"
            default_port = {"http": 80, "https": 443}[parts.scheme]
            suffix = "" if port in (None, default_port) else f":{port}"
            origins.append(f"{parts.scheme}://{host}{suffix}")
        if not origins and "APP_ORIGIN is required" not in problems:
            problems.append("APP_ORIGIN must list at least one origin")

        database_url = require("DATABASE_URL")
        database_path = Path()
        if database_url:
            if not database_url.startswith("sqlite:///") or database_url.endswith(":memory:"):
                problems.append("DATABASE_URL must be sqlite:///<file path>")
            else:
                database_path = Path(database_url.removeprefix("sqlite:///"))

        profile_id = require("CHATBOT_PROFILE")
        config_dir = Path(get("CHATBOT_CONFIG_DIR", str(DEFAULT_CONFIG_DIR)) or DEFAULT_CONFIG_DIR)

        ai_provider = require("AI_PROVIDER")
        if ai_provider and ai_provider not in AI_PROVIDERS:
            problems.append(f"AI_PROVIDER must be one of {', '.join(AI_PROVIDERS)}")
        ai_api_key = get("AI_API_KEY", "") or ""
        ai_model = get("AI_MODEL", "") or ""
        if ai_provider == "anthropic":
            if not ai_api_key:
                problems.append("AI_API_KEY is required when AI_PROVIDER=anthropic")
            if not _MODEL_PATTERN.match(ai_model):
                problems.append("AI_MODEL is required and must be a model identifier")

        ai_timeout = 60.0
        raw_timeout = get("AI_TIMEOUT_SECONDS")
        if raw_timeout is not None:
            try:
                ai_timeout = float(raw_timeout)
                if not 1 <= ai_timeout <= 80:
                    raise ValueError
            except ValueError:
                problems.append("AI_TIMEOUT_SECONDS must be a number between 1 and 80")

        ai_max_tokens = 16000
        raw_tokens = get("AI_MAX_OUTPUT_TOKENS")
        if raw_tokens is not None:
            try:
                ai_max_tokens = int(raw_tokens)
                if not 1 <= ai_max_tokens <= 128000:
                    raise ValueError
            except ValueError:
                problems.append("AI_MAX_OUTPUT_TOKENS must be an integer between 1 and 128000")

        ai_effort = get("AI_EFFORT")
        if ai_effort is not None and ai_effort not in AI_EFFORTS:
            problems.append(f"AI_EFFORT must be one of {', '.join(AI_EFFORTS)}")

        ai_refusal_fallback = parse_bool("AI_REFUSAL_FALLBACK", True)
        cookie_secure = parse_bool("COOKIE_SECURE", True)
        log_level = (get("LOG_LEVEL", "INFO") or "INFO").upper()
        if log_level not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            problems.append("LOG_LEVEL must be a standard logging level")

        if app_env == "production":
            if ai_provider == "fake":
                problems.append("AI_PROVIDER=fake is not allowed when APP_ENV=production")
            if not cookie_secure:
                problems.append("COOKIE_SECURE must be true when APP_ENV=production")
            if any(not o.startswith("https://") for o in origins):
                problems.append("APP_ORIGIN must use https when APP_ENV=production")

        if problems:
            raise ConfigurationError("; ".join(problems))
        return cls(
            app_env=app_env,
            allowed_origins=tuple(origins),
            database_path=database_path,
            profile_id=profile_id,
            config_dir=config_dir,
            ai_provider=ai_provider,
            ai_api_key=ai_api_key,
            ai_model=ai_model,
            ai_timeout_seconds=ai_timeout,
            ai_max_output_tokens=ai_max_tokens,
            ai_effort=ai_effort,
            ai_refusal_fallback=ai_refusal_fallback,
            cookie_secure=cookie_secure,
            log_level=log_level,
        )
