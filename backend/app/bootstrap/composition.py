"""Composition root: settings -> profile -> provider -> engine -> services.

All validation happens here before the application accepts any request. Any
failure raises and aborts startup; there is no fallback profile or provider.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.bootstrap.settings import ConfigurationError, Settings
from app.domain.errors import DatabaseError
from app.repositories.sqlite_repository import SQLiteRepository
from app.services.ai_gateway import AIGateway
from app.services.auth import AuthService
from app.services.chat import CONTEXT_PAIRS, ChatService
from app.services.history import HistoryService
from chatbot_core import AIProvider, ChatEngine, ProfileError, ProfilePolicy, load_profile
from chatbot_core.profile import safe_load_yaml
from chatbot_core.providers.anthropic_provider import AnthropicProvider, AnthropicSettings
from chatbot_core.providers.fake import FakeProvider

APPLICATION_FILE = "application.yaml"


@dataclass(frozen=True)
class Services:
    auth: AuthService
    chat: ChatService
    history: HistoryService
    repository: SQLiteRepository
    policy: ProfilePolicy
    cookie_secure: bool


@dataclass(frozen=True)
class ApplicationConfig:
    profiles_root: Path
    allowed_profiles: tuple[str, ...]


def load_application_config(config_dir: Path) -> ApplicationConfig:
    path = Path(config_dir) / APPLICATION_FILE
    if path.is_symlink() or not path.is_file():
        raise ConfigurationError("application.yaml is missing")
    try:
        data = safe_load_yaml(path.read_text(encoding="utf-8"))
    except (ProfileError, OSError, UnicodeDecodeError) as exc:
        raise ConfigurationError("application.yaml is invalid") from exc
    if not isinstance(data, dict) or set(data) != {"profiles"}:
        raise ConfigurationError("application.yaml must contain exactly 'profiles'")
    profiles = data["profiles"]
    if not isinstance(profiles, dict) or set(profiles) != {"root", "allowed"}:
        raise ConfigurationError("application.yaml profiles must contain root and allowed")
    root, allowed = profiles["root"], profiles["allowed"]
    if not isinstance(root, str) or not root or Path(root).is_absolute() or ".." in Path(root).parts:
        raise ConfigurationError("profiles.root must be a relative path inside the config directory")
    if not isinstance(allowed, list) or not allowed or any(not isinstance(a, str) for a in allowed):
        raise ConfigurationError("profiles.allowed must be a non-empty list of IDs")
    config_root = Path(config_dir).resolve()
    profiles_root = (config_root / root).resolve()
    if config_root not in profiles_root.parents:
        raise ConfigurationError("profiles.root escapes the config directory")
    return ApplicationConfig(profiles_root, tuple(allowed))


def load_active_profile(config_dir: Path, profile_id: str) -> ProfilePolicy:
    app_config = load_application_config(config_dir)
    try:
        policy = load_profile(app_config.profiles_root, profile_id, app_config.allowed_profiles)
    except ProfileError as exc:
        raise ConfigurationError(f"profile validation failed: {exc}") from exc
    # Contract constraint (v0.1.1): the context window is fixed at five pairs.
    if policy.default_window != CONTEXT_PAIRS:
        raise ConfigurationError("profile context.default_window must be 5 under contract v0.1.1")
    return policy


def build_provider(settings: Settings) -> AIProvider:
    if settings.ai_provider == "fake":
        return FakeProvider()
    if settings.ai_provider == "anthropic":
        return AnthropicProvider(
            AnthropicSettings(
                api_key=settings.ai_api_key,
                model=settings.ai_model,
                timeout_seconds=settings.ai_timeout_seconds,
                max_output_tokens=settings.ai_max_output_tokens,
                effort=settings.ai_effort,
                refusal_fallback=settings.ai_refusal_fallback,
            )
        )
    raise ConfigurationError("unsupported AI provider")


def build_services(settings: Settings, provider: AIProvider | None = None) -> Services:
    policy = load_active_profile(settings.config_dir, settings.profile_id)
    repository = SQLiteRepository(settings.database_path)
    try:
        repository.initialize()
    except DatabaseError as exc:
        raise ConfigurationError(f"database initialization failed: {exc}") from exc
    engine = ChatEngine(policy, provider or build_provider(settings))
    gateway = AIGateway(engine)
    return Services(
        auth=AuthService(repository),
        chat=ChatService(repository, gateway),
        history=HistoryService(repository),
        repository=repository,
        policy=policy,
        cookie_secure=settings.cookie_secure,
    )
