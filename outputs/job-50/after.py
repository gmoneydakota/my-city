"""Job 50: what the changed code does with today's data (read-only). Run from bets/."""
import contextlib
import io
import runpy
from collections import defaultdict
import csv
import sys

sys.path.insert(0, ".")
from betmodel import common, learn  # noqa: E402

groups = defaultdict(list)
for r in csv.DictReader(open("history/projections_log.csv")):
    if r["actual"] not in ("", "DNP"):
        groups[r["league"] + ":" + r["stat"]].append(learn._uncalibrated(r))
print("calibration the next learner run should produce (today -> new)")
for k, rows in sorted(groups.items()):
    c = learn._fit_calibration(rows)
    old = learn.LEGACY_CAL[k]
    print(f"{k:15s} scale {old[0]:.3f} -> {c['scale']:.3f}   sd {old[1]:.3f} -> {c['sd_scale']:.3f}")

# model-only betting on real quoted lines, 3% EV bar: as logged vs the shipped change ("mix")
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("../outputs/job-50/parts.py")
print("\nmodel-only bets at >3% EV on real lines (bets, ROI)")
for stat in ("all", "nfl:rec_yds", "nfl:rush_yds", "nba:points"):
    out = f"{stat:14s}"
    for v in ("cur", "mix"):
        n, profit = 0, 0.0
        for r, line, side, price, _, won in g["Q"]:
            if stat != "all" and r["key"] != stat:
                continue
            o, push = g["p"](r, line, v)
            o = .5 + g["props"].MODEL_SHRINK * (o / max(1 - push, 1e-9) - .5)
            if common.expected_value(o if side == "over" else 1 - o, price) > 0.03:
                n += 1
                profit += common.american_to_decimal(price) - 1 if won else -1
        out += f"  {v}: {n} {profit / n:+.3f}"
    print(out)

print("\nwin rate, ROI and worst drawdown (flat 1-unit stakes, date order); baseline = every quoted side")
date_of = {r["id"]: r["date"] for r in g["R"]}
for v in ("every side", "cur", "mix"):
    n = wins = 0
    total = peak = worst = 0.0
    for r, line, side, price, _, won in sorted(g["Q"], key=lambda q: date_of[q[0]["id"]]):
        if v != "every side":
            o, push = g["p"](r, line, v)
            o = .5 + g["props"].MODEL_SHRINK * (o / max(1 - push, 1e-9) - .5)
            if common.expected_value(o if side == "over" else 1 - o, price) <= 0.03:
                continue
        n += 1
        wins += won
        total += common.american_to_decimal(price) - 1 if won else -1
        peak = max(peak, total)
        worst = max(worst, peak - total)
    print(f"{v:11s} bets {n} win {wins / n:.3f} roi {total / n:+.3f} worst drawdown {worst:.0f} units")
