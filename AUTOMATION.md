# Run this in Factory (app.factory.ai/automations)

Two chained automations. Setup takes about two minutes.

## Automation 1 — Scheduled nightly sweep (the trigger)

1. Open <https://app.factory.ai/automations> → **New automation** → **Start from scratch** → **Custom scheduled automation** (or **Create with Droid** and paste the prompt below).
2. **Frequency:** `0 18 * * *` (daily 18:00 UTC) — or type `every day at 6pm UTC`.
3. **Where it runs:** your own machine (local) or a Droid Computer. Working directory: this repo.
4. **Instructions** — paste exactly:

```text
Run the Guildmas Naughty-or-Nice sweep in this repository.

1. Run `python scripts/scan.py` to regenerate reports/latest.md and reports/latest.json.
2. Read reports/latest.md. If it is missing or empty, report that plainly instead of inventing findings.
3. Write a short festive summary to reports/droid-review.md: title with today's date, the top 5 Naughty items as path:line with a one-line reason each, the Nice list, and the top 3 smallest fixes to land this week. Never print secret values, only file:line.
4. Run `python scripts/make_digest.py` and include its output verbatim at the end of your reply.
5. Do not open a PR and do not edit source files — this sweep is read-only. The digest step posts to Slack only if SLACK_WEBHOOK_URL is set in the environment.
```

5. Click **Create with session** if offered, answer its questions (repo path), then click **Run now** once. That first run is your proof — screenshot the run / copy its session link for the submission.
6. Leave it **Active**. Nightly runs then happen without you kicking them off.

## Automation 2 — GitHub PR reviewer (the chain handoff)

This is the second link: when the sweep (or anyone) opens a PR, Droid reviews it the same night.

Option A — Factory GitHub automation: **New automation → Custom GitHub automation**, select this repo, trigger **Pull request opened**, instructions:

```text
Review this pull request against the repository guidelines in README.md.
Focus on: correctness, whether new TODO/FIXME/HACK markers were added, and whether tests cover changed behaviour. Post one summary comment: verdict (ship / ship-with-nits / needs-work), the top issues with file:line, and one genuine compliment. Do not push commits.
```

Merge the setup PR Factory opens — that turns the automation on.

Option B — no Factory GitHub setup needed: the GitHub Actions workflow in this repo
already chains `sweep → droid-review → digest` on every push, PR, schedule, and manual
run (see README). Use whichever path your account allows; both run the same prompts
in `prompts/`.

## No API key needed for the Factory App path

Automations created above run under your logged-in Factory account — there is no
`FACTORY_API_KEY` to create or paste. (Factory API keys live under **Settings →
Agent Profiles → API Keys**, but creating one requires a paid plan; the button is
disabled on free accounts. **Settings → Secrets** is a separate runtime vault for
other tokens, not where Factory issues keys.) Only add a GitHub Actions secret
named `FACTORY_API_KEY` if you already have a paid Factory key and want the CI
`droid-review` job to call `droid exec` instead of using its deterministic fallback.

## Optional — Slack showcase

Set a Slack incoming-webhook URL as `SLACK_WEBHOOK_URL` (Factory automation env, or a
GitHub Actions secret with the same name). `scripts/make_digest.py` posts the digest
only when it is set, and never fails the run if the post fails.
