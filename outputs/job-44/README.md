# Job 44: connecting the Trading Floor to real money (plan only, nothing built)

Written 2026-12-14. **No code was written and no broker was connected.** That is deliberate.

## Why I stopped
- The city's rules (CLAUDE.md) say: never add code that places real orders without the owner's explicit approval in a pull request. An unattended job can't get that, so it has to be a reviewed PR you approve.
- Hooking an automated system to your real money is an irreversible, outward-facing step. It shouldn't happen as a side effect of a background job.
- The Trading Floor's traders are paper traders that are still proving themselves. Check the Trading Floor page for their track record before risking money. Backtests and paper results often fail to carry over to live trading.

## Robinhood specifically
- Robinhood has no official API for stocks or options for individuals. Its official API covers crypto only.
- The unofficial libraries that log in to Robinhood with your username and password break its terms of service. They can get the account locked, and they would mean storing your login on GitHub. I won't build that.
- Brokers with official, supported trading APIs include **Alpaca** (free paper and live accounts, built for this), **Interactive Brokers**, and **Schwab** (the floor already uses Schwab for read-only data).

## Recommended path (each step is its own PR, and you approve each one)
1. Keep paper trading until a trader has a long enough record that beats buy-and-hold after costs.
2. Open an Alpaca **paper** account. Add its keys as GitHub secrets (`ALPACA_KEY`, `ALPACA_SECRET`). Never paste them in chat or commit them.
3. A PR adds an opt-in `scripts/floor/broker.py` that mirrors the floor's paper trades to Alpaca's paper account only.
4. After a few weeks of paper results, a second PR enables live mode with hard limits:
   - a small amount you can afford to lose;
   - max position size and max loss per day;
   - a kill switch (a flag in a file or secret that stops all orders);
   - a log of every order.
5. Rules to know: accounts under $25,000 are limited to 3 day trades per 5 days (pattern day trader rule). Options need broker approval.

## What I need from you to continue
Reply with: the broker (I suggest Alpaca), the dollar amount, the max loss per day, and which trader(s) to follow. Then ask for an upgrade job that builds step 3. Paper mode first.

## Assumptions
- "Give them money" means live trading with your funds. I did not move or touch any money.
- You want the Trading Floor traders, not the daily `market-signals` watchlist.

This is an educational model, not financial advice. Markets can move against any signal.
