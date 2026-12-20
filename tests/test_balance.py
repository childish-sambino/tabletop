import unittest

from tabletop.balance import sweep, wilson


class BalanceTests(unittest.TestCase):
    def test_wilson_interval(self):
        lo, hi = wilson(50, 100)
        self.assertAlmostEqual(lo, 0.404, places=3)
        self.assertAlmostEqual(hi, 0.596, places=3)

    def test_a_small_sweep_fills_every_cell_and_metric(self):
        report, r = sweep("lights-out", ["heuristic", "heuristic"], n=40, seed=3, jobs=1)
        self.assertEqual(len(r["matchups"]), 2)
        for m in r["matchups"]:
            self.assertEqual(m["n"], 40)
            self.assertEqual(m["verdict"], "LOW-N")
        for opt in ("track=silverstone", "track=melbourne"):
            means = r["options"][opt]["means"]
            for k in ("pole_won", "lead_changes", "comeback", "final_margin", "close_finish", "penalties", "overtakes", "defends"):
                self.assertIn(k, means)
        self.assertEqual(len(r["play_rates"]), 10)
        self.assertIn("Verdict:", report)

    def test_mixed_bots_rotate_seats_and_bots(self):
        _, r = sweep("lights-out", ["heuristic", "random"], n=40, seed=3, jobs=1, only="silverstone")
        self.assertEqual(r["matchups"][0]["n"], 40)
        self.assertEqual(sum(b["wins"] for b in r["bots"]), 40)
        self.assertEqual(r["seats"][0]["wins"] + r["seats"][1]["wins"], 40)


if __name__ == "__main__":
    unittest.main()
