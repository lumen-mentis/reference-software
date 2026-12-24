"""Load the vendored original v0.1.1 contract and validate HTTP responses against it."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

CONTRACT_DIR = Path(__file__).resolve().parents[2] / "backend" / "contracts" / "v0.1.1"
ORIGINAL = CONTRACT_DIR / "original"

PATH_ITEMS = {
    ("POST", "/api/auth/register"): "api/auth/register.openapi.json",
    ("POST", "/api/auth/login"): "api/auth/login.openapi.json",
    ("POST", "/api/auth/logout"): "api/auth/logout.openapi.json",
    ("GET", "/api/auth/me"): "api/auth/me.openapi.json",
    ("POST", "/api/chat"): "api/chat/send-question.openapi.json",
    ("GET", "/api/me/chats"): "api/history/list-chats.openapi.json",
    ("GET", "/api/health"): "api/ops/health.openapi.json",
}


@lru_cache
def registry() -> Registry:
    resources = []
    for path in ORIGINAL.rglob("*.json"):
        contents = json.loads(path.read_text(encoding="utf-8"))
        resources.append((path.as_uri(), Resource.from_contents(contents, default_specification=DRAFT202012)))
    return Registry().with_resources(resources)


def path_item(method: str, path: str) -> tuple[Path, dict]:
    file = ORIGINAL / PATH_ITEMS[(method, path)]
    return file, json.loads(file.read_text(encoding="utf-8"))[method.lower()]


def response_validator(method: str, path: str, status: int) -> Draft202012Validator:
    file, operation = path_item(method, path)
    responses = operation["responses"]
    assert str(status) in responses, f"{method} {path} does not declare HTTP {status}"
    schema = dict(responses[str(status)]["content"]["application/json"]["schema"])
    schema["$id"] = file.as_uri()
    return Draft202012Validator(schema, registry=registry())


def schema_validator(relative: str) -> Draft202012Validator:
    file = ORIGINAL / relative
    return Draft202012Validator({"$ref": file.as_uri()}, registry=registry())


def assert_conforms(method: str, path: str, response) -> None:
    validator = response_validator(method, path, response.status_code)
    errors = sorted(validator.iter_errors(response.json()), key=str)
    assert not errors, [e.message for e in errors]
    assert response.headers["content-type"].startswith("application/json")
