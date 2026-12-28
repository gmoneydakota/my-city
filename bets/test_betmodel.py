#!/usr/bin/env python3
"""Offline tests for the odds math, distributions, ratings fit and Underdog entries.

    python3 test_betmodel.py
"""
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from betmodel import common, engine, learn, oddsapi, props, ratings  # noqa: E402


class OddsMath(unittest.TestCase):
    def test_conversions(self):
        self.assertAlmostEqual(common.american_to_decimal(-110), 1.9090909, 6)
        self.assertAlmostEqual(common.american_to_decimal(150), 2.5)
        self.assertEqual(common.decimal_to_american(2.5), 150)
        self.assertEqual(common.decimal_to_american(1.5), -200)
        self.assertEqual(common.parse_american("+142"), 142)
        self.assertEqual(common.parse_american("EVEN"), 100)
        self.assertIsNone(common.parse_american("OFF"))
        self.assertIsNone(common.parse_american(None))

    def test_devig(self):
        a, b = common.devig_two_way(-110, -110)
        self.assertAlmostEqual(a, 0.5, 6)
        a, b = common.devig_two_way(-300, 240)
        self.assertAlmostEqual(a + b, 1, 9)
        self.assertGreater(a, 0.72)
        # power method gives the favourite a bit more than proportional normalisation
        pa, pb = common.implied_prob(-300), common.implied_prob(240)
        self.assertGreater(a, pa / (pa + pb))

    def test_ev_kelly(self):
        self.assertAlmostEqual(common.expected_value(0.5, 100), 0.0)
        self.assertGreater(common.expected_value(0.55, -110), 0)
        self.assertEqual(common.kelly_fraction(0.4, -110), 0.0)
        self.assertLessEqual(common.kelly_fraction(0.9, 100), 0.02)


class Distributions(unittest.TestCase):
    def test_normal_half_line(self):
        o, u, p = common.prob_over_under(20.5, 20.5, 5, discrete=False)
        self.assertAlmostEqual(o, 0.5, 6)
        self.assertEqual(p, 0.0)

    def test_integer_line_push(self):
        o, u, p = common.prob_over_under(3, 3.0, 1.8, discrete=True)
        self.assertGreater(p, 0.1)
        self.assertAlmostEqual(o + u + p, 1, 6)

    def test_negbin_mean(self):
        pmf = common.negbin_pmf_list(2.5, 4.0, 80)
        self.assertAlmostEqual(sum(pmf), 1, 6)
        self.assertAlmostEqual(sum(k * x for k, x in enumerate(pmf)), 2.5, 3)

    def test_model_shrink(self):
        proj = {"mean": 30, "sd": 5, "discrete": False}
        o, u, _ = props.model_probs(proj, 20.5)
        raw = common.prob_over_under(20.5, 30, 5, False)[0]
        self.assertLess(o, raw)
        self.assertGreater(o, 0.5)


class Ratings(unittest.TestCase):
    def test_recovers_strength(self):
        t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
        strength = {"A": 6, "B": 0, "C": -6}
        games, i = [], 0
        for rnd in range(30):
            for h, a in [("A", "B"), ("B", "C"), ("C", "A"), ("B", "A"), ("C", "B"), ("A", "C")]:
                i += 1
                games.append({"event_id": str(i), "date": t0 + timedelta(days=i), "home": h, "away": a,
                              "home_score": 110 + strength[h] + 1.5, "away_score": 110 + strength[a] - 1.5,
                              "final": True, "neutral": False})
        asof = games[-1]["date"] + timedelta(days=2)
        m = ratings.TeamModel("nba").fit(games, asof)
        p = m.predict("A", "C", asof)  # true margin: 12 + 3 home edge, minus ridge shrinkage
        self.assertAlmostEqual(m.hca, 3.0, 0)
        self.assertGreater(p["margin"], 10)
        self.assertGreater(p["p_home"], 0.75)


