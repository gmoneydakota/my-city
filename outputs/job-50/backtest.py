"""Job 50 walk-forward backtest (read-only). Run from bets/:  python3 ../outputs/job-50/backtest.py

Each date is scored with a calibration fitted ONLY on earlier dates.
  current  = the projection exactly as logged (what the model really used that day)
  fixed    = scale fitted on the un-calibrated projection (compounding bug removed)
  skew     = fixed + gamma (right-skewed) distribution instead of normal
Rows logged before 2026-12-28 carry no stamp of the scale applied, so it is approximated by today's
learned.json value (a mild look-ahead, used only to undo the old scale).
"""
import csv
import json
import math
import statistics
import sys
from collections import defaultdict

sys.path.insert(0, ".")
from betmodel import common, learn, props  # noqa: E402

LEGACY = json.load(open("learned.json"))["calibration"]
VARIANTS = ("current", "fixed", "skew")


def p_over_push(line, m, s, kind):
    d = m < props.DISCRETE_BELOW
    if kind == "skew" and not d:
        o, _, push = common.prob_over_under(line, m, s, False, skew=True)
    else:
        o, _, push = common.prob_over_under(line, m, s, d)
    return o, push


R = []
for r in csv.DictReader(open("history/projections_log.csv")):
    if r["actual"] in ("", "DNP"):
        continue
    key = r["league"] + ":" + r["stat"]
    c = LEGACY.get(key, {"scale": 1, "sd_scale": 1})
    m, s = float(r["proj"]), float(r["sd"])
    R.append(dict(key=key, date=r["date"], id=(r["event_id"], r["athlete_id"], r["stat"]), m=m, s=s,
                  rm=m / c["scale"], rs=s / c["sd_scale"], a=float(r["actual"])))

by_key = defaultdict(list)
for r in R:
    by_key[r["key"]].append(r)
for rows in by_key.values():
    for d in sorted({r["date"] for r in rows}):
        past = [(r["rm"], r["rs"], r["a"]) for r in rows if r["date"] < d]
        cal = learn._fit_calibration(past)
        for r in rows:
            if r["date"] == d:
                r["fm"] = r["rm"] * cal["scale"] if cal else r["rm"]
                r["fs"] = r["rs"] * cal["sd_scale"] if cal else r["rs"]
                r["warm"] = cal is not None


def get(r, v):
    return (r["m"], r["s"]) if v == "current" else (r["fm"], r["fs"])


def ll(p, y):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


print("A) Projections (warm dates only). over@fair = predicted/actual share above the model's own fair line.")
print("   logloss = average over half-point lines at 0.5x, 0.75x, 1x, 1.25x, 1.5x the logged projection")
for key, rows in sorted(by_key.items()):
    rows = [r for r in rows if r["warm"]]
    out = f"{key:15s} n={len(rows):5d}"
    for v in VARIANTS:
        pred = act = loss = 0.0
        for r in rows:
            m, s = get(r, v)
            line = props.fair_line({"mean": m, "sd": s, "discrete": m < props.DISCRETE_BELOW})
            if v == "skew" and m >= props.DISCRETE_BELOW:  # fair line of the skewed curve
                line = min((math.floor(m * f / 100) + 0.5 for f in range(40, 131, 2)),
                           key=lambda x: abs(p_over_push(x, m, s, v)[0] - 0.5))
            pred += p_over_push(line, m, s, v)[0]
            act += r["a"] > line
            for f in (0.5, 0.75, 1, 1.25, 1.5):
                x = math.floor(r["m"] * f) + 0.5
                loss += ll(p_over_push(x, m, s, v)[0], r["a"] > x) / 5
        n = len(rows)
        out += f" | {v}: {pred / n:.3f}/{act / n:.3f} ll {loss / n:.4f}"
    print(out)

print("\nB) Against real quoted prop lines (model probability only, no market blend)")
ix = {r["id"]: r for r in R}
Q = []
for b in csv.DictReader(open("history/shadow_bets.csv")):
    if b["kind"] != "Prop" or b["result"] not in ("W", "L"):
        continue
    r = ix.get((b["event_id"], b["athlete_id"], b["stat"]))
    if r and r["warm"] and b["price"] and b["p_market"]:
        Q.append((r, float(b["line"]), b["side"], float(b["price"]), float(b["p_market"]), b["result"] == "W"))
groups = {"all": Q}
for q in Q:
    groups.setdefault(q[0]["key"], []).append(q)
for name, rows in sorted(groups.items()):
    out = f"{name:15s} n={len(rows):5d} market ll {statistics.mean(ll(q[4], q[5]) for q in rows):.4f}"
    for v in VARIANTS:
        loss, bets, profit = 0.0, 0, 0.0
        for r, line, side, price, pm, won in rows:
            m, s = get(r, v)
            o, push = p_over_push(line, m, s, v)
            o = 0.5 + props.MODEL_SHRINK * (o / max(1 - push, 1e-9) - 0.5)
            p = o if side == "over" else 1 - o
            loss += ll(p, won)
            if common.expected_value(p, price) > 0.03:
                bets += 1
                profit += common.american_to_decimal(price) - 1 if won else -1
        out += f" | {v}: ll {loss / len(rows):.4f} bets {bets} roi {profit / bets if bets else 0:+.3f}"
    print(out)
