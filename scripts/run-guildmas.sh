#!/usr/bin/env bash
# Guildmas sweep — bash/CI runner (mirrors the GitHub Actions chain locally).
# Chain: scan -> optional `droid exec` review -> digest.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 scripts/scan.py

if [ -n "${FACTORY_API_KEY:-}" ] && command -v droid >/dev/null 2>&1; then
  # Read-only by design: no --auto flag, Droid only writes its review text to stdout.
  droid exec -f prompts/droid-review.md > reports/droid-review.md
else
  echo "No FACTORY_API_KEY / droid CLI locally — deterministic sweep only (expected until you add a key)." > reports/droid-review.md
fi

python3 scripts/make_digest.py
echo
echo "Done. Reports are in reports/ (latest.md, droid-review.md, digest.md)."
