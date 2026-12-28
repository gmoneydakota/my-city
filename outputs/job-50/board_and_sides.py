"""Job 50: summary of the latest board and the over/under gap (read-only). Run from bets/."""
import csv
import json


def walk(x, path, out):
    if isinstance(x, dict):
        for k, v in x.items():
            walk(v, f"{path}.{k}", out)
    elif isinstance(x, list):
        out.append((path, len(x), x[:1]))


b = json.load(open("board/latest.json"))
print({k: v for k, v in b.items() if not isinstance(v, (dict, list))})
out = []
walk(b, "", out)
for path, n, first in out[:14]:
    print(path, n, json.dumps(first)[:260])

rows = [r for r in csv.DictReader(open("history/shadow_bets.csv"))
        if r["kind"] == "Prop" and r["result"] in ("W", "L") and r["stat"] != "anytime_td" and r["p_market"]]
for lab, lo, hi in (("Nov", "2026-11-01", "2026-12-01"), ("Dec", "2026-12-01", "2027-01-01"),
                    ("last14", "2026-12-14", "2027-01-01")):
    s = [r for r in rows if lo <= r["date"] < hi and r["side"] == "over"]
    w = sum(r["result"] == "W" for r in s) / len(s)
    p = sum(float(r["p_market"]) for r in s) / len(s)
    print(f"over {lab}: n {len(s)} won {w:.3f} implied {p:.3f} gap {100 * (p - w):+.1f} pts "
          f"se {100 * (w * (1 - w) / len(s)) ** .5:.1f}")
