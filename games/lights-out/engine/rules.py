"""Lights Out! rules, as printed in lights-out.html (v0.6).

State is a plain dict, content (cards.js) lives in the Game. Judgment calls the printed rules leave
open are listed in games/lights-out/rulings.md. Everything random goes through tabletop.core.roll
and shuffle.
"""

import copy
import itertools
from pathlib import Path

from tabletop.core import load_js_data, new_rng, roll, shuffle, strip_html

DATA_FILE = "cards.js"
DRY = ("soft", "medium", "hard")
TIRE_IDS = DRY + ("inter",)
MAX_BATTERY = 4
HAND_LIMIT = 5
CARD_LIMIT = 3
MAX_LEAD = 6

# ---------------------------------------------------------------- token

def _set_leader(state, seat):
    if state["leader"] != seat:
        state["leader"] = seat
        state["stats"]["lead_changes"] += 1


def pull(state, seat, k):
    """Move the token toward seat. A chaser stops on the leader's 1. Backmarkers takes 1 off the leader's Pulls."""
    if state["leader"] == seat:
        if "backmarkers" in state["lap_effects"]:
            k = max(0, k - 1)
        state["lead"] = min(MAX_LEAD, state["lead"] + k)
    else:
        state["lead"] = max(1, state["lead"] - k)


def overtake(state, seat):
    _set_leader(state, seat)
    state["lead"] = 1


def lose_ground(state, seat, k):
    """Move the token k steps toward the opponent. The middle is not a space, and the token stops at 6."""
    lead = state["lead"]
    if state["leader"] == seat:
        if k < lead:
            state["lead"] = lead - k
        else:
            _set_leader(state, 1 - seat)
            state["lead"] = min(MAX_LEAD, k - lead + 1)
    else:
        state["lead"] = min(MAX_LEAD, lead + k)


def steps_lost(state, seat, k):
    """The steps lose_ground(k) would actually move the token, with the cap of 6 applied."""
    tmp = {"leader": state["leader"], "lead": state["lead"], "stats": {"lead_changes": 0}}

    def x(s):
        return s["lead"] if s["leader"] == seat else -s["lead"]

    before = x(tmp)
    lose_ground(tmp, seat, k)
    after = x(tmp)
    crossed = (before > 0) != (after > 0)
    return before - after - (1 if crossed else 0)


# ---------------------------------------------------------------- registries

ABILITIES = {
    "pole_sitter": {"qualifying_dice": 2},
    "ice_cold": {"mistake_dice": 2},
    "seven_time_champion": {"start_cards": 4},
    "front_row_flyer": {"pole_lead": 2},
    "smooth_hands": {"extra_tire_life": 1},
    "energy_saver": {"start_charge": 1},
    "door_closed": {"defend_draw": 1},
    "chaos_agent": {"draw_on": ("vsc", "red_flag")},
}


def _rider_purple_sector(g, state, seat):
    drawn = g._draw(state, seat, 1)
    return " Drew 1 card." if drawn else ""


def _rider_late_lunge(g, state, seat):
    r = roll(state)
    if r == 1:
        state["players"][seat]["wear"] += 2
        return " Rolled 1: lock up, +2 wear."
    return f" Rolled {r}: clean."


def _needs_pitted(g, state, seat):
    return state["turn"]["pitted"]


def _rider_remove_wear(g, state, seat):
    p = state["players"][seat]
    p["wear"] = max(0, p["wear"] - 1)
    return f" Wear is now {p['wear']}."


def _rider_take_wear(g, state, seat):
    state["players"][seat]["wear"] += 1
    return " +1 wear."


def _rider_rub_wheels(g, state, seat):
    state["players"][1 - seat]["wear"] += 1
    return f" {g.name(state, 1 - seat)} takes +1 wear."


def _rider_take_2_wear(g, state, seat):
    state["players"][seat]["wear"] += 2
    return " +2 wear."


def _slip_up(steps):
    """Roll, and on a 1 lose `steps` ground."""
    def rider(g, state, seat):
        r = roll(state)
        if r == 1:
            lose_ground(state, seat, steps)
            return f" Rolled 1: the token moves {steps} toward the opponent."
        return f" Rolled {r}: clean."
    return rider


def _bonus_old_tires(g, state, seat):
    return 1 if state["players"][seat]["wear"] >= 4 else 0


def _bonus_leading(g, state, seat):
    return 1 if state["leader"] == seat else 0


# id -> any of:
#   "requires": fn(g, state, seat) -> bool, when the move is allowed
#   "rider": fn(g, state, seat) -> str, what happens after the Pull or Overtake
#   "bonus": fn(g, state, seat) -> int, extra Pull that depends on the position
#   "bonus_roll": roll this or higher for 1 extra Pull
#   "extra_range": spaces outside the Overtake Range the move still works from
#   "defend_extra": extra battery a Defend costs against it
MOVES = {
    "hammer_time": {"rider": _rider_remove_wear},
    "late_braker": {"defend_extra": 1},
    "flat_out": {"rider": _rider_take_wear},
    "send_it": {"rider": _slip_up(3)},
    "one_stop_hero": {"bonus": _bonus_old_tires},
    "clean_pass": {"rider": _rider_remove_wear},
    "full_send": {"rider": _slip_up(2)},
    "from_the_back": {"extra_range": 1, "rider": _rider_take_2_wear},
    "clean_air": {"bonus": _bonus_leading},
    "slingshot": {},
    "raw_pace": {"bonus_roll": 5},
    "elbows_out": {"rider": _rider_rub_wheels},
    "purple_sector": {"rider": _rider_purple_sector},
    "late_lunge": {"rider": _rider_late_lunge},
    "undercut": {"requires": _needs_pitted},
    "switchback": {},
}


