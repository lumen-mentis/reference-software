"""PF01 / PF02: generic static profile loading and rejection rules."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from chatbot_core import ProfileError, load_profile
from tests.conftest import BACKEND_CONFIG

VALID_YAML = """version: "3"
name: Sample Service
description: Synthetic profile for tests
prompts:
  system: system-prompt.md
roles: []
context:
  default_window: 5
"""


def write_profile(root: Path, pid: str = "sample", yaml_text: str = VALID_YAML,
                  files: dict[str, bytes | str] | None = None) -> Path:
    d = root / pid
    d.mkdir(parents=True)
    (d / "profile.yaml").write_text(yaml_text, encoding="utf-8")
    for name, content in (files if files is not None else {"system-prompt.md": "Be helpful."}).items():
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(d / name, mode) as fh:
            fh.write(content)
    return d


def test_general_profile_from_backend_config_is_valid():
    policy = load_profile(BACKEND_CONFIG / "profiles", "general", ["general"])
    assert policy.profile_id == "general"
    assert policy.roles == ()
    assert policy.default_window == 5
    assert policy.system_prompt.strip()
    assert set(policy.public().to_dict()) == {"profile_id", "version", "name", "description", "roles"}


def test_valid_synthetic_profile_loads(tmp_path):
    write_profile(tmp_path)
    policy = load_profile(tmp_path, "sample", ["sample"])
    assert (policy.version, policy.name) == ("3", "Sample Service")


def test_roles_require_matching_prompts(tmp_path):
    yaml_text = VALID_YAML.replace("roles: []", "roles: [alpha, beta]").replace(
        "  system: system-prompt.md", "  system: system-prompt.md\n  alpha: a.md\n  beta: b.md"
    )
    write_profile(tmp_path, yaml_text=yaml_text, files={"system-prompt.md": "S", "a.md": "A", "b.md": "B"})
    policy = load_profile(tmp_path, "sample", ["sample"])
    assert policy.roles == ("alpha", "beta")
    assert policy.system_instruction() == "S\n\nA\n\nB"


@pytest.mark.parametrize(
    "profile_id, allowed",
    [("sample", ["other"]), ("../sample", ["../sample"]), ("Sample", ["Sample"]), ("", [""]), ("sample/x", ["sample/x"])],
)
def test_rejects_unapproved_or_invalid_ids(tmp_path, profile_id, allowed):
    write_profile(tmp_path)
    with pytest.raises(ProfileError):
        load_profile(tmp_path, profile_id, allowed)


def test_rejects_missing_directory(tmp_path):
    with pytest.raises(ProfileError):
        load_profile(tmp_path, "sample", ["sample"])


@pytest.mark.parametrize(
    "mutate",
    [
        lambda y: y.replace('version: "3"\n', ""),                       # missing field
        lambda y: y + "extra: 1\n",                                      # unknown field
        lambda y: y + "name: Duplicate\n",                               # duplicate key
        lambda y: y.replace('version: "3"', "version: 3"),               # wrong type
        lambda y: y.replace("default_window: 5", "default_window: true"),
        lambda y: y.replace("default_window: 5", "default_window: -1"),
        lambda y: y.replace("context:\n  default_window: 5", "context:\n  default_window: 5\n  other: 1"),
        lambda y: y.replace("name: Sample Service", "name: <script>x</script>"),
        lambda y: y.replace("name: Sample Service", "name: ''"),
        lambda y: y.replace("roles: []", "roles: [alpha]"),               # role without prompt
        lambda y: y.replace("roles: []", "roles: [alpha, alpha]"),
        lambda y: y.replace("roles: []", "roles: [system]"),
        lambda y: y.replace("system: system-prompt.md", "system: ../outside.md"),
        lambda y: y.replace("system: system-prompt.md", "system: /etc/passwd"),
        lambda y: y.replace("system: system-prompt.md", "system: missing.md"),
        lambda y: y.replace("system: system-prompt.md", "system: profile.yaml"),
        lambda y: "key: !!python/object/apply:os.system ['true']\n",     # unsafe tag
        lambda y: "[unclosed",                                           # bad YAML
        lambda y: "- a list\n",
    ],
)
def test_rejects_invalid_profile_yaml(tmp_path, mutate):
    write_profile(tmp_path, yaml_text=mutate(VALID_YAML))
    (tmp_path.parent / "outside.md").write_text("outside", encoding="utf-8")
    with pytest.raises(ProfileError):
        load_profile(tmp_path, "sample", ["sample"])


@pytest.mark.parametrize(
    "content",
    [
        "",
        "   \n\t",
        b"\xff\xfe\x00bad",
        "x" * (64 * 1024 + 1),
        "token sk-ant-api03-SYNTHETICTESTVALUE",
        "-----BEGIN RSA PRIVATE KEY-----",
    ],
)
def test_rejects_invalid_prompt_files(tmp_path, content):
    write_profile(tmp_path, files={"system-prompt.md": content})
    with pytest.raises(ProfileError):
        load_profile(tmp_path, "sample", ["sample"])


def test_rejects_symlinked_prompt(tmp_path):
    outside = tmp_path / "secret.md"
    outside.write_text("outside content", encoding="utf-8")
    d = write_profile(tmp_path / "root", files={})
    os.symlink(outside, d / "system-prompt.md")
    with pytest.raises(ProfileError):
        load_profile(tmp_path / "root", "sample", ["sample"])


def test_rejects_symlinked_profile_directory(tmp_path):
    real = write_profile(tmp_path / "elsewhere")
    (tmp_path / "root").mkdir()
    os.symlink(real, tmp_path / "root" / "sample")
    with pytest.raises(ProfileError):
        load_profile(tmp_path / "root", "sample", ["sample"])


def test_secret_in_profile_yaml_is_rejected(tmp_path):
    write_profile(tmp_path, yaml_text=VALID_YAML.replace("Synthetic profile for tests", "AKIAABCDEFGHIJKLMNOP"))
    with pytest.raises(ProfileError):
        load_profile(tmp_path, "sample", ["sample"])
