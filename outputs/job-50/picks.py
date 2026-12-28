"""Job 50: the card's own graded picks (read-only). Run from bets/."""
import csv
from collections import defaultdict

rows = [r for r in csv.DictReader(open("history/picks.csv")) if r["result"] in ("W", "L")]
for title, key in (("month", lambda r: r["logged_at"][:7]),
                   ("month+league+kind", lambda r: f"{r['logged_at'][:7]} {r['league']} {r['kind']}")):
    g = defaultdict(list)
    for r in rows:
        g[key(r)].append(r)
    print(title)
    for k, v in sorted(g.items()):
        n = len(v)
        stake = sum(float(r["stake_units"] or 0) for r in v)
        profit = sum(float(r["profit_units"] or 0) for r in v)
        print(f"  {k:28s} n={n:4d} said {sum(float(r['p']) for r in v) / n:.3f} "
              f"won {sum(r['result'] == 'W' for r in v) / n:.3f} profit {profit:+.1f}u of {stake:.0f}u")
