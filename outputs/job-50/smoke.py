"""Job 50 live smoke test: build projection sheets with the new code. Records nothing. Run from bets/."""
import sys

sys.path.insert(0, ".")
from betmodel import engine  # noqa: E402

for league in ("nba", "nfl"):
    res = engine.run(league, None, None, None, True, 0, 4, True)
    s = res["sheet"]
    print(league, "games", len(res["games"]), "sheet rows", len(s), res["warnings"][:3])
    pick = [r for r in s if r["stat"] in ("points", "rush_yds", "rec_yds")][:4]
    for r in pick:
        print("  ", r["player"], r["stat"], round(r["proj"], 1), "fair", r["fair"], r["cal_scale"], r["cal_sd"])
