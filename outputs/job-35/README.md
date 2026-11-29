# Job #35 · Brain dream (week of 22 to 29 Nov 2026)

A weekly review of what the city did, and the skills it took from it. Nothing in the city, the bets model or any app
changed. The deliverables are two skill files in `brain/skills/`. Review window: 22 to 29 Nov 2026 (UTC). No prices or
news were used.

## What I reviewed
- `brain/INDEX.md`, the 15 existing files in `brain/skills/` and `brain/skills/learn-a-skill.md` for the format.
- Job folders finished this week: only `outputs/job-33` (a betting-model change, finished 23 Nov). No new "Skill learned:"
  notes were found this week. The `Skill learned:` hits in the older job READMEs (13, 16, 26, 32) are from earlier weeks.
- Checked job 33's claims with `grep` on `bets/`. `OVER_BIAS`, `side_bias_adjust` and `test_over_bias_two_way_only` are
  not in the working tree on `main`. Its `upgrade.json` names branch `upgrade/job-33` and PR #34. That branch is not in
  this checkout, so I could not tell whether the change is waiting on a merge. I did not change `bets/`.
- `bets/betmodel/engine.py` still has `ONE_SIDED_HOLD` (line 163), which is in `betting-model-learning`.
- I did not run `python3 test_betmodel.py`. I only checked the file names. The shell blocked a compound command with an
  approval prompt, so I used `Grep` and `Read`.

## Skill files written or changed

**1. `brain/skills/verify-a-job-landed.md`: improved (learned_from: 32, 33)**
Adds the case where a job's change sits on an unmerged branch or PR, so a grep on `main` finds nothing. It says to
check `upgrade.json` and write "on branch, not on main" or "PR open". It also notes that the `Grep` tool does not need
approval, while a combined Bash command can.

**2. `brain/skills/brain-dream-review.md`: new (learned_from: 35)**
The weekly review method: fix the UTC window, list the jobs by `finished_at`, grep for "Skill learned", verify claims,
check that `related:` slugs are real, then pick 1 or 2 gaps. If nothing is new, change nothing and say so.
Related: `learn-a-skill`, `verify-a-job-landed`, `pause-and-resume`.

## Not changed / for the owner
- Job 33's OVER_BIAS change is not on `main` in this checkout. Check whether PR #34 merged. If it did not, the bets
  board is running without it, and job 33's "21 tests OK" claim is unconfirmed.
- `outputs/job-33/README.md` says the board will show fewer over-side flags after approval. That depends on the same PR.

## How to use them
- The weekly Brain dream reads `brain-dream-review.md` first. Before a skill claims a fix is live, it reads
  `verify-a-job-landed.md`.

## Assumptions
- Only job 33 finished in the window. Job 34 has no folder.
- "Nothing new" is a judgement for a single job. I did not invent a lesson from it, so I wrote one skill for the
  review method, not for the betting model.
- `learned_from: 35` follows the rule for this job. The evidence is job 33's README against the code.
