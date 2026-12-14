# Job 42: weekly betting-model review (data as of 2026-12-14)

**Result: no change to `bets/betmodel/`. The data does not justify one.** No files in `bets/` were edited. `cd bets && python3 test_betmodel.py` passes.

## What the data shows
Graded shadow bets: 15,006 (2026-10-31 to 2026-12-13, 44 dates). Graded projections: 21,242.

1. **The market beats the model, and the learner already knows it.** Log loss, model vs market: ML .620 vs .593, Spread .721 vs .692, Total .718 vs .693, Prop .715 vs .690. Learned weights on the model are ML 0.049, Spread 0.026, Total 0.022 and Prop 0.007, so blended p is almost the market price. Shadow bets are logged on both sides, so win rate is 50% everywhere and ROI is about -4.5% (the vig). Games where the model's p differs from the market by more than 4 points are the exception. There the model leaned the wrong way: Props n=412, win 47.3% against model p 57.7% and market 48.3%. Totals n=103, win 47.6% against model p 56.4%. Spreads n=21, 42.9%. A smaller weight is the right response, and the learner already applies it. The disagreement is now tiny (mean |p - market| 0.002 in December).
2. **Over-side bias is not stable, so I did not add a side correction.** Over props (non-TD, n=5,241) won 48.1% against p 49.5% (gap -1.4 pts, SE 0.7). Split by date, the first half's gap was -4.3 pts and the second half's was +1.5 pts. In both leagues the sign flipped (NBA -4.1 then +1.2, NFL -4.6 then +1.8). Job 27's "half the gap" rule needs a gap that holds in both halves, and this one does not. The earlier bias has gone, or it was noise. Re-check on 2027-01-04 and apply a correction only if both halves are negative again.
3. **Projection calibration looks fine.** Actual/projected for NBA stats in Nov and Dec is 0.96-0.99, and the learner's scales (0.976 to 0.98) already cover that. The z standard deviation is 0.96-1.04 for NBA. NFL rush_yds (z sd 1.26 to 1.35) and rec_yds (1.22 in Nov, 1.07 in Dec) are wider than projected, and the learner's sd_scale (1.25 and 1.17) already compensates. I can't tell from the log whether it is pre- or post-adjustment, so the next run shows whether it is still too narrow.
4. **Anytime-TD (the old long-shot problem) can't be re-checked.** There are only two dates (2026-11-01/02, 292 graded). Win rates by implied probability: 5.4% against implied 5.4%, 9.7% against 14.9%, and 20.0% against 25.0%. That was before or around the job 22 fix (`ONE_SIDED_HOLD`, still present), and no post-fix rows exist.

## Assumptions
- Shadow-bet ROI is flat-stake at the quoted price. Pushes and voids are excluded.
- "Halves" means the earlier and later half of rows by date, so each half has about 2,600 rows.

## What the owner will see after approving
Only this report, plus two new lines in the brain skill `betting-model-learning`. The Bets tab and the model are unchanged.
