---
title: Plan a live-money trading bridge (plan only, approval gate)
tags: trading, broker, paper-trading, risk, plan, approval, kill-switch
agents: quant, planner, analyst
learned_from: 44, 45
related: stock-signal-model, factor-edge-test, verify-a-job-landed, escalate-one-hop
---
## When to use
A request to connect a signal, trader or the Trading Floor to a brokerage account ("connect it to my Robinhood",
"place the trades for me"). An unattended job cannot give the owner's approval, so the job writes a plan and
builds no order code. Jobs 44 and 45 both did this. Use the steps below so the next plan is consistent.

## How
1. Refuse to build order code in a job. CLAUDE.md allows it only in a pull request the owner approves. Say so in the
   first line of the README.
2. Check broker facts live before you state them. Use WebSearch and date each fact: whether the broker has an
   official stock API (not only crypto), the pattern-day-trader rule and its current status, and the fees. Job 45
   used general knowledge only and said so; a plan that skips this step is not confirmed.
3. Write the gate, not the trade. Set a paper-first criterion in numbers: the trader beats buy-and-hold after costs
   over a fixed period, with enough trades to matter (use `factor-edge-test` for the break-even and standard error).
   If no trader passes, the plan ends there.
4. Name the paper bridge as step 2: a separate paper account, keys in the host's secret store, never in the repo or
   in chat.
5. List the hard limits the approval PR must enforce: max dollars per trade, max percent per position, a max daily loss
   that halts trading, a ticker whitelist (liquid stocks and ETFs), no margin, options or shorting, a kill switch
   (one flag that stops all orders), and an order log the agents cannot edit.
6. Say the approval loop: agents propose, the owner approves each order or a daily batch. No unattended orders at first.
7. End with "What I need from you": broker, dollar amount, max loss per day, which trader to follow, then the next
   job to request (an upgrade job for the paper bridge, reviewed as a PR).

## Gotchas
- Never store a broker password in Actions or the repo. Unofficial login libraries break terms and can lock the account.
- Paper results often do not carry to live trading (fills, slippage, the costs the model left out). Say so.
- Dates matter: rules such as the pattern-day-trader threshold change. Quote the source and the date you checked.
- The plan is educational, not financial advice. Say that at the end, as the Trading Floor pages do.
