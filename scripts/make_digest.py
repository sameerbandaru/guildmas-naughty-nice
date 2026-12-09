#!/usr/bin/env python3
"""Chain step 3: turn the sweep + (optional) Droid review into a short digest.

Writes reports/digest.md (Slack-ready, < 3000 chars) and prints it.
If SLACK_WEBHOOK_URL is set in the environment, also POSTs it there.
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    data = json.loads((REPORTS / "latest.json").read_text(encoding="utf-8-sig"))
    counts = data["counts"]
    top = data["markers"][:5]
    lines = [
        ":christmas_tree: *Guildmas Naughty-or-Nice sweep*",
        f"Naughty: {counts['markers']} marker(s), {counts['secrets']} possible secret(s), "
        f"{counts['stale_branches']} stale branch(es) | Nice: {counts['nice']} good sign(s)",
    ]
    if top:
        lines.append("*Top of the Naughty list:*")
        lines += [f"- `{m['file']}:{m['line']}` ({m['marker']}) {m['text']}" for m in top]
    else:
        lines.append("Nothing naughty found — the elves approve.")

    review = REPORTS / "droid-review.md"
    if review.exists():
        review_text = review.read_text(encoding="utf-8-sig").strip()  # tolerate a PowerShell BOM
        if review_text:
            lines += ["", "*Droid review:*", review_text[:1200]]

    digest = "\n".join(lines)[:2900]
    (REPORTS / "digest.md").write_text(digest, encoding="utf-8")
    print(digest)

    webhook = os.environ.get("SLACK_WEBHOOK_URL", "").strip()
    if webhook:  # only from a secret/env var, never hardcode this
        body = json.dumps({"text": digest}).encode("utf-8")
        req = urllib.request.Request(webhook, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                print(f"\n[digest] posted to Slack webhook (HTTP {resp.status})", file=sys.stderr)
        except Exception as exc:  # a failed post must not fail the sweep
            print(f"[digest] Slack post failed (non-fatal): {exc}", file=sys.stderr)
    else:
        print("\n[digest] SLACK_WEBHOOK_URL not set — digest saved to reports/digest.md only.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
