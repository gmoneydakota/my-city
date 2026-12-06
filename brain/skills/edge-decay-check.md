---
title: Check whether an edge has faded
tags: betting, statistics, decay, walk-forward, recheck, market, bias
agents: quant, analyst, coder
learned_from: 36
related: factor-edge-test, betting-model-learning, stock-signal-model
---
## When to use
A gap or edge was found earlier (job 27: over props won 43.2% where the price implied 49.3%) and you need to know if it still holds before you change the model or act on it. Use it on any weekly re-check, too.

## How
1. Fix the periods: split the graded rows into equal calendar windows (e.g. two halves of the whole history, then the latest 14 days). Use the same bucket definition as the original finding (market, side, stat, probability bucket).
2. For each window compute n, the win rate `w`, the average market-implied probability `p` (for two-way props, de-vigged), and the gap `g = p - w`. Also `SE = sqrt(w(1-w)/n)`.
3. Print one row per window: `n | w | p | gap (points) | SE (points)`. Keep the sign convention the same as the original finding, so you can see a fade as a shrinking gap.
4. Read the table, not the total. A gap that is large in the all-time total can be made by its early part alone. Job 36: over-prop gap was 3.0 points overall (n=3,749, SE 0.8), but it failed in the last two windows.
5. Decide with these rules:
   - **Holds:** the gap is at least about 2 SE in every window, with n of at least about 1,000 per window for props, and it also shows in the latest window.
   - **Faded:** the gap is still positive but below 2 SE in the latest window or two. Do not add a correction tuned to the old pattern. Set a re-check date and the threshold that would reopen it.
   - **Gone or reversed:** drop the idea and say so in the README.
6. Write the re-check rule as a dated line, e.g. "re-check on 2026-12-14: if gap is at least 3 points with n of at least 1,000 in the last 14 days, add a named constant with a test; else drop it."

## Gotchas
- A fade in the latest window can be noise too. Look at two windows before calling it a trend, and say which ones you used.
- Do not average a faded gap with the old one to "smooth" it. The average hides the change you are trying to see.
- If you do act on a holding gap, use about half of it (see `betting-model-learning`, step 4), and record the date so the next check can compare.
- A gap measured on pairs is one observation per pair, not per bet; the SE must use the pair count.
- If the market's own de-vigged price carries the same gap, blending with the market will not remove it. Check that first.
- Subgroups still need the 50-row minimum per cell (see `factor-edge-test`). Small cells that look strong are curiosities to log, not evidence.
