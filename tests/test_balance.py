import unittest

from tabletop.balance import DEFAULTS, _band_verdict, _strength, analyze, sweep, wilson
from tabletop.core import load_js_data


class BalanceTests(unittest.TestCase):
    def test_wilson_interval(self):
        lo, hi = wilson(50, 100)
        self.assertAlmostEqual(lo, 0.404, places=3)
        self.assertAlmostEqual(hi, 0.596, places=3)

    def test_a_seat_or_side_fails_only_when_the_interval_clears_the_band(self):
        lo, hi = 0.48, 0.52
        th = DEFAULTS
        self.assertEqual(_band_verdict(1000, 2000, lo, hi, th), "PASS")
        self.assertEqual(_band_verdict(940, 2000, lo, hi, th), "WARN", "47% of 2000 is inside the noise of a fair game")
        self.assertEqual(_band_verdict(235, 500, lo, hi, th), "WARN", "too few games to fail")
        self.assertEqual(_band_verdict(4400, 10000, lo, hi, th), "FAIL", "44% of 10000 is a real seat edge")

    def test_the_skill_check_follows_bot_strength_not_the_order_given(self):
        self.assertLess(_strength("random"), _strength("heuristic"))
        self.assertLess(_strength("heuristic"), _strength("mc8"))
        self.assertLess(_strength("mc4"), _strength("mc8"))
        for bots in (["mc8", "heuristic"], ["heuristic", "mc8"]):
            cells = {"k": {"games": 100, "wins": {"a": 50, "b": 50}, "seat_wins": [50, 50], "bot_wins": [60, 40] if bots[0] == "mc8" else [40, 60],
                           "metrics": {}}}
            r = analyze(None, None, [{"key": "k", "sides": ["a", "b"], "options": {}}], cells, bots, DEFAULTS)
            self.assertEqual(r["skill"]["bot"], "mc8")
            self.assertAlmostEqual(r["skill"]["rate"], 0.6)

    def test_a_small_sweep_fills_every_cell_and_metric(self):
        report, r = sweep("lights-out", ["heuristic", "heuristic"], n=40, seed=3, jobs=1, only="norris vs piastri")
        tracks = [t["id"] for t in load_js_data("games/lights-out/cards.js")["tracks"]]
        self.assertEqual(len(r["matchups"]), len(tracks))
        for m in r["matchups"]:
            self.assertEqual(m["n"], 40)
            self.assertEqual(m["verdict"], "LOW-N")
        for t in tracks:
            means = r["options"][f"track={t}"]["means"]
            for k in ("pole_won", "lead_changes", "comeback", "final_margin", "close_finish", "penalties", "overtakes", "defends"):
                self.assertIn(k, means)
        self.assertEqual(len(r["play_rates"]), 10)
        self.assertIn("Verdict:", report)

    def test_mixed_bots_rotate_seats_and_bots(self):
        _, r = sweep("lights-out", ["heuristic", "random"], n=40, seed=3, jobs=1, only="norris vs piastri @ silverstone")
        self.assertEqual(r["matchups"][0]["n"], 40)
        self.assertEqual(sum(b["wins"] for b in r["bots"]), 40)
        self.assertEqual(r["seats"][0]["wins"] + r["seats"][1]["wins"], 40)


if __name__ == "__main__":
    unittest.main()
