import unittest

from lo import GAME, RULES, act, enter_main, make, texts


def tok(s):
    return s["leader"], s["lead"]


class TokenTests(unittest.TestCase):
    def test_chaser_pull_stops_on_leaders_1_undercut_included(self):
        s = make(sides=("piastri", "norris"), leader=1, lead=2)
        s["players"][0]["battery"] = 4
        s["turn"]["pitted"] = True
        enter_main(s)
        act(s, "move Undercut")
        self.assertEqual(tok(s), (1, 1))

    def test_leader_pull_caps_at_6(self):
        s = make(leader=0, lead=5)
        s["players"][0].update(tire="soft", battery=4)
        enter_main(s)
        act(s, "move Boost")
        self.assertEqual(tok(s), (0, 6))

    def test_leader_pitting_loses_lead_across_the_middle(self):
        s = make(leader=0, lead=2)
        act(s, "pit for Hard")
        self.assertEqual(tok(s), (1, 3))

    def test_pit_when_trailing_is_capped(self):
        s = make(leader=1, lead=6)
        self.assertEqual(s["players"][0]["tire"], "medium")
        v = GAME.view(s, 0)
        self.assertEqual(v["pit_steps"], 0)
        act(s, "pit for Hard")
        self.assertEqual(tok(s), (1, 6))
        s = make(leader=1, lead=5)
        act(s, "pit for Hard")
        self.assertEqual(tok(s), (1, 6))

    def test_two_tire_penalty_flips_a_lead_of_3(self):
        s = make(leader=0, lead=3, lap=8)
        s["players"][0]["compounds"] = ["medium"]
        s["players"][1]["compounds"] = ["soft", "hard"]
        GAME._lap_end(s)
        self.assertEqual(s["phase"], "over")
        self.assertEqual(tok(s), (1, 2))
        self.assertEqual(s["winner"], 1)

    def test_two_tire_penalty_skipped_after_rain_and_cancels_when_both_break_it(self):
        s = make(leader=0, lead=3, lap=8)
        s["rained"] = True
        s["players"][0]["compounds"] = ["medium"]
        s["players"][1]["compounds"] = ["soft", "hard"]
        GAME._lap_end(s)
        self.assertEqual(tok(s), (0, 3))
        self.assertEqual(s["stats"]["penalties"], 0)
        s = make(leader=0, lead=3, lap=8)
        GAME._lap_end(s)  # both ran one compound
        self.assertEqual(tok(s), (0, 3))
        self.assertEqual(s["stats"]["penalties"], 2)


