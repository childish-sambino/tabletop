import contextlib
import copy
import io
import json
import random
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from lo import GAME, MOD, act, make, texts

from tabletop import referee
from tabletop.bots import make_bot
from tabletop.core import load_js_data, play_game, play_state

PW_TOTAL = sum(c.get("n", 1) for c in GAME.content["pitWall"])


def check_invariants(s):
    assert s["leader"] is None or 1 <= s["lead"] <= 6, s["lead"]
    for p in s["players"]:
        assert 0 <= p["battery"] <= 4, p["battery"]
        assert p["wear"] >= 0
    held = sum(len(p["hand"]) for p in s["players"])
    assert len(s["pw"]) + len(s["pw_discard"]) + held == PW_TOTAL
    rc_total = len(s["rc"]) + len(s["rc_out"])
    assert rc_total == 15, rc_total


class FuzzTests(unittest.TestCase):
    def test_random_games_keep_every_invariant(self):
        for seed in range(200):
            track = ("silverstone", "melbourne")[seed % 2]
            sides = ["norris", "piastri"] if seed % 4 < 2 else ["piastri", "norris"]
            rng = random.Random(seed)
            s = GAME.setup({"track": track}, sides, seed)
            steps = 0
            while GAME.to_act(s) is not None:
                legal = GAME.legal_actions(s)
                names = [GAME.action_text(s, a) for a in legal]
                self.assertEqual(len(names), len(set(names)), names)
                if seed < 40:
                    text = GAME.render_view(GAME.view(s, GAME.to_act(s), choices=True))
                    self.assertIn("Your choices now:", text)
                GAME.apply(s, rng.choice(legal))
                check_invariants(s)
                steps += 1
                self.assertLess(steps, 5000)
            self.assertEqual(s["lap"], s["laps"])
            self.assertIn(s["winner"], (0, 1))

    def test_heuristic_games_finish(self):
        for seed in range(50):
            bots = [make_bot(MOD, GAME, "heuristic", seed), make_bot(MOD, GAME, "heuristic", seed + 1)]
            s = play_game(GAME, {"track": ("silverstone", "melbourne")[seed % 2]}, ["norris", "piastri"], bots, seed)
            self.assertEqual(s["phase"], "over")
            self.assertEqual(s["lap"], s["laps"])


