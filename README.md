# Guildmas Naughty-or-Nice Sweep

A Factory Automation with a festive job and a useful one: every night it scans this
repo for forgotten `TODO`/`FIXME`/`HACK` markers, possible hardcoded secrets, and
stale branches, then publishes a Naughty-or-Nice list. The best-behaved code lands on
the Nice list; the rest gets a short, concrete "top 3 fixes" list.

## The chain

```text
Scheduled (nightly 18:00 UTC)
  └─> 1. sweep          scripts/scan.py  -> reports/latest.{md,json}
        └─> 2. droid-review   droid exec -f prompts/droid-review.md (read-only)
              └─> 3. digest   scripts/make_digest.py -> reports/digest.md
                                posts to Slack only if SLACK_WEBHOOK_URL is set,
                                and comments on the PR on pull_request events
```

Triggers wired up in `.github/workflows/guildmas-sweep.yml`: **schedule** (nightly),
**manual** (`workflow_dispatch`, with an optional run note), **push to main**, and
**pull_request**. In the Factory App the same chain is two automations — a scheduled
sweep and a GitHub PR reviewer — with copy-paste prompts in
[`AUTOMATION.md`](AUTOMATION.md).

The TODO/FIXME/HACK markers in `src/` are intentional demo fixtures so the first run
has real findings to report. The deterministic scanner (`scripts/scan.py`, stdlib
only) always produces a useful report; the Droid step polishes it and is skipped
cleanly — not failed — when no `FACTORY_API_KEY` secret is set. Droid runs read-only
(no `--auto`): the sweep reports, it does not rewrite your code.

## Run it once (proof it works)

```powershell
# Windows
.\scripts\run-guildmas.ps1

# macOS / Linux / CI
bash scripts/run-guildmas.sh
```

Or trigger the **Guildmas Naughty-or-Nice Sweep** workflow from the Actions tab
(**Run workflow**). The run's step summary is the festive report, and
`reports/latest.md`, `reports/droid-review.md`, and `reports/digest.md` are uploaded
as artifacts.

## Run it in Factory

Follow [`AUTOMATION.md`](AUTOMATION.md): create the scheduled automation from the
prompt there, click **Run now** once, and screenshot the run for your submission.
Automations created in the Factory App run under your logged-in account, so **no API
key is needed** for this path.

A `FACTORY_API_KEY` is only needed to run `droid exec` from CI. Factory issues those
under **Settings → Agent Profiles → API Keys**, and creating one requires a paid
plan (the **Create Key** button is disabled on free accounts) — do not upgrade just
for this. Without one, the CI `droid-review` job runs in deterministic fallback mode
and still succeeds. If you already have a paid Factory key, add it as a GitHub
Actions secret named `FACTORY_API_KEY`; optionally add `SLACK_WEBHOOK_URL` the same
way so the digest posts to Slack. (The **Settings → Secrets** page is a different
thing: a runtime vault for other tokens inside Factory sessions, not where Factory
issues API keys.)

## Tests

```bash
python -m pytest tests/ -q   # or: python -m unittest discover -s tests
```

## Submission sentence

See [`SUBMISSION.txt`](SUBMISSION.txt) — one sentence, plus a ready-to-post share draft.
