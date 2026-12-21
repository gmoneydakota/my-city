# Job 47 - weekly betting-model review (2026-12-21): no model change

**Files changed:** none in `bets/`. The data does not justify a change, and the brief said to leave the code alone in that case. Only this report and one brain-skill note were added.
Tests: `cd bets && python3 test_betmodel.py` -> 20 tests, OK (code unchanged).

## What the data says (17,582 graded bets, 2026-10-31 to 2026-12-21; shadow_bets.csv)
| Market | n | win | price-implied | ROI per bet |
|---|---|---|---|---|
| NBA ML / Spread / Total | 684 / 1,382 / 1,764 | 50.0% | 52.1-52.4% | -4.3% to -4.6% |
| NFL ML / Spread / Total | 228 / 454 / 498 | 50.0% | 52.1-52.3% | -4.4% to -10.0% |
| NBA props, over / under | 2,936 each | 48.1% / 51.9% | 52.9% / 53.3% | -9.0% / -2.6% |
| NFL props, over / under | 3,496 / 3,204 | 46.6% / 50.7% | 49.6% / 53.3% | -7.3% / -4.9% |

Every market loses roughly the bookmaker's hold (about 4.5%). There is no edge to protect and no large, clear leak.
The learner already knows this. In `learned.json` the model's weight is 4.2% for ML, 2.3% for Spread, 1.9% for Total and 0.6% for props, because the model's log-loss is worse than the market's in all four (props 0.7135 vs 0.6896). The "model leans" scoreboard is 450 W / 557 L (-4.9% ROI) and strong leans are 254 / 404 (-13.3%).

## Weaknesses I looked at, and why I did not change code
1. **Prop over/under side bias: not stable, so no fix.** Job 27 saw overs under-winning (43.2% vs 49.3% implied). By month, overs won 35.8% (Oct, n=268), 45.3% vs 50.2% implied (Nov, n=4,021) and 52.5% vs 52.7% implied (Dec so far, n=2,143). Unders went the other way: 52.5% in Nov, 47.5% vs 53.3% implied in Dec. The gap flipped sign, so a fixed over-penalty would have lost money in December. A grep finds no side-bias constant in `bets/betmodel/`, so nothing needs removing. Re-check when December has about 1,000 more rows per side.
2. **Model-flagged big-EV overs lost badly, but this is already neutralised.** In November, over-side props with EV above 5%: 279 bets, won 23.3% vs 28.8% implied, ROI -24.7%. The model said 37.4% while the market said 45.5%. Unders with EV above 5% broke even (53.3% vs 53.4%, n=107). Since `prop_weight` fell to 0.006 the blended p sits on the market, and December has no EV>5% props graded at all.
3. **Long-shot anytime-TD pricing: already fixed by job 22.** `ONE_SIDED_HOLD` is present at `betmodel/engine.py:163`. The graded rows (292, all before December) predate the fix: p_model 12% vs 4.5% actual in the under-10% bucket (n=111). No graded rows exist yet with the fix, so its effect can't be measured.
4. **Projection calibration** is near neutral. The scales in `learned.json` are 0.97-1.02 for every stat. NFL rush_yds and rec_yds spreads were about 26% and 16% too narrow and the learner already widens them (`sd_scale`).

## Things I did not do
- No new factor or filter. I found no bucket with 50 or more rows and a gap beyond about 2 standard errors that the learner hasn't already handled. Small buckets (ML 10-20% implied: 52 rows, won 11.5% vs 15.8%) are inside the noise.
- No edit to `bets/history/` or `learned.json`.

## What the owner will see after approving
Nothing changes in the city or the board. The PR adds this report and one gotcha in the `betting-model-learning` skill.

## Assumptions
- "Hold about 4.5%" is read from the no-edge markets' ROI, not measured from the books.
- Pushes and ungraded bets were excluded.

This is an educational model, not financial advice. Markets can move against any signal.