class HiddenInfoTests(unittest.TestCase):
    def test_view_hides_the_other_hand_and_the_deck(self):
        s = make()
        s["players"][0]["hand"] = ["fastest_lap"]
        s["players"][1]["hand"] = ["late_braking"]
        s["rc"] = ["red_flag", "debris", "vsc"] + s["rc"]
        s["rc_known"] = [0, 0]
        s["rc_current"] = None
        s["pw"] = ["lift_and_coast"] * 3
        deck = ("Red Flag", "red_flag", "Debris", "debris", "Virtual Safety Car", "vsc", "Lift and Coast", "lift_and_coast")  # names and ids
        for seat, other_hand in ((0, ("Late Braking", "late_braking")), (1, ("Fastest Lap", "fastest_lap"))):
            v = GAME.view(s, seat, choices=True)
            blob = GAME.render_view(v) + json.dumps({k: x for k, x in v.items() if k != "turn"})  # turn has a late_braking flag
            for h in deck + other_hand:
                self.assertNotIn(h, blob)
        mine = GAME.render_view(GAME.view(s, 0))
        self.assertIn("Fastest Lap", mine)
        self.assertEqual(GAME.view(s, 0)["opponent"]["hand_size"], 1)
        self.assertIn("Late Braking", GAME.render_view(GAME.view(s, 1)))

    def test_a_strategy_call_peek_is_private(self):
        s = make(logging=True)
        s["players"][0]["hand"] = ["strategy_call"]
        s["rc"] = ["red_flag", "debris", "vsc"] + s["rc"]
        s["rc_known"] = [0, 0]
        s["phase"] = "main"
        act(s, "play Strategy Call")
        mine = GAME.render_view(GAME.view(s, 0, choices=True))
        theirs = GAME.render_view(GAME.view(s, 1))
        for name in ("Red Flag", "Debris", "Virtual Safety Car"):
            self.assertIn(name, mine)
            self.assertNotIn(name, theirs)
        act(s, "order Debris, Red Flag, Virtual Safety Car")
        self.assertEqual(s["rc_known"], [3, 0])
        self.assertNotIn("Debris", GAME.render_view(GAME.view(s, 1)))
        self.assertIn("Debris", GAME.render_view(GAME.view(s, 0)))

    def test_a_declined_defend_looks_the_same_to_the_attacker_as_having_no_defend(self):
        def overtake(defender_hand):
            s = make(leader=1, lead=2, logging=True)
            s["players"][0].update(battery=4, hand=["overtake_mode"])
            s["players"][1].update(battery=3, hand=defender_hand)
            s["rng"]["forced"] = [3]
            s["phase"] = "main"
            act(s, "move Late Lunge")
            return s

        armed, bare = overtake(["defend"]), overtake(["fastest_lap"])
        self.assertEqual(armed["phase"], "defend")
        self.assertEqual(bare["phase"], "main")
        seen = GAME.render_view(GAME.view(armed, 0))
        self.assertNotIn("Defend", seen)
        self.assertNotIn("lets it go", seen)
        act(armed, "let it go")
        for seat_state in (armed, bare):
            self.assertEqual(GAME.view(seat_state, 0)["events"], GAME.view(bare, 0)["events"])
        self.assertEqual(GAME.render_view(GAME.view(armed, 0)), GAME.render_view(GAME.view(bare, 0)))
        self.assertIn("lets it go", " ".join(GAME.view(armed, 1)["events"]), "the defender still sees their own decision")

    def test_starting_tires_stay_secret_until_both_are_picked(self):
        s = GAME.setup({"track": "silverstone"}, ["norris", "piastri"], 3, logging=True)
        GAME.apply(s, {"type": "tire", "tire": "soft"})
        v = GAME.view(s, 1, choices=True)
        self.assertIsNone(v["players"][0]["tire"])
        self.assertEqual(v["players"][0]["compounds"], [])
        for i in range(20):
            d = GAME.determinize(s, 1, random.Random(i))
            self.assertIn(d["players"][0]["tire"], ("soft", "medium", "hard"))
            self.assertEqual(d["players"][0]["compounds"], [d["players"][0]["tire"]])
        self.assertTrue({GAME.determinize(s, 1, random.Random(i))["players"][0]["tire"] for i in range(20)} - {"soft"},
                        "a sample must not always keep the real tire")
        text = GAME.render_view(v)
        self.assertIn("tire not shown yet", text)
        self.assertNotIn("Lando starts on", text)


class DeterminizeTests(unittest.TestCase):
    def test_determinize_keeps_what_the_seat_knows_and_resamples_the_rest(self):
        s = make()
        s["players"][0]["hand"] = ["fastest_lap", "defend"]
        s["players"][1]["hand"] = ["late_braking", "overtake_mode", "race_engineer"]
        s["pw"] = ["tire_management", "strategy_call", "lift_and_coast", "perfect_start", "defend", "fast_pit_stop"]
        s["pw_discard"] = ["defend", "tire_management"]
        s["rc"] = ["safety_car", "rain", "green_flag", "debris", "slipstream", "red_flag"]
        s["rc_out"] = ["green_flag"]
        s["rc_known"] = [2, 0]
        hidden_before = sorted(s["players"][1]["hand"] + s["pw"])
        differs = False
        for i in range(30):
            d = GAME.determinize(s, 0, random.Random(i))
            self.assertEqual(d["players"][0]["hand"], s["players"][0]["hand"])
            self.assertEqual(d["pw_discard"], s["pw_discard"])
            self.assertEqual(d["rc_out"], s["rc_out"])
            self.assertEqual(d["rc"][:2], ["safety_car", "rain"])
            self.assertEqual(sorted(d["rc"]), sorted(s["rc"]))
            self.assertEqual(len(d["players"][1]["hand"]), 3)
            self.assertEqual(sorted(d["players"][1]["hand"] + d["pw"]), hidden_before)
            differs |= d["players"][1]["hand"] != s["players"][1]["hand"]
        self.assertTrue(differs)
        self.assertEqual(s["players"][1]["hand"], ["late_braking", "overtake_mode", "race_engineer"], "the original is untouched")

    def test_determinize_during_your_own_strategy_order_keeps_the_peeked_cards_in_the_deck(self):
        s = make(logging=True)
        s["players"][0]["hand"] = ["strategy_call"]
        s["rc"] = ["red_flag", "debris", "vsc"] + s["rc"]
        s["rc_known"] = [0, 0]
        s["phase"] = "main"
        act(s, "play Strategy Call")
        self.assertEqual(s["phase"], "strategy_order")
        for i in range(30):
            d = GAME.determinize(s, 0, random.Random(i))
            self.assertEqual(d["rc"][:3], s["rc"][:3])
            GAME.apply(d, GAME.legal_actions(d)[-1])  # writes the chosen order over the top three cards
            self.assertEqual(sorted(d["rc"]), sorted(s["rc"]), "the deck is still a permutation of the original")


