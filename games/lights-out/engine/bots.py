"""A heuristic Lights Out! player. It reads only the view and picks one action per call."""

from .rules import DRY

VALUES = {  # (when leading, when chasing)
    "defend": (3, 1), "overtake_mode": (1, 3), "late_braking": (1, 2),
    "fastest_lap": (3, 3), "race_engineer": (3, 3), "fast_pit_stop": (2, 2), "tire_management": (2, 2),
    "lift_and_coast": (2, 2), "strategy_call": (2, 2), "perfect_start": (2, 2),
}


def _card_value(cid, leading):
    lead_v, chase_v = VALUES.get(cid, (2, 2))
    return lead_v if leading else chase_v


class HeuristicBot:
    def __init__(self, seed=0):
        self.seed = seed

    def choose(self, view, legal, sample=None):
        return getattr(self, "_" + view["phase"])(view, legal)

    # -- helpers

    @staticmethod
    def _find(legal, **kw):
        for a in legal:
            if all(a.get(k) == v for k, v in kw.items()):
                return a
        return None

    @staticmethod
    def _me(view):
        return view["players"][view["me"]]

    def _laps_left(self, view):
        return view["laps"] - view["lap"] + 1

    def _need_second(self, view):
        return not view["rained"] and len(self._me(view)["compounds"]) < 2

    def _tire_choice(self, view):
        if view["wet"]:
            return "inter"
        left = self._laps_left(view)
        pick = "soft" if left <= 3 else "medium" if left <= 5 else "hard"
        if not view["rained"] and set(self._me(view)["compounds"]) == {pick}:
            pick = DRY[(DRY.index(pick) + 1) % 3]
        return pick

    # -- phases

    def _setup_tire(self, view, legal):
        return self._find(legal, tire="medium") or legal[0]

    def _red_flag_tire(self, view, legal):
        return self._find(legal, tire=self._tire_choice(view)) or legal[0]

    def _pit(self, view, legal):
        me = self._me(view)
        forced = self._find(legal, type="stay") is None
        left = self._laps_left(view)
        steps = view["pit_steps"]
        second = self._need_second(view)
        go = forced
        if not go:
            go = (
                (me["tire"] == "inter" and not view["wet"])
                or (me["tire"] in DRY and me["wear_rate"] > 1 and left >= 2)
                or (steps == 0 and left >= 2 and (me["wear"] >= 1 or second))
                or (steps <= 1 and left >= 2 and (me["wear"] >= me["life"] // 2 or second))
                or (second and left <= 2 and steps < 4)
            )
        if not go:
            return self._find(legal, type="stay")
        tire = self._tire_choice(view)
        fps = steps > 0 and self._find(legal, type="pit", tire=tire, fps=True) is not None
        return self._find(legal, type="pit", tire=tire, fps=fps)

    def _draw(self, view, legal):
        leading = view["lead_for_me"] > 0
        hand = view["hand"]
        if hand:
            worst = min(hand, key=lambda c: _card_value(c["id"], leading))
            if _card_value(worst["id"], leading) <= 1:
                return self._find(legal, type="swap", card=worst["id"])
        return self._find(legal, type="draw")

    def _discard(self, view, legal):
        leading = view["lead_for_me"] > 0
        worst = min(view["hand"], key=lambda c: _card_value(c["id"], leading))
        return self._find(legal, type="discard", card=worst["id"])

    def _defend(self, view, legal):
        return self._find(legal, type="defend")

    def _strategy_order(self, view, legal):
        me = self._me(view)
        lead = view["lead_for_me"]
        leader_scores = {"yellow_flag": 2, "green_flag": 1, "backmarkers": -1, "slipstream": -1}
        big = abs(lead) > 3

        def score(cid):
            s = leader_scores.get(cid, 0)
            if cid in ("safety_car", "red_flag") and big:
                s = -2
            if lead < 0:
                s = -s
            if cid in ("safety_car", "vsc") and me["tire"] and me["wear"] >= me["life"] - 1:
                s += 1
            wet_tire = me["tire"] == "inter"
            if cid == "rain":
                s += 1 if wet_tire else -1
            elif cid == "suns_out":
                s += -1 if wet_tire else 1
            return s

        ids = [c["id"] for c in view["pending"]["peek"]]
        want = sorted(ids, key=lambda c: -score(c))
        for a in legal:
            if a["order"] == want:
                return a
        names = {c["id"]: c["name"] for c in view["pending"]["peek"]}
        want_names = [names[c] for c in want]
        for a in legal:
            if [names[c] for c in a["order"]] == want_names:
                return a
        return legal[0]

    def _main(self, view, legal):
        me = self._me(view)
        t = view["turn"]
        plays = {a["card"] for a in legal if a["type"] == "play"}
        moves = {a["move"] for a in legal if a["type"] == "move"}
        info = {m["id"]: m for m in view["moves"]}
        lead = view["lead_for_me"]
        chasing, leading = lead < 0, lead > 0
        card_range = view["track"]["range"]
        rng = max([m["range"] for m in view["moves"] if m["kind"] == "overtake"], default=card_range)
        gap = abs(lead)
        last_lap = view["lap"] == view["laps"]
        rate = me["wear_rate"]

        def play(cid):
            return self._find(legal, type="play", card=cid)

        def move(mid):
            return self._find(legal, type="move", move=mid)

        def pull_cards():
            if "fastest_lap" in plays and (me["wear"] + 1 + rate < me["life"] or last_lap):
                return play("fastest_lap")
            if "perfect_start" in plays:
                return play("perfect_start")
            return None

        def pull_moves():
            return [m for m in moves if info[m]["kind"] == "pull"]

        def best_pull(options):
            if "undercut" in options:
                return "undercut"
            return max(options, key=lambda m: (info[m]["amount"] / max(info[m]["cost"], 0.5), info[m]["amount"]), default=None)

        if "race_engineer" in plays and t["cards_played"] <= 1:
            return play("race_engineer")
        if "strategy_call" in plays:
            return play("strategy_call")
        if "tire_management" in plays and me["wear"] >= 2:
            return play("tire_management")

        overtakes = [m for m in moves if info[m]["kind"] == "overtake"]
        over_info = [m for m in view["moves"] if m["kind"] == "overtake"]
        if chasing and overtakes:
            if "late_braking" in plays and not t["late_braking"] and gap <= card_range:
                return play("late_braking")
            return move(overtakes[0])
        free_move = not t["move_used"] and not t["move_blocked"]
        blocked_lap = bool({"vsc", "yellow_flag"} & set(view["lap_effects"]))
        if chasing and gap <= card_range and free_move and not blocked_lap and over_info:
            cost = min(m["cost"] for m in over_info)
            if "overtake_mode" in plays:
                return play("overtake_mode")
            if "late_braking" in plays and not t["late_braking"] and me["battery"] >= cost - 1:
                return play("late_braking")
        if chasing and gap > rng:
            c = pull_cards()
            if c:
                return c
        if chasing and gap > rng + 2:
            best = best_pull(pull_moves())
            if best:
                return move(best)
        if chasing:
            best = best_pull(pull_moves())
            if best and over_info:
                if me["battery"] - info[best]["cost"] + 1 >= min(m["cost"] for m in over_info):
                    return move(best)
        if leading and gap < 6:
            c = pull_cards()
            if c:
                return c
            options = pull_moves()
            if "defend" in [h["id"] for h in view["hand"]]:
                keep = []
                for m in options:
                    if gap + info[m]["amount"] <= rng + 3 and me["battery"] - info[m]["cost"] < 2:
                        continue
                    keep.append(m)
                options = keep
            best = best_pull(options)
            if best:
                return move(best)
        if "lift_and_coast" in plays and me["battery"] <= 1 and not moves:
            return play("lift_and_coast")
        return self._find(legal, type="end")
