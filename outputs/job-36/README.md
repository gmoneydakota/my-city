# Job 36: weekly self-improvement of the betting model (as of 2026-11-30)

**Result: no change to `bets/betmodel/` and no new tests. The data does not justify a change.** I did not touch `bets/history/` or `learned.json`.

## What I looked at
10,906 graded bets in `shadow_bets.csv` (2026-10-31 to 2026-11-29; 242 voids and 6 pushes excluded), 15,451 graded projections, `learned.json` and `learning_log.json`. I split by market, league, side, stat, implied-probability bucket and time. `cd bets && python3 test_betmodel.py` runs 20 tests, all OK.

## What the numbers say
- **Game markets (ML/Spread/Total):** about 3,100 graded bets, ROI -4.5% to -14%, roughly the vig. Learned weights are 0.063 / 0.035 / 0.029, and log-loss shows the market beats the model (ML 0.5701 vs 0.6106; Spread 0.6929 vs 0.7261; Total 0.6926 vs 0.7121). The learner already leans on the market, which is correct.
- **Props:** prop weight is 0.01, so the price is almost entirely the de-vigged market. Log-loss model 0.7142, market 0.6886, blend 0.6886. Projections are close to calibrated (scales 0.966 to 1.009).
- **Model "leans"** are 423 W / 533 L (44.3%, ROI -5.3%). Strong leans are 251 W / 402 L (38.4%, ROI -13.5%). The model's own disagreement with the market loses money, so more model weight would hurt.
- **Over side bias (job 27's finding):** over props won 3.0 points less than the price implied (n=3,749 pairs, standard error 0.8, excluding anytime_td). **It has faded:**

  | Period | Over gap (points) | n |
  |---|---|---|
  | First half (to 15 Nov) | -4.8 | 2,278 |
  | Second half | -0.2 | 1,471 |
  | Last 7 days (23 to 29 Nov) | -0.5 | 722 |

  A fixed over discount would be tuned to a pattern that has mostly stopped, so I did not add one. No over-side constant exists in `bets/betmodel/` today (grepped "bias" and "over_"), so job 27's recommended change never landed. I judge that correct for now.
- **Anytime TD (one-sided):** 292 graded, all from 1-2 Nov, before job 22's `one_sided_fair` fix. Long shots priced at about 0.12 won 5.3%. No graded rows exist since the fix, so I cannot yet check whether `ONE_SIDED_HOLD = 0.90` is enough. For implied under 12%, wins were about half the implied rate, so the hold may be too small for long shots. That is a hypothesis, not a result.
- **Small-n curiosities, not acted on:** NBA `pra` unders won 77.8% (n=45) and `threes` unders 71.8% (n=39). Both are under the 50-row minimum.

## Assumptions and re-check rules
- A change needs about 50+ graded rows per cell and a gap that holds in both halves and the latest week. The over gap fails the last two.
- **Re-check on 2026-12-14:** if over props in the latest 14 days again show a gap of at least 3 points with n of at least 1,000, add a half-gap discount as a named constant in `engine.py` with a test. Otherwise drop the idea.
- **Re-check anytime_td** once about 100 post-fix rows are graded; if long shots still win well under their implied rate, raise the hold for long shots.
- Break-even for a -110 bet is 52.4%. No segment clears it with enough data.

## What the owner will see after approving
Only this report plus one gotcha line in `brain/skills/betting-model-learning.md`. The city and the model behave exactly as before.