class RefereeTests(unittest.TestCase):
    def test_replaying_actions_through_the_referee_reproduces_the_state(self):
        seed = 11
        bots = [make_bot(MOD, GAME, "heuristic", seed), make_bot(MOD, GAME, "heuristic", seed + 1)]
        sides = ["norris", "piastri"]
        options = {"track": "melbourne"}
        s = GAME.setup(options, sides, seed, logging=True)
        record = []
        while GAME.to_act(s) is not None:
            seat = GAME.to_act(s)
            legal = GAME.legal_actions(s)
            choice = bots[seat].choose(GAME.view(s, seat), legal, None)
            record.append((seat, GAME.action_text(s, choice)))
            GAME.apply(s, choice)
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            base = dict(game="lights-out", name="replay", dir=d, seat=None, text=None, private=False)
            referee.cmd_ref(Namespace(action="new", sides=",".join(sides), options=json.dumps(options), seed=seed, **base))
            for seat, text in record:
                base2 = dict(base, seat=seat + 1, text=text)
                code = referee.cmd_ref(Namespace(action="act", sides=None, options=None, seed=None, **base2))
                self.assertEqual(code, 0, text)
            saved = json.loads((Path(d) / "replay.json").read_text())["state"]
        self.assertEqual(saved, json.loads(json.dumps(s)))

    def test_the_referee_rejects_an_illegal_action_without_saving(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            base = dict(game="lights-out", name="bad", dir=d, private=False)
            referee.cmd_ref(Namespace(action="new", sides="norris,piastri", options='{"track":"melbourne"}',
                                      seed=7, seat=None, text=None, **base))
            before = (Path(d) / "bad.json").read_text()
            code = referee.cmd_ref(Namespace(action="act", sides=None, options=None, seed=None, seat=1,
                                             text="play Defend", **base))
            self.assertEqual(code, 2)
            self.assertEqual((Path(d) / "bad.json").read_text(), before)


class ContentTests(unittest.TestCase):
    def test_load_content_rejects_an_undefined_driver_weakness(self):
        data = load_js_data(Path(MOD.__file__).resolve().parent.parent / "cards.js")
        bad = copy.deepcopy(data)
        bad["drivers"][1]["weak"] = "HOT"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cards.js"
            p.write_text("window.CARDS = " + json.dumps(bad) + ";\n")
            with self.assertRaisesRegex(ValueError, "piastri.*HOT"):
                MOD.load_content(d, p)

    def test_load_content_rejects_a_card_with_no_rules(self):
        data = load_js_data(Path(MOD.__file__).resolve().parent.parent / "cards.js")
        bad = copy.deepcopy(data)
        bad["pitWall"].append({"id": "nitro", "n": 1, "name": "Nitro", "when": "Your turn", "text": "Go."})
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cards.js"
            p.write_text("window.CARDS = " + json.dumps(bad) + ";\n")
            with self.assertRaisesRegex(ValueError, "nitro"):
                MOD.load_content(d, p)


if __name__ == "__main__":
    unittest.main()
