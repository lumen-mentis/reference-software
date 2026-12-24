"""The vendored contract is byte-identical to the manifest (no silent change)."""

import hashlib
import json

from jsonschema import Draft202012Validator

from tests.contract.contract import CONTRACT_DIR, ORIGINAL


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()  # noqa: S324 - git object id


def test_snapshot_matches_source_manifest():
    manifest = json.loads((CONTRACT_DIR / "source-manifest.json").read_text())
    listed = {f["path"]: f["git_blob_sha"] for f in manifest["files"]}
    on_disk = {str(p.relative_to(ORIGINAL)) for p in ORIGINAL.rglob("*") if p.is_file()}
    assert on_disk == set(listed)
    for rel, sha in listed.items():
        assert git_blob_sha((ORIGINAL / rel).read_bytes()) == sha, rel


def test_nineteen_schemas_are_valid_draft_2020_12():
    schemas = list((ORIGINAL / "schemas").rglob("*.schema.json"))
    assert len(schemas) == 19
    for path in schemas:
        Draft202012Validator.check_schema(json.loads(path.read_text()))


def test_seven_operations_in_index():
    index = json.loads((ORIGINAL / "openapi.json").read_text())
    ops = [(m, p) for p, item in index["paths"].items() for m in ("get", "post") if m in json.loads(
        (ORIGINAL / item["$ref"]).read_text())]
    assert len(ops) == 7
    assert index["info"]["version"] == "0.1.1"
