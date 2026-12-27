---
title: Build a stock buy/sell signal model
tags: stocks, quant, backtest, signals, market
agents: quant
learned_from:
related: betting-model-learning, factor-edge-test, edge-decay-check
---
## When to use
"When should I buy X", screeners, watchlist reports, backtests. Start from `scripts/signals.py`, which already
scores a ticker. Build on it rather than writing a second scorer.

## How
1. Get prices with no model call: `python3 scripts/market_data.py TICKER --years 5 --csv outputs/job-N/ticker.csv`
   (Yahoo, then Stooq as fallback, no key). Never type a price from memory.
2. Get current news with WebSearch. Write the date of the prices and of the news at the top of the report.
3. Know what `scripts/signals.py` scores (`score_at`, range -4 to +8; check the code if it changes). It adds or takes away a point for each of:
   price above or below the 200-day average; 50-day above or below the 200-day; up over 3 months (+1 only, never -1);
   beating the benchmark over 3 months (+1 only); MACD histogram positive and rising (or negative and falling); RSI
   below 32 (+1, only inside an uptrend, otherwise 0) or above 75 (-1). It adds 2 when price sits within 3% of the
   50-day in an uptrend with RSI under 55 (the "pullback" entry zone). Labels: 5 or more is BUY ZONE, 3 to 4 WATCH /
   ACCUMULATE, 0 to 2 HOLD / NEUTRAL, below 0 AVOID. Its suggested stop is close minus 2 x ATR(14).
4. Backtest the signal the same way `signals.py` does: the forward 20-trading-day return on signal days (`FWD = 20`,
   signal = score 5 or more) against the return on all days. Report both numbers and the count of signal days.
   `analyse(sym, bars, bench)` returns a dict with the same fields (`backtest`, `score`, `reasons`, `suggested_stop`);
   it is not itself a table.
5. Test whether the gap is bigger than noise before you call it an edge: standard error `sqrt(w(1-w)/n)` on the hit
   rate, and the one-sample check in `factor-edge-test`. Use `edge-decay-check` for a re-check date.
6. Report the signal, the reasons in plain words (the `why` list), the stop, and the backtest numbers. Add a
   "not financial advice" note.
7. To track a ticker every day, add it to `watchlist.json` (the only file outside your job folder you may edit, and
   only when asked).

## Gotchas
- The thresholds in `score_at` were picked by hand. A backtest on the same years that chose them is in-sample. Say
  so, and split the history: choose on the older part, report on the newer part.
- Overlapping signal days are not independent. Ten signal days in one 20-day run are about one observation. Count
  runs, or widen the standard error, before you trust the hit rate.
- Compare with "all days", not with zero. A stock that rose 8% a year has a positive forward return on every day.
- A `None` score means fewer than 63 bars or the moving averages are not warm yet. Do not report a signal for it.
- Use `--demo` only to test code. Its prices are synthetic and must never appear in a report.
- A stop from `2 x ATR` is a suggestion for review, not an order. Never place an order from this model.
- The pullback rule is worth +2 on its own. A stock in a pullback needs only 3 more points to reach BUY ZONE, so
  most of the signal days may come from one rule. Count the days each rule adds before you explain the signal.
- Check the score range against the code before you quote it. This skill once said -6 to +7; `score_at` gives -4 to +8.
