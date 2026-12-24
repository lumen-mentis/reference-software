"""Project the approved public fields of the active profile to a static file.

Usage:
  python -m app.tools.export_public_profile --profile general --out frontend/src/generated/public-profile.json
  python -m app.tools.export_public_profile --profile general --check frontend/src/generated/public-profile.json

Only profile_id, version, name, description and roles are written. Prompts and
server configuration never leave the backend.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.bootstrap.composition import load_active_profile
from app.bootstrap.settings import DEFAULT_CONFIG_DIR


def render(config_dir: Path, profile_id: str) -> str:
    policy = load_active_profile(config_dir, profile_id)
    return json.dumps(policy.public().to_dict(), ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--profile", required=True)
    parser.add_argument("--config-dir", type=Path, default=DEFAULT_CONFIG_DIR)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args(argv)
    content = render(args.config_dir, args.profile)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(content, encoding="utf-8")
        return 0
    if not args.check.is_file() or args.check.read_text(encoding="utf-8") != content:
        print("public profile projection does not match the backend profile", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
