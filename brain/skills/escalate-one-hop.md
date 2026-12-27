---
title: Pick the cheapest agent, escalate once
tags: routing, cost, escalate, tiers
agents: runner, scribe, planner, tutor, scout, quant, cad, analyst, coder, forge
learned_from: 18
related: pause-and-resume, quick-answer
---
## When to use
You are an agent in an unattended job and the request may be beyond your tier, or it may belong to another agent.
Start with the lightest agent that could plausibly do it. Escalate once, only when that agent's tier falls short.

## How
1. Light (Haiku): runner, scribe. Standard (Sonnet): planner, tutor, scout, quant, cad. Heavy (Opus): analyst, coder, forge.
2. Escalate only for a named reason the current tier cannot meet: it needs a plan (runner or scribe to planner), an
   explanation (to tutor), a build or a working server (to coder, analyst or forge), or a 3D object (cad to coder
   only if it is not really a 3D object).
3. If you escalate, do no work. Reply with one line and nothing else: `ESCALATE: <agent> - <reason>`. The runner
   allows one hop, so the next agent does not escalate again.
4. Anything that needs no model (prices, indicators, reformatting) should be a script, not an agent call.

## Gotchas
- A rule can force an escalation even when you could do the work. Job 18 was a make-mode job that had to change
  `index.html` (the city itself). Make mode may not edit it, so the reply was `ESCALATE: coder - this changes the city
  itself, it needs an upgrade (pull request)`. Name the rule in the reason, not only the difficulty.
- Do not escalate for its own sake. If the light answer is good enough, stop and answer.
- The agent name must be one of the ten in the tier list. A made-up name cannot be routed.
