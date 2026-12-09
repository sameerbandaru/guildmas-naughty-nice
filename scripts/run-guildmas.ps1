# Guildmas sweep — Windows runner (mirrors the GitHub Actions chain locally).
# Chain: scan -> optional `droid exec` review -> digest.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

python scripts/scan.py

if ($env:FACTORY_API_KEY -and (Get-Command droid -ErrorAction SilentlyContinue)) {
    # Read-only by design: no --auto flag, Droid only writes its review text to stdout.
    droid exec -f prompts/droid-review.md | Out-File -Encoding utf8 reports/droid-review.md
} else {
    "No FACTORY_API_KEY / droid CLI locally - deterministic sweep only (expected until you add a key)." |
        Out-File -Encoding utf8 reports/droid-review.md
}

python scripts/make_digest.py
Write-Host "`nDone. Reports are in reports/ (latest.md, droid-review.md, digest.md)."