def _vsc(state):
    return "vsc" in state["lap_effects"]


def _c_fastest_lap(g, state, seat):
    pull(state, seat, 2)
    state["players"][seat]["wear"] += 1
    return " +1 wear."


def _c_perfect_start(g, state, seat):
    pull(state, seat, 2 if state["lap"] == 1 else 1)


def _c_tire_management(g, state, seat):
    p = state["players"][seat]
    p["wear"] = max(0, p["wear"] - 2)
    return f" Wear is now {p['wear']}."


def _l_lift_and_coast(g, state, seat):
    return not state["turn"]["move_used"]


def _c_lift_and_coast(g, state, seat):
    p = state["players"][seat]
    p["battery"] = min(MAX_BATTERY, p["battery"] + 2)
    p["wear"] = max(0, p["wear"] - 1)
    state["turn"]["move_blocked"] = True
    return f" Battery {p['battery']}, wear {p['wear']}, no move this turn."


def _c_race_engineer(g, state, seat):
    g._draw(state, seat, 2)


def _l_strategy_call(g, state, seat):
    return bool(state["rc"])


def _c_strategy_call(g, state, seat):
    peek = state["rc"][: min(3, len(state["rc"]))]
    state["phase"] = "strategy_order"
    state["pending"] = {"seat": seat, "peek": list(peek)}


def _c_overtake_mode(g, state, seat):
    if in_range(g, state, seat):
        p = state["players"][seat]
        p["battery"] = min(MAX_BATTERY, p["battery"] + 2)
        return f" Battery is now {p['battery']}."
    return " Not chasing inside the Overtake Range, so nothing happens."


def _c_late_braking(g, state, seat):
    if in_range(g, state, seat):
        state["turn"]["late_braking"] = True
        return " Overtake moves cost 1 less this turn."
    return " Not chasing inside the Overtake Range, so nothing happens."


def in_range(g, state, seat, extra=0):
    """Chasing with the token inside the Track's Overtake Range, or up to `extra` spaces outside it."""
    return state["leader"] != seat and state["lead"] <= g.tracks[state["track"]]["range"] + extra


def _not_vsc(g, state, seat):
    return not _vsc(state)


# id -> {"main": False} for cards played outside the main phase, else {"legal": fn, "play": fn}
PW_CARDS = {
    "defend": {"main": False},
    "fast_pit_stop": {"main": False},
    "overtake_mode": {"play": _c_overtake_mode},
    "fastest_lap": {"legal": _not_vsc, "play": _c_fastest_lap},
    "tire_management": {"play": _c_tire_management},
    "lift_and_coast": {"legal": _l_lift_and_coast, "play": _c_lift_and_coast},
    "race_engineer": {"play": _c_race_engineer},
    "strategy_call": {"legal": _l_strategy_call, "play": _c_strategy_call},
    "perfect_start": {"legal": _not_vsc, "play": _c_perfect_start},
    "late_braking": {"play": _c_late_braking},
}


def _cap_lead(state):
    if state["lead"] > 3:
        state["lead"] = 3


def _rc_nothing(g, state):
    pass


def _rc_safety_car(g, state):
    _cap_lead(state)
    state["lap_effects"].append("safety_car")


def _rc_flag(name):
    def f(g, state):
        state["lap_effects"].append(name)
    return f


def _rc_rain(g, state):
    state["wet"] = state["rained"] = True


def _rc_suns_out(g, state):
    state["wet"] = False


def _rc_slipstream(g, state):
    chaser = 1 - state["leader"]
    p = state["players"][chaser]
    p["battery"] = min(MAX_BATTERY, p["battery"] + 1)
    g._log(state, f"{g.name(state, chaser)} gets +1 battery.")


def _mistake_rolls(g, state, dice_key=True):
    """Both drivers roll, leader first. Returns {seat: kept roll}."""
    out = {}
    for seat in (state["leader"], 1 - state["leader"]):
        dice = 1
        if dice_key:
            dice = g.ability(state, seat).get("mistake_dice", 1)
        rolls = [roll(state) for _ in range(dice)]
        out[seat] = max(rolls)
        extra = f" (rolled {' and '.join(map(str, rolls))}, kept the higher)" if dice > 1 else ""
        g._log(state, f"{g.name(state, seat)} rolls {out[seat]}{extra}.")
    return out


def _both_lose(g, state, hits, k):
    """Apply a token penalty to each seat in hits. Equal penalties cancel."""
    if len(hits) == 2:
        g._log(state, f"Both drivers lose {k} ground, so the token doesn't move.")
    elif len(hits) == 1:
        lose_ground(state, hits[0], k)


def _rc_lock_up(g, state):
    r = _mistake_rolls(g, state)
    hits = [s for s in r if r[s] <= 2]
    for s in hits:
        state["players"][s]["wear"] += 1
        g._log(state, f"{g.name(state, s)} locks up: +1 wear.")
    _both_lose(g, state, hits, 1)


