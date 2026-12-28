"""Which half of the fix helps? Also tests a normal/gamma mix for yardage.
Run from bets/:  python3 ../outputs/job-50/parts.py"""
import contextlib
import io
import math
import runpy
from collections import defaultdict

with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("../outputs/job-50/backtest.py")
R, Q, ll, props, common = (g[k] for k in ("R", "Q", "ll", "props", "common"))
YARDS = ("nfl:rec_yds", "nfl:rush_yds")


def p(r, line, v):
    """v: cur = as logged; mean/sd/both = which correction is un-compounded; mix = both + half gamma."""
    m = r["fm"] if v in ("mean", "both", "mix") else r["m"]
    s = r["fs"] if v in ("sd", "both", "mix") else r["s"]
    d = m < props.DISCRETE_BELOW
    o, _, push = common.prob_over_under(line, m, s, d)
    if v in ("mix", "curmix") and not d and r["key"] in YARDS:
        o2, _, push2 = common.prob_over_under(line, m, s, False, skew=True)
        o, push = (o + o2) / 2, (push + push2) / 2
    return o, push


V = ("cur", "mean", "sd", "both", "curmix", "mix")
keys = sorted({r["key"] for r in R})
print("projection log-loss x1000 vs current (negative = better)")
for k in keys:
    rows = [r for r in R if r["key"] == k and r["warm"]]
    res = dict.fromkeys(V, 0.0)
    for r in rows:
        for f in (0.5, 0.75, 1, 1.25, 1.5):
            x = math.floor(r["m"] * f) + 0.5
            for v in V:
                res[v] += ll(p(r, x, v)[0], r["a"] > x) / 5 / len(rows)
    print(f"{k:15s}", " ".join(f"{v} {1000 * (res[v] - res['cur']):+.2f}" for v in V[1:]))


def lossq(q, v):
    r, line, side, _, _, won = q
    o, push = p(r, line, v)
    o = .5 + props.MODEL_SHRINK * (o / max(1 - push, 1e-9) - .5)
    return ll(o if side == "over" else 1 - o, won)


print("\nreal lines: log-loss x1000 vs current, +/- 1 SE clustered by game")
for k in ["all"] + keys:
    rows = [q for q in Q if k == "all" or q[0]["key"] == k]
    if not rows:
        continue
    out = f"{k:15s} n={len(rows)}"
    for v in V[1:]:
        ev, cnt = defaultdict(float), defaultdict(int)
        for q in rows:
            ev[q[0]["id"][0]] += lossq(q, v) - lossq(q, "cur")
            cnt[q[0]["id"][0]] += 1
        mean = sum(ev.values()) / len(rows)
        se = math.sqrt(sum((ev[e] - mean * cnt[e]) ** 2 for e in ev)) / len(rows)
        out += f" | {v} {1000 * mean:+.2f}±{1000 * se:.2f}"
    print(out)

print("\nshare of actuals above the model's 50/50 line, Nov / Dec (0.500 = calibrated)")
for k in ("nba:points", "nba:pra", "nba:rebounds", "nfl:rec_yds", "nfl:rush_yds", "nfl:receptions"):
    out = f"{k:15s}"
    for v in V:
        hits = []
        for dec in (False, True):
            sub = [r for r in R if r["key"] == k and r["warm"] and (r["date"] >= "2026-12-01") == dec]
            n_hit = 0
            for r in sub:
                lines = [i + 0.5 for i in range(int(r["m"] * 0.3), int(r["m"] * 1.3) + 3)]
                x = min(lines, key=lambda x: abs(p(r, x, v)[0] - .5))
                n_hit += r["a"] > x
            hits.append(n_hit / len(sub))
        out += f" | {v} {hits[0]:.3f}/{hits[1]:.3f}"
    print(out)
