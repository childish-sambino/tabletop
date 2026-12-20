"""Helpers for the Lights Out tests: build a mid-race state, then set fields directly."""

from tabletop.loader import load

MOD, GAME = load("lights-out")
RULES = MOD.rules


def make(track="silverstone", sides=("norris", "piastri"), seat=0, leader=0, lead=2, lap=3,
         tires=("medium", "medium"), logging=False, seed=1):
    """A race in progress with `seat` about to decide on a pit stop. Hands are empty and batteries are 2."""
    state = GAME.setup({"track": track}, list(sides), seed, logging=logging)
    for t in tires:
        GAME.apply(state, {"type": "tire", "tire": t})
    state["rng"]["forced"] = []
    state["lap"] = lap
    state["lap_effects"] = []
    state["rc_current"] = None
    state["red_flag"] = False
    state["wet"] = state["rained"] = False
    state["leader"] = leader
    state["lead"] = lead
    state["order"] = [seat, 1 - seat]
    for p, t in zip(state["players"], tires):
        p.update(tire=t, wear=0, battery=2, hand=[], compounds=[t], worn=False, punctured=False)
    state["pw"] = ["perfect_start"] * 10  # draws are harmless
    state["pw_discard"] = []
    state["log"] = []
    state["mark"] = [0, 0]
    state["stats"] = {"lead_changes": 0, "leader_at_half": None, "drawn": {}, "played": {},
                      "overtakes": 0, "defends": 0, "penalties": 0}
    RULES.start_turn(state, seat)
    return state


def texts(state):
    return [GAME.action_text(state, a) for a in GAME.legal_actions(state)]


def act(state, text):
    for a in GAME.legal_actions(state):
        if GAME.action_text(state, a).lower() == text.lower():
            GAME.apply(state, a)
            return
    raise AssertionError(f"'{text}' is not legal: {texts(state)}")


def enter_main(state):
    """Skip the pit and draw steps entirely."""
    state["phase"] = "main"
