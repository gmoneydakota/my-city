# Job 39: weekly betting-model review (2026-12-07)

**Result: no code change.** Nothing in `bets/` was edited, because the data does not support a change right now. The test suite was not re-run since no code changed.

## What I looked at
13,466 graded rows in `bets/history/shadow_bets.csv` (2026-10-31 to 2026-12-07, 38 days), `bets/learned.json` and `bets/history/learning_log.json`. I did not open `projections_log.csv` separately, because `learned.json` already holds its calibration (for example nba:points scale 0.978). I did not open `board/latest.json` either.

## Candidate weaknesses, and why each was rejected
1. **Props: overs lose, unders win.**
   - Excluding anytime_td, 4,717 over/under pairs show overs winning 47.4% against a market-implied 49.5%, and unders winning 52.6%. That is about 3 standard errors, and it is the same in NBA and NFL.
   - It has **faded**. Split at the median date, the first half shows overs at 45.1% and unders at 54.9% (n=2,456 pairs). The second half shows 50.0% for each (n=2,261 pairs).
   - A side-bias constant fitted to the whole window would over-correct against what is happening now. Re-check on **2026-12-21**. Add a constant only if overs are again 2 or more points below implied across at least 1,500 pairs in the latest 2 weeks.
2. **NFL anytime_td is overconfident.**
   - Rows with no market anchor (2026-11-01 only): model p 0.121 against a 4.8% win rate in the lowest price bucket (n=105).
   - The one-sided fix (`ONE_SIDED_HOLD` and `one_sided_fair` in `engine.py`) is already in place. Rows graded since then (n=96, one or two days) are too few to judge it.
3. **High-EV picks lose money.**
   - EV above 3% picks: NFL props 278 picks, p 0.601, won 45.3%, ROI -13.6%. NBA totals 78 picks, won 42.3%, ROI -18.9%.
   - These are almost all from early November, before the learner cut the model's weight (game weights are now ML 0.055, Spread 0.029, Total 0.025). Since 2026-11-20 only 8 picks cleared the 3% EV bar, so there is nothing to test.
   - Model log-loss is worse than the market's in every market: ML 0.621 vs 0.588, Spread 0.724 vs 0.692, Total 0.715 vs 0.693, Prop 0.713 vs 0.690. The learner already keeps the blend close to the market.

## Honest read
The model has no demonstrated edge over the market. Overall model leans are 44.4% wins with ROI -5.2%, which is about the vig. The extra data this week has not exposed a stable, fixable weakness.

## Brain
Added a gotcha to `brain/skills/betting-model-learning.md`: split by date before adding a side-bias constant.

## Assumptions
- Standard errors use p=0.5 for two-way props.
- "Early" and "late" are a median-date split of graded prop rows.