class MoveTests(unittest.TestCase):
    def test_overtake_needs_range(self):
        s = make(leader=1, lead=3)
        s["players"][0]["battery"] = 4
        enter_main(s)
        self.assertIn("move Late Lunge", texts(s))
        s["lead"] = 4
        self.assertNotIn("move Late Lunge", texts(s))

    def test_defend_refunds_the_attacker_and_uses_the_move(self):
        s = make(leader=1, lead=2)
        s["players"][0]["battery"] = 4
        s["players"][0]["hand"] = ["overtake_mode"]
        s["players"][1].update(hand=["defend"], battery=3)
        s["rng"]["forced"] = [1]
        enter_main(s)
        act(s, "move Late Lunge")
        self.assertEqual(s["phase"], "defend")
        self.assertEqual(GAME.to_act(s), 1)
        act(s, "defend")
        self.assertEqual(s["players"][0]["battery"], 4)
        self.assertEqual(s["rng"]["forced"], [1], "no lock-up roll after a Defend")
        self.assertEqual(s["players"][0]["wear"], 0)
        self.assertTrue(s["turn"]["move_used"])
        self.assertEqual(s["players"][1]["battery"], 1)
        self.assertEqual(s["pw_discard"], ["defend"])
        self.assertEqual(s["players"][1]["hand"], [])
        self.assertEqual(s["turn"]["cards_played"], 0)
        self.assertEqual(tok(s), (1, 2))
        self.assertFalse([t for t in texts(s) if t.startswith("move")])

    def test_defend_is_only_offered_with_the_card_and_2_battery(self):
        s = make(leader=1, lead=2)
        s["players"][0]["battery"] = 4
        s["players"][0]["hand"] = ["overtake_mode"]
        s["players"][1].update(hand=["defend"], battery=1)
        enter_main(s)
        act(s, "move Late Lunge")
        self.assertEqual(s["phase"], "main")
        self.assertEqual(tok(s), (0, 1))

    def test_undefended_late_lunge_roll_of_1_costs_2_wear(self):
        s = make(leader=1, lead=2)
        s["players"][0].update(battery=4, hand=["overtake_mode"])
        s["rng"]["forced"] = [1]
        enter_main(s)
        act(s, "move Late Lunge")
        self.assertEqual(s["players"][0]["wear"], 2)
        self.assertEqual(tok(s), (0, 1))
        self.assertEqual(s["players"][0]["battery"], 1)

    def test_the_other_seat_still_goes_second_after_the_leader_pits_away_the_lead(self):
        s = make(leader=0, lead=2, seat=0)
        act(s, "pit for Hard")
        self.assertEqual(s["leader"], 1)
        act(s, "end turn")
        self.assertEqual(s["turn"]["seat"], 1)
        self.assertEqual(s["phase"], "pit")

    def test_chasers_last_turn_overtake_wins_on_the_last_lap(self):
        s = make(leader=0, lead=2, lap=8)
        for p in s["players"]:
            p["compounds"] = ["medium", "hard"]
        s["players"][1]["battery"] = 4
        act(s, "stay out")
        act(s, "end turn")
        self.assertEqual(s["turn"]["seat"], 1)
        act(s, "stay out")
        act(s, "move Switchback")
        act(s, "end turn")
        self.assertEqual(s["phase"], "over")
        self.assertEqual(s["winner"], 1)

    def test_lift_and_coast_blocks_the_move_and_is_not_offered_after_one(self):
        s = make()
        s["players"][0].update(hand=["lift_and_coast", "overtake_mode"], battery=1, wear=2)
        enter_main(s)
        act(s, "play Lift and Coast")
        self.assertEqual((s["players"][0]["battery"], s["players"][0]["wear"]), (3, 1))
        self.assertFalse([t for t in texts(s) if t.startswith("move")])
        s = make()
        s["players"][0].update(hand=["lift_and_coast"], battery=2)
        enter_main(s)
        act(s, "move Boost")
        self.assertNotIn("play Lift and Coast", texts(s))

    def test_soft_boost_pulls_2_and_backmarkers_trims_the_leader(self):
        s = make(leader=0, lead=1)
        s["players"][0].update(tire="soft", battery=4)
        enter_main(s)
        act(s, "move Boost")
        self.assertEqual(s["lead"], 3)
        s = make(leader=0, lead=1)
        s["players"][0].update(tire="soft", battery=4)
        s["lap_effects"] = ["backmarkers"]
        enter_main(s)
        act(s, "move Boost")
        self.assertEqual(s["lead"], 2)
        s = make(leader=1, lead=4)  # the chaser keeps the full Pull
        s["players"][0].update(tire="soft", battery=4)
        s["lap_effects"] = ["backmarkers"]
        enter_main(s)
        act(s, "move Boost")
        self.assertEqual(s["lead"], 2)

    def test_hand_limit_only_applies_at_the_end_of_the_turn(self):
        s = make()
        s["players"][0]["hand"] = ["defend", "fastest_lap", "tire_management", "race_engineer",
                                   "perfect_start", "late_braking", "overtake_mode"]
        enter_main(s)
        self.assertIn("end turn", texts(s))
        act(s, "end turn")
        self.assertEqual(s["phase"], "discard")
        act(s, "discard Defend")
        self.assertEqual(s["phase"], "discard")
        act(s, "discard Overtake Mode")
        self.assertEqual(s["phase"], "pit")
        self.assertEqual(s["turn"]["seat"], 1)

    def test_fast_pit_stop_counts_toward_the_three_cards(self):
        s = make(leader=0, lead=2)
        s["players"][0]["hand"] = ["fast_pit_stop", "tire_management", "tire_management", "tire_management"]
        s["pw"].insert(0, "defend")
        act(s, "pit for Hard with Fast Pit Stop")
        self.assertEqual(s["turn"]["cards_played"], 1)
        act(s, "draw 1")
        act(s, "play Tire Management")
        act(s, "play Tire Management")
        self.assertNotIn("play Tire Management", texts(s))

    def test_strong_start_and_late_lunge_costs(self):
        s = GAME.setup({"track": "silverstone"}, ["norris", "piastri"], 1)
        self.assertEqual([p["battery"] for p in s["players"]], [2, 1])
        s = GAME.setup({"track": "melbourne"}, ["norris", "piastri"], 1)
        self.assertEqual([p["battery"] for p in s["players"]], [1, 2])
        s = make()
        self.assertEqual(GAME.move_cost(s, 0, "late_lunge"), 3)
        s["wet"] = True
        self.assertEqual(GAME.move_cost(s, 0, "late_lunge"), 4)
        s["turn"]["late_braking"] = True
        self.assertEqual(GAME.move_cost(s, 0, "late_lunge"), 3)


