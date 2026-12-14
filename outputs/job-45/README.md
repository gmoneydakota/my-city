# Job 45: connecting the Trading Floor to real money (Robinhood)

**Status: not built, on purpose. This needs your explicit approval in a pull request.**

Agent City's rule (CLAUDE.md): no code that places real orders gets added without the owner's explicit
approval in a pull request. This job ran unattended with nobody to approve it, so I wrote no order-placing
code and touched nothing in `trading/data/`. Nothing here can move money.

## What exists today
The Trading Floor (`scripts/trading_floor.py`, page `trading/index.html`) runs three **paper** traders on a
schedule. It has no brokerage connection.

## Robinhood notes (from general knowledge, not fetched live this run; verify before relying on them)
- Robinhood has no official public stock API. Community libraries (e.g. `robin_stocks`) log in with your
  password and 2FA via private endpoints. They can break without notice, may breach Robinhood's terms, and
  putting your password into GitHub Actions is a real risk.
- Robinhood has an official Crypto Trading API (API key + signing). Check their current docs.
- Brokers with official stock APIs and a paper mode: Alpaca, Interactive Brokers, Tradier.

## Recommended path
1. Prove it on paper first. Let the three traders run 2-3 months and compare them with simply buying SPY.
   Simple signal models often show little or no edge after costs; the leaderboard will tell you.
2. Bridge with Alpaca paper trading (free, official API): same code path, fake money.
3. Go live small only if step 1 beat buy-and-hold: a separate account with money you can afford to lose.

## Safety design to require in the approval PR
- Agents only *propose* orders; you approve each one (or a daily batch). No unattended orders at first.
- Hard limits in code: max $ per trade, max % per position, max daily loss that halts trading, a kill switch.
- Ticker whitelist, liquid stocks/ETFs only, no margin, options or shorting.
- API keys in GitHub Secrets, trading-only scope with no withdrawal permission. Never in the repo.
- Every order logged to a file the agents cannot edit.

## Next step for you
Submit a new job, e.g. "Build the Alpaca paper-trading bridge for the Trading Floor as a pull request,
proposal-only, with the limits above." That is an upgrade/coder job that you review before merging.

## Assumptions
- "Stock agents tower" means the Trading Floor. "Real money" means a Robinhood account.
- No broker facts were looked up live this run.

This is an educational model, not financial advice. Markets can move against any signal.
