# Job 50: weekly betting-model improvement (2026-12-28)

**Three fixes in `bets/betmodel/`. They make the probabilities more honest; they do not give the model an edge.**
Tests: `cd bets && python3 test_betmodel.py` → 31 tests (11 new), all OK. `bets/history/` and `learned.json` are untouched.

**Data used (as of the 2026-12-28 10:07 UTC learner run):** 29,008 graded projections, 20,232 graded bets,
10,974 quoted prop lines matched to a projection, `picks.csv`, `learned.json`, `learning_log.json`, `board/latest.json`.

## 1. The learner was only correcting about half of each bias (a code bug)
It compared actual results with projections that **already included** yesterday's correction, then *replaced* the
correction with the new figure. That settles near the square root of the right value. In today's data:

| Stat | Correction applied | Bias still left | Correction after the fix |
|---|---|---|---|
| NBA points | ×0.976 | ×0.976 | ×0.953 |
| NBA rebounds | ×0.971 | ×0.970 | ×0.943 |
| NFL rush_yds spread | ×1.237 | ×1.27 | ×1.449 |
| NFL rec_yds spread | ×1.151 | ×1.16 | ×1.317 |

**Fix:** each logged projection now records the correction applied to it (`cal_scale`, `cal_sd`), and the learner
divides it out before fitting. Older rows use a frozen table (`LEGACY_CAL`).

**Walk-forward check** (each date scored with a fit from earlier dates only). Share of results above the model's
own 50/50 line, November / December (50% is right):

| Stat | Before | After |
|---|---|---|
| NBA points | 47.7 / 47.6% | 50.4 / 50.2% |
| NBA rebounds | 48.1 / 47.2% | 50.3 / 49.4% |
| NBA points+rebounds+assists | 45.8 / 44.9% | 48.7 / 47.4% |

It is not better everywhere. NBA assists and threes, and NFL pass_yds, pass_tds and receptions, scored very slightly
worse. Those differences are small, and the NFL passing samples are only about 200 rows.

## 2. NFL rushing and receiving yards overrated the over
At the model's own 50/50 line, only **45% of rec_yds** (1,401 rows) and **43% of rush_yds** (709 rows) went over, in
both months. The model used a symmetric bell curve, but yardage is lopsided: a few huge games pull the average above
the typical game. **Fix:** for these two stats, price with half bell curve, half right-skewed (gamma) curve.

| Real quoted lines, model only (lower log-loss is better) | n | Before | Fixes 1+2 | Market |
|---|---|---|---|---|
| NFL rush_yds | 1,054 | 0.7379 | about 0.728 | 0.6929 |
| NFL rec_yds | 2,728 | 0.7099 | about 0.706 | 0.6931 |
| All props | 10,974 | 0.7040 | about 0.702 | 0.6920 |

- The gain is modest (standard errors clustered by game): about 1.9 for rush_yds and 1.8 for all props, but under 1
  for rec_yds, where the clearer evidence is the calibration at the 50/50 line.
- A pure gamma curve was **rejected**: it overshot (58% and 56% went over).
- The 50/50 weight is my judgement, not a fitted value, and I chose it after seeing that overshoot. I tried about six
  variants, so treat the result as promising. **Re-check on 2027-01-25.**

## 3. Every "best" Underdog leg was the model on its own
When no sportsbook quotes the same line, the leg had no market to blend with, so the learned 5.5% model weight never
applied. On today's board:

| Underdog legs | Count | Highest probability | Rated "best" |
|---|---|---|---|
| With a sportsbook price | 21 | 53% | 0 |
| Without one | 21 | 67% | 12 |

These legs are never graded, so the learner could not catch it. On graded sportsbook lines the model alone does worse
than a coin flip (log-loss 0.704 against 0.693). **Fix:** with no sportsbook price, the pick'em line itself is the
market (50%, adjusted for payout multipliers), blended with the model at the learned weight.

Also fixed: the board showed the *over's* market probability on "Lower" legs.

**This one you will notice.** Those legs will sit near 50%, so Underdog "best" picks and suggested entries will mostly
or entirely disappear. On today's board none would qualify. That is the honest reading of the data, but if you want the
old behaviour, drop the `if p_mkt is None` block in `engine.py`.

## Backtest of betting the model's own edges (above 3% expected value, flat 1 unit)
| Strategy | Bets | Win rate | Return per bet | Worst drawdown |
|---|---|---|---|---|
| Every quoted side (baseline) | 10,974 | 50.0% | -5.6% | 614 units |
| Model, before | 3,408 | 51.5% | -2.3% | 106 units |
| Model, fixes 1+2 | 3,191 | 51.9% | -1.5% | 109 units |

It still loses money. NBA points alone shows +5.2% (1,470 bets), but it was one of many slices and legs in the same
game move together, so I did not act on it.

**Current reading: AVOID real money on the model's own disagreements with the market.** What would change my mind: model
log-loss below the market's over a few thousand new graded lines.

## Looked at and left alone
- **Card picks:** -81 units in November (said 56%, won 44%). The card logged only 6 picks in December, because the
  learner already cut the model's weight.
- **Over-prop bias:** +2.0 points in November, -0.9 in December, +0.3 in the last 14 days. No correction.
- **Game markets:** the market still predicts better than the model; the learner already leans on it.

## What you'll see after approving
- On the first learner run, the corrections jump to the values in the table above (NBA projections drop about 2 to 3%
  more). The learning log will report this as lessons.
- NFL rushing and receiving fair lines and "bet if the line is at or below" levels will be lower.
- Far fewer Underdog "best" picks.
- No change to the 3D city.

## Files
- `bets/betmodel/`: `learn.py`, `props.py`, `common.py`, `engine.py`, `board.py`
- `bets/test_betmodel.py`
- `brain/skills/betting-model-learning.md`
- `outputs/job-50/`: the analysis scripts. Run them from `bets/`, for example `python3 ../outputs/job-50/backtest.py`.
  `analyze.py`, `backtest.py`, `parts.py` and `after.py` give the numbers above.

## Assumptions and limits
- Old rows don't say which correction was applied, so I used today's. Early-November rows had somewhat different ones.
- The backtest covers about two months and one part of each season. The "fixes 1+2" log-loss values come from
  `parts.py` (the `mix` column, shown as a change from "before").
- Fix 3 has no graded Underdog legs behind it. It rests on how the model does against sportsbook lines.
- I could not read the git history of `learned.json` (the command needed approval).

This is an educational model, not financial advice. Markets can move against any signal.
