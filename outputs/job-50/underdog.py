"""Job 50: how many Underdog legs on the board have no market anchor (read-only). Run from bets/."""
import json
import statistics

legs = [b for b in json.load(open("board/latest.json"))["bets"] if b["kind"] == "Underdog"]
for lab, s in (("anchored", [b for b in legs if b["market_prob"] is not None]),
               ("no market", [b for b in legs if b["market_prob"] is None])):
    if s:
        print(lab, len(s), "median prob", statistics.median(b["prob"] for b in s), "max", max(b["prob"] for b in s),
              "best tier", sum(b["tier"] == "best" for b in s), "lower", sum(" Lower " in b["selection"] for b in s))