def _rc_track_limits(g, state):
    r = _mistake_rolls(g, state)
    hits = [s for s in r if r[s] == 1]
    for s in hits:
        g._log(state, f"{g.name(state, s)} gets a 5-second penalty.")
    _both_lose(g, state, hits, 2)


def _rc_debris(g, state):
    r = _mistake_rolls(g, state, dice_key=False)
    for s in r:
        if r[s] == 1:
            state["players"][s]["punctured"] = True
            g._log(state, f"{g.name(state, s)} has a puncture and must pit.")


def _rc_red_flag(g, state):
    _cap_lead(state)
    for p in state["players"]:
        p["wear"] = 0
        p["worn"] = False
    state["red_flag"] = True


RC_EFFECTS = {
    "green_flag": _rc_nothing,
    "safety_car": _rc_safety_car,
    "vsc": _rc_flag("vsc"),
    "rain": _rc_rain,
    "suns_out": _rc_suns_out,
    "yellow_flag": _rc_flag("yellow_flag"),
    "backmarkers": _rc_flag("backmarkers"),
    "slipstream": _rc_slipstream,
    "lock_up": _rc_lock_up,
    "track_limits": _rc_track_limits,
    "debris": _rc_debris,
    "red_flag": _rc_red_flag,
}


# ---------------------------------------------------------------- content

def load_content(game_dir, data_path=None):
    path = Path(data_path) if data_path else Path(game_dir) / DATA_FILE
    content = load_js_data(path)
    validate(content, path)
    return content


def validate(content, path="cards.js"):
    def fail(msg):
        raise ValueError(f"{path}: {msg}")

    for key in ("version", "teams", "drivers", "tracks", "tires", "raceControl", "pitWall"):
        if key not in content:
            fail(f"missing '{key}'")

    def unique(kind, entries):
        seen = set()
        for e in entries:
            if e["id"] in seen:
                fail(f"{kind} id '{e['id']}' is used twice")
            seen.add(e["id"])

    unique("driver", content["drivers"])
    unique("track", content["tracks"])
    unique("tire", content["tires"])
    unique("pitWall", content["pitWall"])
    seen_rc = set()
    for c in content["raceControl"]:
        key = (c["id"], c.get("extra"))
        if key in seen_rc:
            fail(f"raceControl id '{c['id']}' is used twice with the same extra")
        seen_rc.add(key)

    chips = {chip for t in content["tracks"] for chip in t["chips"]} | {"WET"}
    names = {t["name"] for t in content["tracks"]}
    for t in content["tracks"]:
        for k in ("laps", "pit", "range"):
            if not isinstance(t.get(k), int):
                fail(f"track {t['id']}: '{k}' must be an integer")
    for t in content["tires"]:
        if t["id"] not in TIRE_IDS:
            fail(f"tire {t['id']}: no rules for this tire (known: {', '.join(TIRE_IDS)})")
    for d in content["drivers"]:
        if d["team"] not in content["teams"]:
            fail(f"driver {d['id']}: team '{d['team']}' is not in teams")
        if d["ability"]["id"] not in ABILITIES:
            fail(f"driver {d['id']}: ability '{d['ability']['id']}' has no rules")
        for side in ("strong", "weak"):
            if side == "weak" and d[side] == "none":
                continue
            if d[side] not in chips:
                fail(f"driver {d['id']}: {side} '{d[side]}' is not a track chip or WET")
        for m in d["moves"]:
            if m["id"] not in MOVES:
                fail(f"driver {d['id']}: move '{m['id']}' has no rules")
            if m["kind"] not in ("pull", "overtake"):
                fail(f"move {m['id']}: kind must be 'pull' or 'overtake'")
            if m["kind"] == "pull" and not isinstance(m.get("amount"), int):
                fail(f"move {m['id']}: a pull needs an integer 'amount'")
            if not isinstance(m.get("cost"), int):
                fail(f"move {m['id']}: 'cost' must be an integer")
    for c in content["raceControl"]:
        if c["id"] not in RC_EFFECTS:
            fail(f"Race Control card '{c['id']}' has no rules")
        if c.get("extra") and c["extra"] not in names:
            fail(f"Race Control card '{c['id']}': extra '{c['extra']}' is not a track")
    for c in content["pitWall"]:
        if c["id"] not in PW_CARDS:
            fail(f"Pit Wall card '{c['id']}' has no rules")


# ---------------------------------------------------------------- game

