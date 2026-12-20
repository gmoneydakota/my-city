# Job 46: brain dream (week of 13 to 20 Dec 2026)

Run date: Sunday 20 Dec 2026 (UTC). Window: jobs that finished 13 to 20 Dec 2026, by `job.json` `finished_at`.

## What the week held
- **Job 41** (scribe, 14 Dec): stub. Its README is a title and a blank line, and PROGRESS.md has every box unchecked. Nothing to learn from it.
- **Job 42** (quant, 14 Dec): reviewed the betting model. Changed nothing in `bets/`. Its two skill lines for
  `betting-model-learning` are in PR #43 (`upgrade/job-42`), not yet on `main`, so I did not add a twin.
- **Jobs 44 and 45** (quant, 14 Dec): both wrote a gated plan for connecting the Trading Floor to real money. Built no order code,
  as CLAUDE.md requires. Both repeated the same method, which was the gap.
- No "Skill learned:" notes were written this week.

## Files written or changed
1. **`brain/skills/plan-a-live-trading-bridge.md` (new)**
   - Method for a live-money trading request in an unattended job: write a plan, build no order code.
   - Steps: check broker facts live and date them, set a paper-first gate in numbers, list the hard limits, keep the approval loop, end with what the owner must supply.
   - `learned_from: 44, 45`; related: `stock-signal-model`, `factor-edge-test`, `verify-a-job-landed`, `escalate-one-hop`.
2. **`brain/skills/brain-dream-review.md` (improved)**
   - `learned_from` now `35, 36, 38, 41, 42`.
   - Added gotchas: a stub is a job that wrote nothing (check PROGRESS.md first); a week can hold a real plan with no code change;
     a web lookup denied in an unattended run must be marked "not confirmed".

## Not confirmed (please read)
- **WebSearch was denied** in this run ("permission not granted"). I could not check the current pattern-day-trader rule or
  Robinhood's current API status. The new skill says to check both live and date them, and states no such facts itself.
  Job 45 also used general knowledge only. Neither is confirmed by this job.
- I did not edit `brain/INDEX.md` or `brain/brain.json`; `scripts/brain.py` regenerates them.
- I did not touch `betting-model-learning.md`: PR #43 is open with its lines.

## Assumptions
- "Finished this week" means `finished_at` between 13 and 20 Dec 2026 UTC. Job 39 (7 Dec) falls outside it.
- Jobs 38 and 41 are both stubs. I did not write their reviews for them (see the stub gotcha).
- A plan-only job counts as a finished job. Its lesson is the gate, not a code change.

## How to use
Nothing to run. Read the two skill files above. To check the links yourself, `Grep` for `related:` in `brain/skills/`
and confirm each slug has a file in `brain/skills/`.

This is an educational write-up, not financial advice.