class RaceControlTests(unittest.TestCase):
    def flip(self, s, *ids):
        s["rc"][0:0] = list(ids)
        GAME._start_lap(s)

    def test_safety_car_caps_the_lead_and_cheapens_the_pit(self):
        s = make(leader=0, lead=5)
        s["players"][0]["hand"] = ["fast_pit_stop"]
        self.flip(s, "safety_car")
        self.assertEqual(tok(s), (0, 3))
        self.assertEqual(GAME.pit_cost(s, False), 1)
        self.assertFalse([t for t in texts(s) if "Fast Pit Stop" in t])
        s = make(leader=0, lead=2)
        self.flip(s, "safety_car")
        self.assertEqual(tok(s), (0, 2))

    def test_vsc_removes_pulls_and_overtakes_and_discounts_the_pit(self):
        s = make(leader=1, lead=1)
        s["lap_effects"] = ["vsc"]
        s["players"][0].update(hand=["fastest_lap", "perfect_start", "tire_management"], battery=4)
        enter_main(s)
        legal = texts(s)
        for banned in ("move Boost", "move Purple Sector", "move Late Lunge", "play Fastest Lap", "play Perfect Start"):
            self.assertNotIn(banned, legal)
        self.assertIn("play Tire Management", legal)
        self.assertEqual(GAME.pit_cost(s, False), 2)
        s["track"] = "melbourne"
        self.assertEqual(GAME.pit_cost(s, False), 1)

    def test_wrong_tire_adds_2_wear_and_a_worn_tire_forces_a_pit(self):
        s = make()
        s["wet"] = True
        s["players"][0]["wear"] = 3
        enter_main(s)
        act(s, "end turn")
        self.assertEqual(s["players"][0]["wear"], 5)
        self.assertTrue(s["players"][0]["worn"])
        act(s, "stay out")  # the other seat's turn
        act(s, "end turn")
        self.assertEqual(s["lap"], 4)
        self.assertNotIn("stay out", texts(s))
        s = make(tires=("inter", "medium"))
        enter_main(s)
        act(s, "end turn")
        self.assertEqual(s["players"][0]["wear"], 2)

    def test_lock_up_cancels_equal_penalties_and_ice_cold_keeps_the_higher_roll(self):
        s = make(leader=0, lead=3)
        s["rng"]["forced"] = [1, 1, 1]  # Norris 1, then Piastri's two dice
        self.flip(s, "lock_up")
        self.assertEqual(tok(s), (0, 3), "equal penalties cancel")
        self.assertEqual([p["wear"] for p in s["players"]], [1, 1], "wear still applies")
        s = make(leader=0, lead=3)
        s["rng"]["forced"] = [1, 1, 5]  # Piastri keeps the 5
        self.flip(s, "lock_up")
        self.assertEqual(tok(s), (0, 2), "only Norris locked up")
        self.assertEqual([p["wear"] for p in s["players"]], [1, 0])

    def test_red_flag_gives_free_tires_and_the_compound_counts(self):
        s = make(leader=0, lead=5)
        for p in s["players"]:
            p["wear"] = 3
        self.flip(s, "red_flag")
        self.assertEqual(tok(s), (0, 3))
        self.assertEqual([p["wear"] for p in s["players"]], [0, 0])
        self.assertEqual(s["phase"], "red_flag_tire")
        self.assertEqual(GAME.to_act(s), 0)
        act(s, "fit Hard")
        self.assertEqual(GAME.to_act(s), 1)
        act(s, "fit Intermediate")
        self.assertEqual(tok(s), (0, 3), "no token cost")
        self.assertEqual(s["players"][0]["compounds"], ["medium", "hard"])
        self.assertEqual(s["players"][1]["compounds"], ["medium"])
        self.assertEqual(s["phase"], "pit")

    def test_debris_puncture_forces_a_pit(self):
        s = make(leader=0, lead=3)
        s["rng"]["forced"] = [1, 6]
        self.flip(s, "debris")
        self.assertTrue(s["players"][0]["punctured"])
        self.assertFalse(s["players"][1]["punctured"])
        self.assertNotIn("stay out", texts(s))
        act(s, "pit for Hard")
        self.assertFalse(s["players"][0]["punctured"])


if __name__ == "__main__":
    unittest.main()
