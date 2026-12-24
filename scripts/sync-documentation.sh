#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
lock="$root/documentation.lock"
url="$(sed -n 's/^repository=//p' "$lock")"
sha="$(sed -n 's/^commit=//p' "$lock")"
[[ "$url" == "https://github.com/lumen-mentis/documentation.git" ]] || { echo "Unexpected design source" >&2; exit 1; }
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid commit pin" >&2; exit 1; }
dest="$root/.reference/documentation"
mkdir -p "$root/.reference"
if [[ ! -e "$dest" ]]; then
  git clone -- "$url" "$dest"
fi
[[ ! -L "$dest" && -d "$dest/.git" ]] || { echo "Expected independent reference clone" >&2; exit 1; }
[[ "$(git -C "$dest" remote get-url origin)" == "$url" ]] || { echo "Reference remote mismatch" >&2; exit 1; }
[[ -z "$(git -C "$dest" status --porcelain)" ]] || {
  echo "Reference worktree is dirty; preserve changes and use a fresh clone." >&2; exit 1;
}
if ! git -C "$dest" cat-file -e "$sha^{commit}" 2>/dev/null; then
  git -C "$dest" fetch --no-tags origin "$sha"
fi
git -C "$dest" switch --detach "$sha"
[[ "$(git -C "$dest" rev-parse HEAD)" == "$sha" ]] || exit 1
[[ -f "$dest/docs/03-system-design.md" && -f "$dest/docs/api-contracts/original/README.md" ]] || { echo "Missing required design files" >&2; exit 1; }
printf 'Verified read-only reference: %s (%s)\n' "$dest" "$sha"
