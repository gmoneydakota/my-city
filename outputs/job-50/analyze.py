"""Job 50 diagnostics (read-only). Run from bets/:  python3 ../outputs/job-50/analyze.py"""
import csv
import json
import math
import sys
from collections import defaultdict

sys.path.insert(0, ".")
from betmodel import common, props  # noqa: E402

rows = list(csv.DictReader(open("history/projections_log.csv")))
R = [r for r in rows if r["actual"] not in ("", "DNP")]
print("graded", len(R), "DNP", sum(r["actual"] == "DNP" for r in rows),
      min(r["date"] for r in R), max(r["date"] for r in R))

g = defaultdict(list)
for r in R:  # proj/sd are logged after that day's calibration, i.e. as used
    m, s, a = float(r["proj"]), float(r["sd"]), float(r["actual"])
    d = m < props.DISCRETE_BELOW
    line = props.fair_line({"mean": m, "sd": s, "discrete": d})
    o = common.prob_over_under(line, m, s, d)[0]
    g[r["league"] + ":" + r["stat"]].append((r["date"], m, s, a, line, o))

print("\nP(over) at the model's own fair line: predicted vs actual")
for k, v in sorted(g.items()):
    for lab, sub in (("all", v), ("<Dec", [x for x in v if x[0] < "2026-12-01"]),
                     ("Dec", [x for x in v if x[0] >= "2026-12-01"])):
        if not sub:
            continue
        n = len(sub)
        act = sum(x[3] > x[4] for x in sub) / n
        pred = sum(x[5] for x in sub) / n
        ratio = sum(x[3] for x in sub) / sum(x[1] for x in sub)
        z = math.sqrt(sum(((x[3] - x[1]) / x[2]) ** 2 for x in sub) / n)
        print(f"{k:14s} {lab:4s} n={n:5d} actual/proj {ratio:.3f}  over pred {pred:.3f} actual {act:.3f} "
              f"se {math.sqrt(act * (1 - act) / n):.3f}  rms z {z:.2f}")

print("\nby projection quintile (low -> high)")
for k, v in sorted(g.items()):
    v = sorted(v, key=lambda x: x[1])
    n = len(v)
    q = [v[i * n // 5:(i + 1) * n // 5] for i in range(5)]
    print(f"{k:14s} actual/proj", [round(sum(x[3] for x in s) / sum(x[1] for x in s), 3) for s in q],
          "over", [round(sum(x[3] > x[4] for x in s) / len(s), 3) for s in q])
