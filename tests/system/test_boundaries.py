"""RP01/RP02 module boundaries, PF05 prompt confidentiality, PF06 profile projection."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

from app.tools.export_public_profile import render
from tests.conftest import BACKEND_CONFIG, ROOT

CORE = ROOT / "core" / "src" / "chatbot_core"
BACKEND = ROOT / "backend" / "app"
FORBIDDEN_CORE_IMPORTS = {"fastapi", "starlette", "sqlite3", "sqlalchemy", "app", "argon2", "uvicorn", "pydantic"}
TOPIC_PATTERN = re.compile(r"codyssey|\bmanager\b|\btutor\b", re.IGNORECASE)


def imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_core_has_no_framework_db_or_backend_dependency():
    for path in CORE.rglob("*.py"):
        bad = imports(path) & FORBIDDEN_CORE_IMPORTS
        assert not bad, f"{path}: {bad}"


def test_generic_code_has_no_topic_specific_logic():
    for base in (CORE, BACKEND):
        for path in base.rglob("*.py"):
            assert not TOPIC_PATTERN.search(path.read_text(encoding="utf-8")), path


def test_backend_does_not_import_frontend_or_ui():
    for path in BACKEND.rglob("*.py"):
        assert not imports(path) & {"frontend", "ui"}, path


def test_public_profile_projection_matches_backend():
    committed = (ROOT / "frontend" / "src" / "generated" / "public-profile.json").read_text(encoding="utf-8")
    assert committed == render(BACKEND_CONFIG, "general")
    assert set(json.loads(committed)) == {"profile_id", "version", "name", "description", "roles"}


def _prompt_fragments() -> list[str]:
    fragments = []
    for prompt in (BACKEND_CONFIG / "profiles").rglob("*.md"):
        for line in prompt.read_text(encoding="utf-8").splitlines():
            if len(line.strip()) > 30:
                fragments.append(line.strip())
    return fragments


def test_prompts_not_present_in_frontend_or_ui_sources_or_builds():
    fragments = _prompt_fragments()
    assert fragments
    for base in (ROOT / "frontend", ROOT / "ui"):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or "node_modules" in path.parts or path.suffix in {".png", ".ico", ".svg", ".woff2"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for fragment in fragments:
                assert fragment not in text, f"prompt text leaked into {path}"
            assert "system-prompt" not in text, path
