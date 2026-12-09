# Guildmas Naughty-or-Nice Sweep

Generated: 2026-12-09 15:30 UTC  |  Trigger: scheduled nightly sweep (see `.github/workflows/guildmas-sweep.yml`)

**Naughty:** 3 marker(s), 0 possible secret(s), 0 stale branch(es)  |  **Nice:** 3 good sign(s)

## Naughty list

### TODO (1)

- `src/greeter.py:11` - return a festive default greeting instead of raising

### FIXME (1)

- `src/wishlist.py:4` - wishes are not de-duplicated before they are wrapped

### HACK (1)

- `src/wishlist.py:10` - sort is case-sensitive, so "apple" lands after "Zebra"

## Nice list

- 1 test file(s) present (test_greeter.py)
- README.md is present and substantive
- This sweep itself is automated (GitHub Actions + Factory prompt in AUTOMATION.md)

## Suggested next elf steps

1. Pick the oldest `FIXME`/`HACK` and open a small PR for it.
2. Delete or revive stale branches so the sleigh route stays clear.
3. Re-run the sweep (`python scripts/scan.py`) to watch items move from Naughty to Nice.

_Branch health: 0 branch(es) active in the last 30 days._
