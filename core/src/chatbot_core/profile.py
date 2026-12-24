"""Generic static profile loader.

A profile is a directory ``<root>/<profile_id>/`` containing ``profile.yaml``
and the prompt files it references. The loader only performs generic schema
and file-safety validation; the host application decides which root, which
allowlist and which profile ID to use, and applies any contract-specific
constraints (for example the required context window).

Validation rules (docs/03-system-design.md §3.2):
- profile ID must be on the caller's allowlist and a simple identifier;
- YAML is parsed safely and duplicate keys / unknown fields are rejected;
- prompt references are plain file names inside the profile directory,
  regular files (no symlinks), UTF-8, non-empty and size bounded;
- prompt keys must match ``system`` plus each declared role exactly;
- obvious secret material is rejected.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from chatbot_core.errors import ProfileError

PROFILE_FILE = "profile.yaml"
MAX_PROMPT_BYTES = 64 * 1024
MAX_PROFILE_BYTES = 16 * 1024
MAX_NAME_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 500

_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
_FILE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}\.(md|txt)$")
_TOP_LEVEL_KEYS = {"version", "name", "description", "prompts", "roles", "context"}
_CONTEXT_KEYS = {"default_window"}
_UNSAFE_DISPLAY = re.compile(r"[<>\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
# Generic indicators of credentials that must never live in a profile.
_SECRET_PATTERNS = (
    re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
)


@dataclass(frozen=True)
class PublicProfile:
    """Fields that may be projected into public, static web resources."""

    profile_id: str
    version: str
    name: str
    description: str
    roles: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "profile_id": self.profile_id,
            "version": self.version,
            "name": self.name,
            "description": self.description,
            "roles": list(self.roles),
        }


@dataclass(frozen=True)
class ProfilePolicy:
    """Immutable, validated profile snapshot injected into the engine."""

    profile_id: str
    version: str
    name: str
    description: str
    roles: tuple[str, ...]
    system_prompt: str
    role_prompts: tuple[tuple[str, str], ...]
    default_window: int

    def system_instruction(self) -> str:
        """Server-only instruction: system prompt then role prompts in order."""
        parts = [self.system_prompt.strip()]
        parts.extend(text.strip() for _, text in self.role_prompts)
        return "\n\n".join(parts)

    def public(self) -> PublicProfile:
        return PublicProfile(
            self.profile_id, self.version, self.name, self.description, self.roles
        )

    def __repr__(self) -> str:  # never print prompt text
        return (
            f"ProfilePolicy(profile_id={self.profile_id!r}, version={self.version!r}, "
            f"roles={self.roles!r})"
        )


class _StrictLoader(yaml.SafeLoader):
    """Safe loader that rejects duplicate mapping keys."""


def _construct_mapping(loader: _StrictLoader, node: yaml.MappingNode, deep: bool = False):
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise ProfileError("profile keys must be strings")
        if key in mapping:
            raise ProfileError(f"duplicate key in profile: {key}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_StrictLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)


def safe_load_yaml(text: str) -> Any:
    """Parse YAML with the safe loader, rejecting duplicate keys."""
    try:
        return yaml.load(text, Loader=_StrictLoader)  # noqa: S506 - strict SafeLoader subclass
    except ProfileError:
        raise
    except yaml.YAMLError as exc:
        raise ProfileError("profile YAML could not be parsed") from exc


def _contains_secret(text: str) -> bool:
    return any(pattern.search(text) for pattern in _SECRET_PATTERNS)


def _read_regular_file(directory: Path, file_name: str, limit: int) -> str:
    if not isinstance(file_name, str) or not _FILE_PATTERN.match(file_name):
        raise ProfileError("prompt reference must be a plain .md or .txt file name")
    candidate = directory / file_name
    if candidate.is_symlink():
        raise ProfileError("profile files must not be symbolic links")
    try:
        resolved = candidate.resolve(strict=True)
    except (FileNotFoundError, OSError) as exc:
        raise ProfileError(f"profile file is missing: {file_name}") from exc
    if resolved.parent != directory:
        raise ProfileError("profile file escapes the profile directory")
    if not resolved.is_file():
        raise ProfileError(f"profile file is not a regular file: {file_name}")
    if resolved.stat().st_size > limit:
        raise ProfileError(f"profile file is too large: {file_name}")
    try:
        text = resolved.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        raise ProfileError(f"profile file is not readable UTF-8: {file_name}") from exc
    if not text.strip():
        raise ProfileError(f"profile file is empty: {file_name}")
    if _contains_secret(text):
        raise ProfileError(f"profile file contains secret-like material: {file_name}")
    return text


def _display_text(value: Any, field: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ProfileError(f"profile {field} must be a non-empty string")
    if len(value) > limit or _UNSAFE_DISPLAY.search(value):
        raise ProfileError(f"profile {field} has an invalid length or characters")
    return value


def load_profile(root: Path, profile_id: str, allowed: Sequence[str]) -> ProfilePolicy:
    """Load and validate one profile from a trusted root directory."""
    if not isinstance(profile_id, str) or not _ID_PATTERN.match(profile_id):
        raise ProfileError("profile ID is not a valid identifier")
    allowed_ids = list(allowed)
    if any(not isinstance(i, str) or not _ID_PATTERN.match(i) for i in allowed_ids):
        raise ProfileError("profile allowlist contains an invalid identifier")
    if profile_id not in allowed_ids:
        raise ProfileError("profile ID is not on the allowlist")

    try:
        root_dir = Path(root).resolve(strict=True)
    except (FileNotFoundError, OSError) as exc:
        raise ProfileError("profile root does not exist") from exc
    candidate = root_dir / profile_id
    if candidate.is_symlink():
        raise ProfileError("profile directory must not be a symbolic link")
    try:
        directory = candidate.resolve(strict=True)
    except (FileNotFoundError, OSError) as exc:
        raise ProfileError("profile directory does not exist") from exc
    if directory.parent != root_dir or not directory.is_dir():
        raise ProfileError("profile directory escapes the profile root")

    raw_text = _read_regular_file_yaml(directory)
    data = safe_load_yaml(raw_text)
    if not isinstance(data, dict):
        raise ProfileError("profile must be a mapping")
    unknown = set(data) - _TOP_LEVEL_KEYS
    missing = _TOP_LEVEL_KEYS - set(data)
    if unknown:
        raise ProfileError(f"profile has unknown fields: {sorted(unknown)}")
    if missing:
        raise ProfileError(f"profile is missing fields: {sorted(missing)}")

    version = data["version"]
    if not isinstance(version, str) or not version.strip() or len(version) > 64:
        raise ProfileError("profile version must be a non-empty string")
    name = _display_text(data["name"], "name", MAX_NAME_LENGTH)
    description = _display_text(data["description"], "description", MAX_DESCRIPTION_LENGTH)

    roles = data["roles"]
    if not isinstance(roles, list) or any(
        not isinstance(r, str) or not _ID_PATTERN.match(r) for r in roles
    ):
        raise ProfileError("profile roles must be a list of identifiers")
    if len(set(roles)) != len(roles):
        raise ProfileError("profile roles must be unique")
    if "system" in roles:
        raise ProfileError("'system' is reserved and cannot be a role")

    prompts = data["prompts"]
    if not isinstance(prompts, dict):
        raise ProfileError("profile prompts must be a mapping")
    expected_keys = {"system", *roles}
    if set(prompts) != expected_keys:
        raise ProfileError("profile prompts must be exactly 'system' plus each role")
    file_names = list(prompts.values())
    if len(set(file_names)) != len(file_names):
        raise ProfileError("profile prompt files must not be shared")
    system_prompt = _read_regular_file(directory, prompts["system"], MAX_PROMPT_BYTES)
    role_prompts = tuple(
        (role, _read_regular_file(directory, prompts[role], MAX_PROMPT_BYTES))
        for role in roles
    )

    context = data["context"]
    if not isinstance(context, dict) or set(context) != _CONTEXT_KEYS:
        raise ProfileError("profile context must contain exactly default_window")
    window = context["default_window"]
    if isinstance(window, bool) or not isinstance(window, int) or window < 0:
        raise ProfileError("profile context.default_window must be a non-negative integer")

    return ProfilePolicy(
        profile_id=profile_id,
        version=version,
        name=name,
        description=description,
        roles=tuple(roles),
        system_prompt=system_prompt,
        role_prompts=role_prompts,
        default_window=window,
    )


def _read_regular_file_yaml(directory: Path) -> str:
    candidate = directory / PROFILE_FILE
    if candidate.is_symlink():
        raise ProfileError("profile.yaml must not be a symbolic link")
    if not candidate.is_file():
        raise ProfileError("profile.yaml is missing")
    if candidate.stat().st_size > MAX_PROFILE_BYTES:
        raise ProfileError("profile.yaml is too large")
    try:
        text = candidate.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        raise ProfileError("profile.yaml is not readable UTF-8") from exc
    if _contains_secret(text):
        raise ProfileError("profile.yaml contains secret-like material")
    return text
