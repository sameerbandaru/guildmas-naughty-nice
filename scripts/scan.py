#!/usr/bin/env python3
"""Guildmas Naughty-or-Nice sweep.

Deterministic, stdlib-only scanner so the automation produces a useful
report even before Droid polishes it. Finds:
  - TODO / FIXME / HACK / XXX markers (the Naughty list)
  - stale remote branches (no commit in > 30 days)
  - obvious hardcoded-secret shapes (best-effort, no false-value output)
  - tested modules (the Nice list)

Writes reports/latest.md and reports/latest.json.
Exit code is always 0: a sweep with findings is a successful sweep.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
MARKERS = ("TODO", "FIXME", "HACK", "XXX")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}
SKIP_FILES = {Path(__file__).resolve()}
# Markers (TODO/FIXME/...) only count in code, not in prose about markers.
CODE_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".sh", ".ps1", ".rb", ".go", ".java"}
SECRET_RE = re.compile(r"(?i)(api[_-]?key|secret|password)\s*[:=]\s*['\"][^'\"]{12,}['\"]")
MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b[:\s]*(.*)")


def iter_text_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in CODE_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.resolve() in SKIP_FILES or "reports" in path.parts:
            continue
        yield path


def scan_markers():
    findings = []
    for path in iter_text_files():
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            m = MARKER_RE.search(line)
            if m:
                findings.append({
                    "marker": m.group(1),
                    "file": path.relative_to(ROOT).as_posix(),
                    "line": i,
                    "text": m.group(2).strip()[:160] or "(no description)",
                })
    return findings


def scan_secrets():
    hits = []
    for path in iter_text_files():
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            if SECRET_RE.search(line):
                # Never echo the value; file + line is enough to act on.
                hits.append({"file": path.relative_to(ROOT).as_posix(), "line": i})
    return hits


def stale_branches(max_age_days=30):
    try:
        out = subprocess.run(
            ["git", "for-each-ref", "--sort=-committerdate",
             "--format=%(refname:short)|%(committerdate:iso8601)|%(authorname)",
             "refs/heads", "refs/remotes"],
            cwd=ROOT, capture_output=True, text=True, timeout=20, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return [], "git unavailable"
    if out.returncode != 0:
        return [], "not a git checkout (or no branches yet)"
    now = datetime.now(timezone.utc)
    stale, fresh = [], 0
    seen = set()
    for line in out.stdout.splitlines():
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        name, when, author = parts
        short = name.removeprefix("origin/")
        if short in seen or short in {"HEAD", "main", "master"}:
            continue
        seen.add(short)
        try:
            day = datetime.fromisoformat(when.strip()).date()
        except ValueError:
            continue
        age = (now.date() - day).days
        if age > max_age_days:
            stale.append({"branch": name, "last_commit": str(day), "age_days": age, "author": author})
        else:
            fresh += 1
    return stale, f"{fresh} branch(es) active in the last {max_age_days} days"


def nice_list(findings):
    nice = []
    test_files = [p for p in ROOT.rglob("*") if p.is_file() and (
        p.name.startswith("test_") or p.name.endswith("_test.py") or ".test." in p.name)]
    test_files = [p for p in test_files if not any(d in p.parts for d in SKIP_DIRS)]
    if test_files:
        nice.append(f"{len(test_files)} test file(s) present ({', '.join(sorted({p.name for p in test_files})[:3])})")
    readme = ROOT / "README.md"
    if readme.exists() and readme.stat().st_size > 500:
        nice.append("README.md is present and substantive")
    workflow = ROOT / ".github" / "workflows" / "guildmas-sweep.yml"
    if workflow.exists():
        nice.append("This sweep itself is automated (GitHub Actions + Factory prompt in AUTOMATION.md)")
    marked = {f["file"] for f in findings}
    for src in sorted(ROOT.rglob("*.py")):
        if any(d in src.parts for d in SKIP_DIRS) or "scripts" in src.parts:
            continue
        rel = src.relative_to(ROOT).as_posix()
        if rel not in marked and "test" not in src.name:
            nice.append(f"{rel} has no TODO/FIXME/HACK markers")
    return nice


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    REPORTS.mkdir(parents=True, exist_ok=True)
    findings = scan_markers()
    secrets = scan_secrets()
    branches, branch_note = stale_branches()
    nice = nice_list(findings)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    by_marker = {m: [f for f in findings if f["marker"] == m] for m in MARKERS}
    lines = [
        "# Guildmas Naughty-or-Nice Sweep",
        "",
        f"Generated: {generated}  |  Trigger: scheduled nightly sweep (see `.github/workflows/guildmas-sweep.yml`)",
        "",
        f"**Naughty:** {len(findings)} marker(s), {len(secrets)} possible secret(s), {len(branches)} stale branch(es)  |  **Nice:** {len(nice)} good sign(s)",
        "",
        "## Naughty list",
        "",
    ]
    if not findings and not secrets and not branches:
        lines.append("Nothing on the Naughty list. The elves approve.")
    for marker in MARKERS:
        items = by_marker[marker]
        if not items:
            continue
        lines += [f"### {marker} ({len(items)})", ""]
        lines += [f"- `{f['file']}:{f['line']}` - {f['text']}" for f in items]
        lines.append("")
    if secrets:
        lines += ["### Possible hardcoded secrets", ""]
        lines += [f"- `{s['file']}:{s['line']}` - looks like a hardcoded credential (value not shown); move it to an env var / secret store" for s in secrets]
        lines.append("")
    if branches:
        lines += ["### Stale branches (>30 days)", ""]
        lines += [f"- `{b['branch']}` - last commit {b['last_commit']} ({b['age_days']}d ago, {b['author']})" for b in branches]
        lines.append("")
    lines += ["## Nice list", ""]
    lines += [f"- {n}" for n in nice] or ["- (nothing stood out either way)"]
    lines += [
        "",
        "## Suggested next elf steps",
        "",
        "1. Pick the oldest `FIXME`/`HACK` and open a small PR for it.",
        "2. Delete or revive stale branches so the sleigh route stays clear.",
        "3. Re-run the sweep (`python scripts/scan.py`) to watch items move from Naughty to Nice.",
        "",
        f"_Branch health: {branch_note}._",
        "",
    ]
    (REPORTS / "latest.md").write_text("\n".join(lines), encoding="utf-8")
    payload = {
        "generated_utc": generated,
        "markers": findings,
        "possible_secrets": secrets,
        "stale_branches": branches,
        "branch_note": branch_note,
        "nice": nice,
        "counts": {"markers": len(findings), "secrets": len(secrets),
                   "stale_branches": len(branches), "nice": len(nice)},
    }
    (REPORTS / "latest.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