class Underdog(unittest.TestCase):
    def test_breakeven(self):
        self.assertAlmostEqual(engine.ud_breakeven(2), 0.57735, 4)
        self.assertAlmostEqual(engine.ud_breakeven(3), 0.55032, 4)

    def test_entries_respect_breakeven_and_correlation(self):
        legs = [dict(athlete_id=str(k), stat="points", event_id="g1" if k < 3 else f"g{k}", p=0.6, value=0.6,
                     player=f"P{k}", side="over", line=10.5) for k in range(6)]
        ents = engine.best_entries(legs)
        self.assertTrue(ents)
        for e in ents:
            self.assertGreater(e["ev"], 0)
            games = [l["event_id"] for l in e["legs"]]
            self.assertLessEqual(max(games.count(g) for g in games), 2)
        self.assertEqual(engine.best_entries([dict(legs[0], value=0.52, p=0.52)]), [])


class Stats(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(props.canon_stat("nba", "Pts+Rebs+Asts"), "pra")
        self.assertEqual(props.canon_stat("nfl", "Receiving Yards"), "rec_yds")
        self.assertIsNone(props.canon_stat("nba", "fantasy points"))


class OddsBudget(unittest.TestCase):
    """Heavy days (Sunday NFL) get a bigger share of the monthly credits; a game is only paid for once."""

    def setUp(self):
        import tempfile
        from pathlib import Path
        self.tmp = Path(tempfile.mkdtemp())
        self._old = (oddsapi.USAGE, oddsapi.QUOTES)
        oddsapi.USAGE, oddsapi.QUOTES = self.tmp / "usage.json", self.tmp / "quotes"

    def tearDown(self):
        oddsapi.USAGE, oddsapi.QUOTES = self._old

    def test_sunday_gets_more_than_a_weekday(self):
        sun = oddsapi.allowance(datetime(2026, 11, 1, 15, tzinfo=timezone.utc))   # Sunday
        mon = oddsapi.allowance(datetime(2026, 11, 2, 15, tzinfo=timezone.utc))   # Monday
        self.assertGreaterEqual(sun, 45)      # ~9 games at 5 credits
        self.assertLessEqual(mon, 12)
        self.assertGreater(sun, 4 * mon)

    def test_never_over_month_or_day_cap(self):
        for d in range(1, 31):
            self.assertLessEqual(oddsapi.allowance(datetime(2026, 11, d, 15, tzinfo=timezone.utc)), oddsapi.DAY_CAP)
        oddsapi.spend(480)
        self.assertEqual(oddsapi.allowance(), 0)

    def test_spent_today_reduces_allowance(self):
        now = datetime.now(timezone.utc)
        before = oddsapi.allowance(now)
        oddsapi.spend(10)
        self.assertLessEqual(oddsapi.allowance(now), max(0, before - 9))

    def test_event_cache(self):
        self.assertIsNone(oddsapi.cached_event("nfl", "g1"))
        oddsapi.store_event("nfl", "g1", [{"player": "A", "stat": "pass_yds", "line": 250.5, "side": "over"}])
        self.assertEqual(len(oddsapi.cached_event("nfl", "g1")), 1)
        self.assertIsNone(oddsapi.cached_event("nfl", "g1", max_age_hours=-1))   # too old
        self.assertIsNone(oddsapi.cached_event("nba", "g1"))                      # per league


class Calibration(unittest.TestCase):
    """Job 50: the learner must fit on un-scaled projections, or it only corrects about half of a bias."""

    def setUp(self):
        self._old = learn._cache

    def tearDown(self):
        learn._cache = self._old

    def test_refit_does_not_compound(self):
        scale, sd_scale = 1.0, 1.0
        for _ in range(5):  # daily refits on rows logged with yesterday's scale; truth is mean x0.90, sd x1.40
            learn._cache = {"calibration": {"nba:points": {"scale": scale, "sd_scale": sd_scale}}}
            used = learn.adjust("nba", "points", {"mean": 20.0, "sd": 5.0})
            rows = [learn._uncalibrated({"league": "nba", "stat": "points", "proj": used["mean"], "sd": used["sd"],
                                         "actual": 18.0 + d, "cal_scale": used["cal_scale"], "cal_sd": used["cal_sd"]})
                    for d in (-7.0, 7.0)] * 4000
            fit = learn._fit_calibration(rows)
            scale, sd_scale = fit["scale"], fit["sd_scale"]
            self.assertAlmostEqual(scale, 0.90, 2)
            self.assertAlmostEqual(sd_scale, 1.40, 1)

    def test_old_rows_use_frozen_scale(self):
        scale, sd_scale = learn.LEGACY_CAL["nfl:rush_yds"]
        p, s, a = learn._uncalibrated({"league": "nfl", "stat": "rush_yds", "proj": "40", "sd": "20",
                                       "actual": "33", "cal_scale": "", "cal_sd": ""})
        self.assertAlmostEqual(p, 40 / scale)
        self.assertAlmostEqual(s, 20 / sd_scale)
        self.assertEqual(a, 33)

    def test_no_calibration_is_stamped_as_one(self):
        learn._cache = {}
        out = learn.adjust("nba", "points", {"mean": 20.0, "sd": 5.0})
        self.assertEqual((out["mean"], out["cal_scale"], out["cal_sd"]), (20.0, 1.0, 1.0))

    def test_record_saves_the_stamp(self):
        import tempfile
        from pathlib import Path
        tmp = Path(tempfile.mkdtemp())
        old = (learn.SHADOW, learn.PROJ)
        learn.SHADOW, learn.PROJ = tmp / "s.csv", tmp / "p.csv"
        try:
            row = dict(event_id="e", athlete_id="1", player="P", stat="points", proj=20.0, sd=5.0,
                       start=datetime.now(timezone.utc), cal_scale=0.95, cal_sd=1.1)
            learn.record({"league": "nba", "game_bets": [], "prop_bets": [], "sheet": [row]})
            saved = learn._read(learn.PROJ, learn.PROJ_FIELDS)[0]
            self.assertEqual((saved["cal_scale"], saved["cal_sd"]), ("0.9500", "1.1000"))
        finally:
            learn.SHADOW, learn.PROJ = old


class SkewedYardage(unittest.TestCase):
    def test_gamma_cdf(self):
        # shape 1 (mean == sd) is the exponential distribution; the points hit both halves of the algorithm
        for x in (0.5, 5.0, 25.0):
            self.assertAlmostEqual(common.gamma_cdf(x, 10, 10), 1 - 2.718281828459045 ** (-x / 10), 9)
        self.assertEqual(common.gamma_cdf(0, 10, 10), 0.0)
        self.assertGreater(common.gamma_cdf(40, 40, 25), 0.55)  # median below the mean

    def test_only_nfl_yardage_is_skewed(self):
        rows = [{"rushingYards": v, "passingYards": v, "points": v, "minutes": 30} for v in (20, 90, 35, 60, 15, 80)]
        self.assertEqual(props.project("nfl", rows, "rush_yds")["skew"], props.SKEW_MIX)
        self.assertEqual(props.project("nfl", rows, "pass_yds")["skew"], 0.0)
        self.assertEqual(props.project("nba", rows, "points")["skew"], 0.0)

    def test_skew_lowers_over_and_fair_line(self):
        plain = {"mean": 45.0, "sd": 35.0, "discrete": False}
        skewed = dict(plain, skew=props.SKEW_MIX)
        self.assertLess(props.model_probs(skewed, 45.5)[0], props.model_probs(plain, 45.5)[0])
        self.assertLess(props.fair_line(skewed), props.fair_line(plain))
        o, u, push = props.raw_probs(skewed, 45.0)  # integer line: the three outcomes still add to 1
        self.assertAlmostEqual(o + u + push, 1, 9)


class UnderdogAnchor(unittest.TestCase):
    """Job 50: a pick'em leg with no sportsbook price must not be the model on its own."""

    def legs(self, extra_quotes=()):
        class Book:
            def find(self, name):
                return {"id": "1", "name": name, "team_id": "H"}

            def prefetch(self, ids):
                pass

            def log(self, athlete_id):
                return [{"points": v, "minutes": 30} for v in (30, 31, 29, 32, 28, 30)]

        class Model:
            def team_baseline(self, team_id):
                return 0

        game = {"home": "H", "away": "A", "home_abbr": "HHH", "away_abbr": "AAA", "name": "A @ H",
                "event_id": "e", "date": datetime.now(timezone.utc)}
        quotes = [{"player": "P", "stat": "points", "line": 20.5, "side": s, "price": None, "book": "underdog",
                   "mult": 1.0} for s in ("over", "under")] + list(extra_quotes)
        old, learn._cache = learn._cache, {"prop_weight": 0.05}
        try:
            return {l["side"]: l for l in engine.prop_bets("nba", [game], Model(), Book(), quotes, {})[1]}
        finally:
            learn._cache = old

    def test_unanchored_leg_stays_near_even(self):
        over = self.legs()["over"]  # player averages 30, line 20.5: model alone would say ~85%
        self.assertGreater(over["p"], 0.5)
        self.assertLess(over["p"], engine.ud_breakeven(3))
        self.assertIn("no sportsbook price", over["notes"])

    def test_sportsbook_price_still_anchors(self):
        book = [{"player": "P", "stat": "points", "line": 20.5, "side": s, "price": pr, "book": "draftkings"}
                for s, pr in (("over", -200), ("under", 160))]
        over = self.legs(book)["over"]
        self.assertGreater(over["p"], 0.6)
        self.assertNotIn("no sportsbook price", over["notes"])

    def test_prior_follows_payout(self):
        self.assertEqual(engine.dfs_prior(1.0), 0.5)
        self.assertAlmostEqual(engine.dfs_prior(1.25), 0.4)
        self.assertEqual(engine.dfs_prior(0.5), 0.75)

    def test_board_shows_market_prob_of_the_side(self):
        from betmodel import board
        leg = dict(p=0.55, value=0.55, mult=1.0, game="g", start=datetime.now(timezone.utc), player="P",
                   side="under", line=20.5, stat="points", p_market_over=0.4, proj=20.0)
        res = {"league": "nba", "game_bets": [], "prop_bets": [], "ud_legs": [leg], "entries": [], "sheet": [],
               "warnings": []}
        row = board.build([(res, {"game": [], "prop": []})], 500.0, engine.ud_breakeven(3))["bets"][0]
        self.assertAlmostEqual(row["market_prob"], 0.6)


class AvailabilityTests(unittest.TestCase):
    TEAM = ["g10", "g9", "g8", "g7", "g6", "g5", "g4", "g3", "g2", "g1"]  # newest first

    def rows(self, ids):
        return [{"event_id": i} for i in ids]

    def test_back_today_after_layoff(self):
        from betmodel import availability as a
        st = a.player_status(self.rows(["g6", "g5", "g4", "g3", "g2", "g1"]), self.TEAM, "nba")  # missed g7-g10
        self.assertEqual(st["missed_now"], 4)
        self.assertTrue(st["returning"])
        self.assertGreater(a.return_haircut("nba", st), 0.05)

    def test_one_game_back_fades(self):
        from betmodel import availability as a
        st = a.player_status(self.rows(["g10", "g5", "g4", "g3", "g2", "g1"]), self.TEAM, "nba")  # missed g6-g9
        self.assertEqual((st["missed_now"], st["since_return"], st["last_gap"]), (0, 1, 4))
        first = a.return_haircut("nba", {"missed_now": 4, "since_return": None, "last_gap": 4})
        self.assertLess(a.return_haircut("nba", st), first)

    def test_healthy_and_short_absence_not_returning(self):
        from betmodel import availability as a
        full = a.player_status(self.rows(self.TEAM), self.TEAM, "nba")
        rest = a.player_status(self.rows([g for g in self.TEAM if g not in ("g8", "g7")]), self.TEAM, "nba")
        self.assertFalse(full["returning"])
        self.assertFalse(rest["returning"])  # 2-game absence, back more than 3 games ago

    def test_traded_player_not_a_return(self):
        from betmodel import availability as a
        st = a.player_status(self.rows(["g10", "g9"]), self.TEAM, "nba")
        self.assertFalse(st["returning"])

    def test_adjust_projection(self):
        from betmodel import availability as a
        proj = {"mean": 20.0, "sd": 6.0}
        out = a.adjust_projection("nba", proj, {"returning": True, "missed_now": 6, "since_return": None, "last_gap": 6})
        self.assertLess(out["mean"], 20.0)
        self.assertGreater(out["sd"], 6.0 * 0.9)
        self.assertIn("returning", out["avail_note"])
        self.assertEqual(proj["mean"], 20.0)  # input untouched


if __name__ == "__main__":
    unittest.main(verbosity=1)
