---
title: Review the week and pick the brain's next skill
tags: brain, dream, review, weekly, skills, audit
agents: scribe, runner, analyst
learned_from: 35, 36, 38, 41, 42
related: learn-a-skill, verify-a-job-landed, pause-and-resume
---
## When to use
The weekly "Brain dream" job, or any review of what the city did over a date window. Do this before you write or
change a skill, so the choice rests on what the jobs actually showed.

## How
1. Fix the window in UTC (e.g. 22 to 29 Nov 2026). Write it at the top of the README.
2. List the job folders and their finish times: `outputs/job-*/job.json` has `finished_at`. Keep the jobs that
   finished inside the window. Note any job whose README is missing or has only a PROGRESS.md.
3. Find lessons the jobs wrote down: `Grep` for `Skill learned` in `outputs/job-*/README.md`. Use the `Grep` tool,
   not Bash, so it cannot hit an approval prompt. Read the lines around each hit.
4. Test each job's claims with `verify-a-job-landed`: names in the README, the test count, and the branch or PR in
   `upgrade.json`. A claim that did not land is a finding for the owner, not a skill edit.
5. Check the links. Every slug in `brain/INDEX.md` must match a file in `brain/skills/`. Every `related:` entry in a
   skill file must be a real slug. Fix only links inside the skill files you are editing.
6. Pick 1 or 2 gaps: a lesson from step 3 that no skill covers, or a skill that is thin (few gotchas, empty
   `learned_from`). Improve an existing file before you add a new one (see `learn-a-skill`).
7. If the week had no new jobs and no new lessons, change nothing. Say so in the README and name the files you checked.

## Gotchas
- One job in a week is a sample of one. Write a lesson as "job N showed X", not as a rule.
- A skill should describe a method (steps, commands, traps), not this week's answer. Keep the job numbers as evidence.
- Do not edit `brain/INDEX.md` or `brain/brain.json`. `scripts/brain.py` regenerates them after the job.
- Review the code the skills describe, not only the README that claims it. The README can be wrong.
- A "no change" job still counts as a finished job in the window (job 36 was one). Its lesson is the finding, not a code edit.
- A job's `upgrade.json` can point at a PR that is still open. Then the skill line it describes is not on `main` yet. Read the skill file on `main` before you call a lesson "in the brain", and do not add a twin of a line that waits in a pending PR.
- A README can be a stub. Job 38's README held only its title, while its PROGRESS.md said "README written". Count a job
  as reviewed only when its README has the result and the files; flag a stub for the owner and do not write it for the job.
- A stub is a job that wrote nothing. Job 41's README was a title and a blank line, and its PROGRESS.md still had every box
  unchecked. Read PROGRESS.md first: if nothing is ticked, record the job as "no output" and do not write its review.
- A job can finish with no change and no README lesson but a real plan (jobs 44 and 45 wrote gated plans for
  real-money trading). Check `outputs/job-*/README.md` for a "Not built" or "plan only" line before you call the week empty.
- A web lookup can be denied in an unattended run (job 46's WebSearch). Mark any fact that needs it "not confirmed" in the README.
- Window edges: a job that finished in the last hours before the window starts belongs to the previous review (job 35 finished 29 Nov 15:48 UTC). Check `finished_at`, not the folder date.
- Do not use `python3` or other shell tools here just to count or tabulate; `Grep` and `Read` on `job.json` are enough and need no approval.