class Game:
    def __init__(self, content):
        self.content = content
        self.version = content["version"]
        self.drivers = {d["id"]: d for d in content["drivers"]}
        self.tracks = {t["id"]: t for t in content["tracks"]}
        self.tires = {t["id"]: t for t in content["tires"]}
        self.pw = {c["id"]: c for c in content["pitWall"]}
        self.rc = {}
        for c in content["raceControl"]:
            self.rc.setdefault(c["id"], c)

    # -- names and text

    def name(self, state, seat):
        first = self.drivers[state["players"][seat]["driver"]]["name"].split()[0]
        a, b = (p["driver"] for p in state["players"])
        return f"{first} {seat + 1}" if a == b else first

    def ability(self, state, seat):
        return ABILITIES[self.drivers[state["players"][seat]["driver"]]["ability"]["id"]]

    def card_text(self, cid):
        return strip_html(self.pw[cid]["text"])

    def tok(self, state):
        return f"{self.name(state, state['leader'])}'s {state['lead']}"

    def _log(self, state, text, to=None, at=None):
        """Append an event. `at` inserts it earlier in the log, ahead of the draws and rolls it caused."""
        if state["logging"]:
            entry = {"lap": state["lap"], "text": text, "to": to}
            if at is None:
                state["log"].append(entry)
            else:
                state["log"].insert(at, entry)

    # -- setup

    def matchups(self):
        out = []
        for a, b in itertools.combinations(self.drivers, 2):
            for t in self.tracks:
                out.append({"key": f"{a} vs {b} @ {t}", "options": {"track": t}, "sides": [a, b]})
        return out

    def setup(self, options, sides, seed, logging=False):
        track = self.tracks[options["track"]]
        state = {
            "rng": new_rng(seed), "logging": logging, "log": [], "mark": [0, 0],
            "track": track["id"], "laps": track["laps"], "lap": 0,
            "rc": [], "rc_out": [], "rc_current": None, "rc_known": [0, 0], "pw": [], "pw_discard": [],
            "wet": False, "rained": False, "lap_effects": [], "red_flag": False,
            "leader": None, "lead": 1, "order": None, "turn_index": 0,
            "players": [
                {"driver": sides[i], "tire": None, "wear": 0,
                 "battery": (2 if self.drivers[sides[i]]["strong"] in track["chips"] else 1)
                 + ABILITIES[self.drivers[sides[i]]["ability"]["id"]].get("start_charge", 0), "hand": [],
                 "compounds": [], "worn": False, "punctured": False}
                for i in range(2)
            ],
            "turn": None, "phase": "setup_tire", "actor": 0, "pending": None, "pole": None, "winner": None,
            "stats": {"lead_changes": 0, "leader_at_half": None, "drawn": {}, "played": {},
                      "overtakes": 0, "defends": 0, "penalties": 0},
        }
        rc = []
        for c in self.content["raceControl"]:
            if not c.get("extra") or c["extra"] == track["name"]:
                rc += [c["id"]] * c.get("n", 1)
        state["rc"] = shuffle(state, rc)
        pw = []
        for c in self.content["pitWall"]:
            pw += [c["id"]] * c.get("n", 1)
        state["pw"] = shuffle(state, pw)
        return state

    def _finish_setup(self, state):
        for seat in (0, 1):
            n = self.ability(state, seat).get("start_cards", 3)
            self._draw(state, seat, n, quiet=True)
            self._log(state, f"{self.name(state, seat)} is dealt {n} Pit Wall cards.")
        winner = self._qualify(state)
        state["leader"] = state["pole"] = winner
        state["lead"] = self.ability(state, winner).get("pole_lead", 1)
        self._log(state, f"{self.name(state, winner)} takes pole. Token on {self.tok(state)}.")
        self._start_lap(state)

    def _qualify(self, state):
        while True:
            best = []
            for seat in (0, 1):
                dice = self.ability(state, seat).get("qualifying_dice", 1)
                rolls = [roll(state) for _ in range(dice)]
                best.append(max(rolls))
                extra = f" ({' and '.join(map(str, rolls))}, kept the higher)" if dice > 1 else ""
                self._log(state, f"Qualifying: {self.name(state, seat)} rolls {best[-1]}{extra}.")
            if best[0] != best[1]:
                return 0 if best[0] > best[1] else 1
            self._log(state, "Tie. Roll again.")

    # -- decks

    def _draw(self, state, seat, n, quiet=False):
        hand = state["players"][seat]["hand"]
        got = []
        for _ in range(n):
            if not state["pw"]:
                if not state["pw_discard"]:
                    break
                state["pw"] = shuffle(state, state["pw_discard"][:])
                state["pw_discard"] = []
                self._log(state, "The Pit Wall deck ran out: the discards are shuffled into a new deck.")
            cid = state["pw"].pop(0)
            hand.append(cid)
            got.append(cid)
            d = state["stats"]["drawn"]
            d[cid] = d.get(cid, 0) + 1
        if got and not quiet:
            self._log(state, f"{self.name(state, seat)} draws {len(got)} Pit Wall card{'s' if len(got) > 1 else ''}.")
            self._log(state, f"{self.name(state, seat)} drew " + "; ".join(f'{self.pw[c]["name"]} ("{self.card_text(c)}")' for c in got) + ".", to=seat)
        return got

    def _discard_card(self, state, seat, cid):
        state["players"][seat]["hand"].remove(cid)
        state["pw_discard"].append(cid)

    def _count_played(self, state, cid):
        p = state["stats"]["played"]
        p[cid] = p.get(cid, 0) + 1

    # -- laps

    def _start_lap(self, state):
        state["lap"] += 1
        cid = state["rc"].pop(0)
        state["rc_current"] = cid
        state["rc_out"].append(cid)
        state["rc_known"] = [max(0, k - 1) for k in state["rc_known"]]
        card = self.rc[cid]
        self._log(state, f"Lap {state['lap']} of {state['laps']}. Race Control: {card['name']} (\"{strip_html(card['text'])}\")")
        before = self.tok(state)
        RC_EFFECTS[cid](self, state)
        after = self.tok(state)
        if before != after:
            self._log(state, f"Token from {before} to {after}.")
        for seat in (state["leader"], 1 - state["leader"]):
            if cid in self.ability(state, seat).get("draw_on", ()):
                self._draw(state, seat, 1)
        leader = state["leader"]
        state["order"] = [leader, 1 - leader]
        state["turn_index"] = 0
        if state["red_flag"]:
            state["red_flag"] = False
            state["phase"] = "red_flag_tire"
            state["actor"] = leader
            state["pending"] = {"queue": [leader, 1 - leader]}
            return
        start_turn(state, state["order"][0])

    def _lap_end(self, state):
        state["lap_effects"] = []
        state["rc_current"] = None
        for p in state["players"]:
            p["punctured"] = False
        if state["lap"] == state["laps"] // 2:
            state["stats"]["leader_at_half"] = state["leader"]
        if state["lap"] == state["laps"]:
            self._finish(state)
        else:
            self._start_lap(state)

    def _finish(self, state):
        penalized = []
        if not state["rained"]:
            penalized = [s for s in (0, 1) if len(state["players"][s]["compounds"]) < 2]
        state["stats"]["penalties"] += len(penalized)
        for s in penalized:
            self._log(state, f"{self.name(state, s)} didn't use two different dry tires: 10-second penalty.")
        if len(penalized) == 1:
            before = self.tok(state)
            lose_ground(state, penalized[0], 4)
            self._log(state, f"Token from {before} to {self.tok(state)}.")
        elif len(penalized) == 2:
            self._log(state, "Both drivers get the penalty, so the token doesn't move.")
        state["winner"] = state["leader"]
        state["phase"] = "over"
        state["actor"] = None
        self._log(state, f"The race is over. {self.name(state, state['winner'])} wins, leading by {state['lead']}.")

    # -- turns

    def pit_cost(self, state, fps):
        pit = self.tracks[state["track"]]["pit"]
        if "safety_car" in state["lap_effects"]:
            return 1
        if _vsc(state) or fps:
            return max(0, pit - 2)
        return pit

    def _fps_ok(self, state, seat):
        return ("fast_pit_stop" in state["players"][seat]["hand"]
                and "safety_car" not in state["lap_effects"] and not _vsc(state))

    def _can_overtake(self, state, seat, move_id):
        return (in_range(self, state, seat, MOVES[move_id].get("extra_range", 0))
                and not _vsc(state) and "yellow_flag" not in state["lap_effects"])

    def move_cost(self, state, seat, move_id):
        if move_id == "boost":
            return 1
        p = state["players"][seat]
        d = self.drivers[p["driver"]]
        m = next(m for m in d["moves"] if m["id"] == move_id)
        cost = m["cost"]
        if m["kind"] == "overtake":
            track = self.tracks[state["track"]]
            if (d["weak"] == "WET" and state["wet"]) or d["weak"] in track["chips"]:
                cost += 1
            turn = state["turn"]
            if turn and turn["seat"] == seat and turn["late_braking"]:
                cost -= 1
        return max(0, cost)

    def boost_pull(self, state, seat):
        t = state["players"][seat]["tire"]
        return 2 if t == "soft" or (t == "inter" and state["wet"]) else 1

    def pull_amount(self, state, seat, m):
        bonus = MOVES[m["id"]].get("bonus")
        return m["amount"] + (bonus(self, state, seat) if bonus else 0)

    def defend_cost(self, move_id):
        """What a Defend costs against this Overtake move."""
        return 2 + MOVES[move_id].get("defend_extra", 0)

    def tire_life(self, state, seat):
        return self.tires[state["players"][seat]["tire"]]["life"] + self.ability(state, seat).get("extra_tire_life", 0)

    def wear_rate(self, state, seat):
        """Wear counters seat takes at the end of a turn: 2 on the wrong tire for the weather."""
        dry_tire = state["players"][seat]["tire"] in DRY
        return 2 if dry_tire == state["wet"] else 1

    def _driver_move(self, state, seat, move_id):
        for m in self.drivers[state["players"][seat]["driver"]]["moves"]:
            if m["id"] == move_id:
                return m
        raise KeyError(move_id)

    def _card_legal(self, state, seat, cid):
        spec = PW_CARDS[cid]
        if spec.get("main") is False:
            return False
        legal = spec.get("legal")
        return legal is None or legal(self, state, seat)

    def legal_actions(self, state):
        phase = state["phase"]
        seat = state["actor"]
        if phase == "over":
            return []
        p = state["players"][seat] if seat is not None else None
        if phase == "setup_tire":
            return [{"type": "tire", "tire": t} for t in DRY if t in self.tires]
        if phase == "red_flag_tire":
            return [{"type": "fit", "tire": t} for t in TIRE_IDS if t in self.tires]
        if phase == "pit":
            forced = p["worn"] or p["punctured"]
            acts = [] if forced else [{"type": "stay"}]
            fps = self._fps_ok(state, seat)
            for t in TIRE_IDS:
                if t in self.tires:
                    acts.append({"type": "pit", "tire": t, "fps": False})
                    if fps:
                        acts.append({"type": "pit", "tire": t, "fps": True})
            return acts
        if phase == "draw":
            acts = [{"type": "draw"}]
            seen = []
            for c in p["hand"]:
                if c not in seen:
                    seen.append(c)
                    acts.append({"type": "swap", "card": c})
            return acts
        if phase == "main":
            return self._main_actions(state, seat)
        if phase == "strategy_order":
            peek = state["pending"]["peek"]
            seen, acts = set(), []
            for perm in itertools.permutations(peek):
                text = self._order_text(perm)
                if text not in seen:
                    seen.add(text)
                    acts.append({"type": "order", "order": list(perm)})
            return acts
        if phase == "defend":
            return [{"type": "defend"}, {"type": "allow"}]
        if phase == "discard":
            seen, acts = [], []
            for c in p["hand"]:
                if c not in seen:
                    seen.append(c)
                    acts.append({"type": "discard", "card": c})
            return acts
        raise ValueError(phase)

    def _main_actions(self, state, seat):
        t = state["turn"]
        p = state["players"][seat]
        acts = []
        if t["cards_played"] < CARD_LIMIT:
            seen = []
            for c in p["hand"]:
                if c not in seen:
                    seen.append(c)
                    if self._card_legal(state, seat, c):
                        acts.append({"type": "play", "card": c})
        if not t["move_used"] and not t["move_blocked"]:
            no_pull = _vsc(state)
            if not no_pull and p["battery"] >= 1:
                acts.append({"type": "move", "move": "boost"})
            for m in self.drivers[p["driver"]]["moves"]:
                if p["battery"] < self.move_cost(state, seat, m["id"]):
                    continue
                if m["kind"] == "pull":
                    if no_pull:
                        continue
                else:
                    if not self._can_overtake(state, seat, m["id"]):
                        continue
                req = MOVES[m["id"]].get("requires")
                if req and not req(self, state, seat):
                    continue
                acts.append({"type": "move", "move": m["id"]})
        acts.append({"type": "end"})
        return acts

    def to_act(self, state):
        return None if state["phase"] == "over" else state["actor"]

    # -- action text

    def _order_text(self, order):
        return "order " + ", ".join(self.rc[c]["name"] for c in order)

    def action_text(self, state, a):
        t = a["type"]
        if t == "tire":
            return f"start on {self.tires[a['tire']]['name']}"
        if t == "fit":
            return f"fit {self.tires[a['tire']]['name']}"
        if t == "stay":
            return "stay out"
        if t == "pit":
            s = f"pit for {self.tires[a['tire']]['name']}"
            return s + " with Fast Pit Stop" if a["fps"] else s
        if t == "draw":
            return "draw 1"
        if t == "swap":
            return f"discard {self.pw[a['card']]['name']} and draw 2"
        if t == "play":
            return f"play {self.pw[a['card']]['name']}"
        if t == "move":
            if a["move"] == "boost":
                return "move Boost"
            return f"move {self._driver_move(state, state['actor'], a['move'])['name']}"
        if t == "end":
            return "end turn"
        if t == "order":
            return self._order_text(a["order"])
        if t == "defend":
            return "defend"
        if t == "allow":
            return "let it go"
        if t == "discard":
            return f"discard {self.pw[a['card']]['name']}"
        raise ValueError(t)

    def action_note(self, state, a):
        """A short effect note for the choices list."""
        t = a["type"]
        seat = state["actor"]
        if t == "play":
            return self.card_text(a["card"])
        if t == "move":
            cost = self.move_cost(state, seat, a["move"])
            if a["move"] == "boost":
                return f"costs {cost}⚡, Pull {self.boost_pull(state, seat)}"
            m = self._driver_move(state, seat, a["move"])
            what = f"Pull {self.pull_amount(state, seat, m)}" if m["kind"] == "pull" else "Overtake"
            return f"costs {cost}⚡, {what}. {m['text']}"
        if t == "pit":
            cost = self.pit_cost(state, a["fps"])
            return f"token {steps_lost(state, seat, cost)} step{'s' if steps_lost(state, seat, cost) != 1 else ''} toward your opponent, wear cleared"
        if t == "defend":
            return f"pay {self.defend_cost(state['pending']['move'])}⚡, their Overtake fails and they get their ⚡ back"
        if t == "allow":
            return "the Overtake goes through"
        if t == "draw":
            return "take 1 Pit Wall card"
        if t == "swap":
            return "discard that card, then take 2"
        if t == "end":
            return "add wear, then the next turn"
        return ""

    # -- apply

    def apply(self, state, action):
        phase = state["phase"]
        getattr(self, "_do_" + phase)(state, action)
        self._auto(state)

    def _auto(self, state):
        """Take any forced single choice so players are only asked real questions."""
        while state["phase"] != "over":
            legal = self.legal_actions(state)
            if len(legal) != 1:
                return
            getattr(self, "_do_" + state["phase"])(state, legal[0])

    def _do_setup_tire(self, state, a):
        seat = state["actor"]
        p = state["players"][seat]
        p["tire"] = a["tire"]
        p["compounds"].append(a["tire"])
        self._log(state, f"{self.name(state, seat)} has chosen a starting tire.")
        if seat == 0:
            state["actor"] = 1
        else:
            for s, q in enumerate(state["players"]):
                self._log(state, f"{self.name(state, s)} starts on {self.tires[q['tire']]['name']}.")
            self._finish_setup(state)

    def _do_red_flag_tire(self, state, a):
        seat = state["actor"]
        p = state["players"][seat]
        p["tire"] = a["tire"]
        if a["tire"] in DRY and a["tire"] not in p["compounds"]:
            p["compounds"].append(a["tire"])
        self._log(state, f"{self.name(state, seat)} fits {self.tires[a['tire']]['name']}.")
        queue = state["pending"]["queue"]
        queue.pop(0)
        if queue:
            state["actor"] = queue[0]
        else:
            state["pending"] = None
            start_turn(state, state["order"][0])

    def _do_pit(self, state, a):
        seat = state["actor"]
        p = state["players"][seat]
        t = state["turn"]
        if a["type"] == "stay":
            self._log(state, f"{self.name(state, seat)} stays out.")
        else:
            fps = a["fps"]
            cost = self.pit_cost(state, fps)
            before = self.tok(state)
            lose_ground(state, seat, cost)
            p["wear"] = 0
            p["worn"] = p["punctured"] = False
            p["tire"] = a["tire"]
            if a["tire"] in DRY and a["tire"] not in p["compounds"]:
                p["compounds"].append(a["tire"])
            t["pitted"] = True
            text = f"{self.name(state, seat)} pits for {self.tires[a['tire']]['name']}"
            if fps:
                self._discard_card(state, seat, "fast_pit_stop")
                self._count_played(state, "fast_pit_stop")
                t["cards_played"] = 1
                text += f' with Fast Pit Stop ("{self.card_text("fast_pit_stop")}")'
            self._log(state, text + f". Pit stop costs {cost}. Token from {before} to {self.tok(state)}.")
        p["battery"] = min(MAX_BATTERY, p["battery"] + 1)
        state["phase"] = "draw"

    def _do_draw(self, state, a):
        seat = state["actor"]
        if a["type"] == "swap":
            cid = a["card"]
            self._discard_card(state, seat, cid)
            self._log(state, f"{self.name(state, seat)} discards {self.pw[cid]['name']} and draws 2.")
            self._draw(state, seat, 2)
        else:
            self._draw(state, seat, 1)
        state["phase"] = "main"

    def _do_main(self, state, a):
        seat = state["actor"]
        t = a["type"]
        if t == "end":
            self._end_turn(state)
        elif t == "play":
            self._play_card(state, seat, a["card"])
        else:
            self._play_move(state, seat, a["move"])

    def _play_card(self, state, seat, cid):
        state["turn"]["cards_played"] += 1
        self._discard_card(state, seat, cid)
        self._count_played(state, cid)
        card = self.pw[cid]
        text = f'{self.name(state, seat)} played {card["name"]} ("{self.card_text(cid)}").'
        before = self.tok(state)
        at = len(state["log"])
        extra = PW_CARDS[cid]["play"](self, state, seat)
        if extra:
            text += extra
        after = self.tok(state)
        if before != after:
            text += f" Token from {before} to {after}."
        self._log(state, text, at=at)
        if state["phase"] == "strategy_order":
            peek = state["pending"]["peek"]
            self._log(state, f"{self.name(state, seat)} looks at the top {len(peek)} Race Control cards: "
                      + ", ".join(self.rc[c]["name"] for c in peek) + ".", to=seat)

    def _play_move(self, state, seat, mid):
        p = state["players"][seat]
        t = state["turn"]
        cost = self.move_cost(state, seat, mid)
        p["battery"] -= cost
        t["move_used"] = True
        before = self.tok(state)
        if mid == "boost":
            pull(state, seat, self.boost_pull(state, seat))
            self._log(state, f"{self.name(state, seat)} uses Boost for {cost}⚡. Token from {before} to {self.tok(state)}.")
            return
        m = self._driver_move(state, seat, mid)
        text = f'{self.name(state, seat)} uses {m["name"]} for {cost}⚡ ("{m["text"]}").'
        if m["kind"] == "pull":
            amount = self.pull_amount(state, seat, m)
            need = MOVES[mid].get("bonus_roll")
            if need:
                r = roll(state)
                amount += r >= need
                text += f" Rolled {r}: Pull {amount}."
            pull(state, seat, amount)
            at = len(state["log"])
            rider = MOVES[mid].get("rider")
            if rider:
                text += rider(self, state, seat) or ""
            self._log(state, text + f" Token from {before} to {self.tok(state)}.", at=at)
            return
        opp = state["players"][1 - seat]
        # Announced every time, so the log never shows whether the defender can answer.
        self._log(state, f'{self.name(state, seat)} says "Overtake!" with {m["name"]} for {cost}⚡.')
        if "defend" in opp["hand"] and opp["battery"] >= self.defend_cost(mid):
            state["phase"] = "defend"
            state["actor"] = 1 - seat
            state["pending"] = {"attacker": seat, "move": mid, "cost": cost}
            return
        self._finish_overtake(state, seat, mid, cost)

    def _finish_overtake(self, state, seat, mid, cost):
        m = self._driver_move(state, seat, mid)
        before = self.tok(state)
        overtake(state, seat)
        state["stats"]["overtakes"] += 1
        text = f'{self.name(state, seat)} overtakes with {m["name"]} for {cost}⚡ ("{m["text"]}").'
        at = len(state["log"])
        rider = MOVES[mid].get("rider")
        if rider:
            text += rider(self, state, seat) or ""
        self._log(state, text + f" Token from {before} to {self.tok(state)}.", at=at)
        state["phase"] = "main"
        state["actor"] = seat
        state["pending"] = None

    def _do_defend(self, state, a):
        pend = state["pending"]
        attacker, mid, cost = pend["attacker"], pend["move"], pend["cost"]
        defender = state["actor"]
        if a["type"] == "defend":
            d = state["players"][defender]
            paid = self.defend_cost(mid)
            d["battery"] -= paid
            self._discard_card(state, defender, "defend")
            self._count_played(state, "defend")
            state["stats"]["defends"] += 1
            state["players"][attacker]["battery"] += cost
            m = self._driver_move(state, attacker, mid)
            self._log(state, f'{self.name(state, defender)} defends for {paid}⚡ ("{self.card_text("defend")}"). '
                             f'{self.name(state, attacker)}\'s {m["name"]} fails and they get {cost}⚡ back. The token stays on {self.tok(state)}.')
            self._draw(state, defender, self.ability(state, defender).get("defend_draw", 0))
            state["phase"] = "main"
            state["actor"] = attacker
            state["pending"] = None
        else:
            # Private: only the defender sees that a decision was made.
            self._log(state, f"{self.name(state, defender)} lets it go.", to=defender)
            self._finish_overtake(state, attacker, mid, cost)

    def _do_strategy_order(self, state, a):
        seat = state["pending"]["seat"]
        peek = state["pending"]["peek"]
        n = len(peek)
        state["rc"][:n] = a["order"]
        state["rc_known"][seat] = n
        state["rc_known"][1 - seat] = 0
        self._log(state, f"{self.name(state, seat)} puts the top {n} Race Control cards back in an order of their choosing.")
        self._log(state, f"{self.name(state, seat)} orders them: " + ", ".join(self.rc[c]["name"] for c in a["order"]) + ".", to=seat)
        state["phase"] = "main"
        state["pending"] = None

    def _end_turn(self, state):
        seat = state["actor"]
        p = state["players"][seat]
        p["wear"] += self.wear_rate(state, seat)
        life = self.tire_life(state, seat)
        p["worn"] = p["wear"] >= life
        self._log(state, f"{self.name(state, seat)} ends the turn with {p['wear']}/{life} wear" + (" and must pit next turn." if p["worn"] else "."))
        if len(p["hand"]) > HAND_LIMIT:
            state["phase"] = "discard"
            return
        self._next_turn(state)

    def _do_discard(self, state, a):
        seat = state["actor"]
        self._discard_card(state, seat, a["card"])
        self._log(state, f"{self.name(state, seat)} discards {self.pw[a['card']]['name']}.")
        if len(state["players"][seat]["hand"]) <= HAND_LIMIT:
            self._next_turn(state)

    def _next_turn(self, state):
        seat = state["actor"]
        state["mark"][seat] = len(state["log"])
        state["turn_index"] += 1
        if state["turn_index"] < 2:
            start_turn(state, state["order"][state["turn_index"]])
        else:
            self._lap_end(state)

    # -- results

    def result(self, state):
        s = state["stats"]
        w = state["winner"]
        m = {
            "pole_won": w == state["pole"],
            "lead_changes": s["lead_changes"],
            "comeback": s["leader_at_half"] != w,
            "final_margin": state["lead"],
            "close_finish": state["lead"] <= 2,
            "penalties": s["penalties"],
            "overtakes": s["overtakes"],
            "defends": s["defends"],
        }
        for cid in self.pw:
            m["drawn." + cid] = s["drawn"].get(cid, 0)
            m["played." + cid] = s["played"].get(cid, 0)
        return {"winner": w, "metrics": m}

    # -- views

    def view(self, state, seat, choices=False):
        from .view import build_view
        return build_view(self, state, seat, choices)

    def render_view(self, view):
        from .view import render_view
        return render_view(view)

    def handout(self):
        from .view import build_handout
        return build_handout(self)

    # -- hidden information

    def determinize(self, state, seat, rng):
        s = copy.deepcopy(state)
        known = s["rc_known"][seat]
        pend = s["pending"]
        if s["phase"] == "strategy_order" and pend["seat"] == seat:
            known = max(known, len(pend["peek"]))  # the peeked cards are the top of the deck
        rest = s["rc"][known:]
        rng.shuffle(rest)
        s["rc"][known:] = rest
        opp = 1 - seat
        size = len(s["players"][opp]["hand"])
        pool = s["players"][opp]["hand"] + s["pw"]
        rng.shuffle(pool)
        s["players"][opp]["hand"] = pool[:size]
        s["pw"] = pool[size:]
        o = s["players"][opp]
        if s["phase"] == "setup_tire" and o["tire"]:
            # Starting tires are secret until both are picked, so no sample may keep the real one.
            o["tire"] = rng.choice([t for t in DRY if t in self.tires])
            o["compounds"] = [o["tire"]]
        s["rng"] = new_rng(rng.randrange(2 ** 40))
        s["logging"] = False
        s["log"] = []
        s["mark"] = [0, 0]
        return s


def start_turn(state, seat):
    """Begin seat's turn at the pit decision."""
    state["turn"] = {"seat": seat, "pitted": False, "cards_played": 0,
                     "move_used": False, "move_blocked": False, "late_braking": False}
    state["phase"] = "pit"
    state["actor"] = seat
    state["pending"] = None
    if state["order"] and seat in state["order"]:
        state["turn_index"] = state["order"].index(seat)
