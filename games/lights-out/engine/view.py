"""What a player may see: the view dict, its text rendering, and the handout for player agents."""

import re
from pathlib import Path

from tabletop.core import html_to_markdown, strip_html

from .rules import DRY, MOVES, steps_lost

GAME_DIR = Path(__file__).resolve().parent.parent


def build_view(g, state, seat, choices=False):
    track = g.tracks[state["track"]]
    opp = 1 - seat
    leader = state["leader"]
    players = []
    for s, p in enumerate(state["players"]):
        tire = p["tire"]
        compounds = list(p["compounds"])
        if s != seat and state["phase"] == "setup_tire":
            tire, compounds = None, []  # starting tires are secret until both are picked
        players.append({
            "seat": s, "name": g.name(state, s), "driver": p["driver"],
            "driver_name": g.drivers[p["driver"]]["name"],
            "tire": tire, "tire_name": g.tires[tire]["name"] if tire else None,
            "life": g.tire_life(state, s) if tire else None,
            "wear_rate": g.wear_rate(state, s) if tire else None,
            "wear": p["wear"], "battery": p["battery"], "hand_size": len(p["hand"]),
            "compounds": compounds, "worn": p["worn"], "punctured": p["punctured"],
        })
    me = state["players"][seat]
    rc = g.rc[state["rc_current"]] if state["rc_current"] else None
    known = state["rc"][: state["rc_known"][seat]]
    pend = None
    pending = state["pending"]
    if state["phase"] == "strategy_order" and pending["seat"] == seat:
        pend = {"peek": [{"id": c, "name": g.rc[c]["name"]} for c in pending["peek"]]}
    elif state["phase"] == "defend" and state["actor"] == seat:
        pend = {"attacker": pending["attacker"], "attacker_name": g.name(state, pending["attacker"]),
                "move": g._driver_move(state, pending["attacker"], pending["move"])["name"], "cost": pending["cost"]}
    cost_now = g.pit_cost(state, False)
    cost_fps = g.pit_cost(state, True)
    d = g.drivers[me["driver"]]
    moves = [{"id": "boost", "name": "Boost", "cost": 1, "kind": "pull", "amount": g.boost_pull(state, seat),
              "text": "Every driver has Boost."}]
    for m in d["moves"]:
        moves.append({"id": m["id"], "name": m["name"], "cost": g.move_cost(state, seat, m["id"]),
                      "kind": m["kind"], "amount": g.pull_amount(state, seat, m) if m["kind"] == "pull" else None,
                      "range": track["range"] + MOVES[m["id"]].get("extra_range", 0), "text": m["text"]})
    turn = state["turn"] if state["turn"] and state["turn"]["seat"] == seat else None
    events = []
    if state["logging"]:
        events = [e["text"] for e in state["log"][state["mark"][seat]:] if e["to"] in (None, seat)]
    v = {
        "me": seat, "phase": state["phase"], "to_act": g.to_act(state),
        "lap": state["lap"], "laps": state["laps"],
        "track": {"id": track["id"], "name": track["name"], "range": track["range"], "pit": track["pit"], "chips": list(track["chips"])},
        "wet": state["wet"], "rained": state["rained"], "lap_effects": list(state["lap_effects"]),
        "rc_current": {"id": rc["id"], "name": rc["name"], "text": strip_html(rc["text"])} if rc else None,
        "rc_known": [{"id": c, "name": g.rc[c]["name"]} for c in known],
        "rc_left": len(state["rc"]), "pw_left": len(state["pw"]),
        "pw_discard": [{"id": c, "name": g.pw[c]["name"]} for c in state["pw_discard"]],
        "leader": leader, "lead": state["lead"],
        "lead_for_me": 0 if leader is None else (state["lead"] if leader == seat else -state["lead"]),
        "players": players,
        "hand": [{"id": c, "name": g.pw[c]["name"], "when": g.pw[c]["when"], "text": g.card_text(c)} for c in me["hand"]],
        "turn": dict(turn) if turn else None,
        "pending": pend,
        "pit_cost_now": cost_now,
        "pit_steps": steps_lost(state, seat, cost_now) if leader is not None else 0,
        "pit_steps_fps": steps_lost(state, seat, cost_fps) if leader is not None else 0,
        "fps_ok": g._fps_ok(state, seat),
        "move_costs": {m["id"]: m["cost"] for m in moves},
        "moves": moves,
        "driver": {"id": d["id"], "name": d["name"], "num": d["num"], "team": d["team"],
                   "ability": dict(d["ability"]), "strong": d["strong"], "weak": d["weak"]},
        "opponent": players[opp],
        "events": events,
        "choices": [],
    }
    if choices and v["to_act"] == seat:
        v["choices"] = [{"text": g.action_text(state, a), "note": g.action_note(state, a)} for a in g.legal_actions(state)]
    return v


_PHASES = {
    "setup_tire": "choosing a starting tire", "pit": "deciding on a pit stop", "draw": "drawing",
    "main": "playing cards and a move", "strategy_order": "ordering Race Control cards",
"discard": "discarding down to 5 cards",
    "red_flag_tire": "choosing a Red Flag tire", "over": "game over",
}


def _dots(n):
    return f"{n}⚡"


def render_view(v):
    me = v["players"][v["me"]]
    opp = v["opponent"]
    lines = [f"You are Player {v['me'] + 1} ({me['driver_name']})."]
    weather = "WET" if v["wet"] else "DRY"
    if v["phase"] == "setup_tire":
        lines.append(f"=== Race start: {v['track']['name']} ({v['laps']} laps) · Overtake Range {v['track']['range']} · Pit Loss {v['track']['pit']} · track types {', '.join(v['track']['chips'])} ===")
    else:
        lines.append(f"=== Lap {v['lap']} of {v['laps']} · {v['track']['name']} · {weather} · Overtake Range {v['track']['range']} · Pit Loss {v['track']['pit']} ===")
    if v["rc_current"]:
        rc = v["rc_current"]
        lines.append(f'Race Control this lap: {rc["name"]}: "{rc["text"]}"')
    if v["events"]:
        lines.append("")
        lines.append("Since your last turn:")
        lines += [f"  - {e}" for e in v["events"]]
    lines.append("")
    if v["leader"] is None:
        lines.append("Token: not placed yet. Qualifying sets pole.")
    elif v["leader"] == v["me"]:
        lines.append(f"Token: you lead by {v['lead']} (on your {v['lead']}). {opp['name']} is chasing.")
    else:
        extra = " The token is inside the Overtake Range." if v["lead"] <= v["track"]["range"] else " The token is outside the Overtake Range."
        lines.append(f"Token: {opp['name']} leads by {v['lead']} (on {opp['name']}'s {v['lead']}). You are chasing.{extra}")
    lines.append(_player_line("You", me, True))
    lines.append(_player_line(opp["name"], opp, False))
    lines.append(f"Race Control cards left: {v['rc_left']}. Pit Wall cards left: {v['pw_left']}"
                 + (f"; discarded: {', '.join(c['name'] for c in v['pw_discard'])}" if v["pw_discard"] else "") + ".")
    if v["rc_known"]:
        lines.append("You know the next Race Control card(s), in order: " + ", ".join(c["name"] for c in v["rc_known"]) + ".")
    lines.append("")
    lines.append("Your hand:" if v["hand"] else "Your hand: empty")
    for c in v["hand"]:
        lines.append(f'  - {c["name"]} ({c["when"]}): {c["text"]}')
    d = v["driver"]
    lines.append("")
    lines.append(f"Your driver: {d['name']} #{d['num']}. Ability, {d['ability']['name']}: {d['ability']['text']}")
    for m in v["moves"]:
        what = f"Pull {m['amount']}" if m["kind"] == "pull" else "Overtake"
        lines.append(f"  - {m['name']}: {_dots(m['cost'])} now, {what}. {m['text']}")
    lines.append(f"  Strong: {d['strong']}. Weak: {d['weak']}.")
    if v["phase"] in ("pit", "draw", "main", "strategy_order", "defend", "discard") and v["turn"]:
        t = v["turn"]
        status = f"This turn: {t['cards_played']} of 3 cards played, move {'used' if t['move_used'] else 'not used yet'}"
        if t["move_blocked"]:
            status += " (blocked by Lift and Coast)"
        if t["late_braking"]:
            status += ", Late Braking is on"
        if t["pitted"]:
            status += ", you pitted this turn"
        lines.append(status + ".")
    if v["phase"] == "pit":
        steps = v["pit_steps"]
        lines.append(f"A pit stop now costs {v['pit_cost_now']}, which moves the token {steps} step{'s' if steps != 1 else ''} toward your opponent"
                     + (f" ({v['pit_steps_fps']} with Fast Pit Stop)." if v["fps_ok"] else "."))
    if v["pending"] and "peek" in v["pending"]:
        lines.append("Top Race Control cards, in order: " + ", ".join(c["name"] for c in v["pending"]["peek"]) + ". Put them back in the order you want.")
    if v["pending"] and "attacker" in v["pending"]:
        p = v["pending"]
        lines.append(f'{p["attacker_name"]} says "Overtake!" with {p["move"]} (paid {_dots(p["cost"])}).')
    lines.append("")
    if v["choices"]:
        lines.append("Your choices now:")
        for c in v["choices"]:
            lines.append(f"  {c['text']}" + (f"  {c['note']}" if c["note"] else ""))
    elif v["phase"] == "over":
        lines.append("The race is over.")
    else:
        # A pending Defend is not named: its being asked at all would show the defender holds one.
        what = "" if v["phase"] == "defend" else f" ({_PHASES.get(v['phase'], v['phase'])})"
        lines.append(f"Waiting on Player {v['to_act'] + 1}{what}.")
    return "\n".join(lines) + "\n"


def _player_line(label, p, mine):
    if p["tire"]:
        tire = f"{p['tire_name']} tire, wear {p['wear']}/{p['life']}"
    else:
        tire = "tire not shown yet" if not mine else "no tire yet"
    s = f"{label} ({p['driver_name']}): {tire}, battery {p['battery']}/4⚡"
    if mine:
        s += f", {len(p['compounds'])} dry compound{'s' if len(p['compounds']) != 1 else ''} used"
    else:
        s += f", {p['hand_size']} Pit Wall card{'s' if p['hand_size'] != 1 else ''} in hand"
    if p["worn"]:
        s += ", tires worn out (must pit)"
    if p["punctured"]:
        s += ", puncture (must pit)"
    return s + "."


# ---------------------------------------------------------------- handout

def _html(g):
    return (GAME_DIR / "lights-out.html").read_text(encoding="utf-8")


def build_handout(g):
    html = _html(g)
    rules = html.split("<!-- PAGE 1: RULES -->")[1].split("<!-- PAGE 2: RACE BOARD -->")[0]
    rules = re.sub(r"<h1>.*?</h1>", "", rules, flags=re.S)
    rules = rules.replace('<span id="version"></span>', g.version)
    board = html.split("<!-- PAGE 2: RACE BOARD -->")[1]
    help_text = re.search(r'<div class="help">(.*?)</div>', board, re.S).group(1)
    ref = re.search(r"function refCard\(\) \{\s*return `(.*?)`;\s*\}", html, re.S).group(1)

    out = [f"# Lights Out! v{g.version}", ""]
    out.append(html_to_markdown(rules).rstrip())
    out += ["", "## The race board", "", html_to_markdown(help_text).rstrip(), ""]
    out.append("The gap strip, from Player 2's end to Player 1's end: `6 5 4 3 2 1 | middle (not a space) | 1 2 3 4 5 6`.")
    out += ["", "## Cards in the box", "", "### Drivers", ""]
    for d in g.content["drivers"]:
        out.append(f"- **{d['name']} #{d['num']}** ({d['team']}). Strong: {d['strong']}. Weak: {d['weak']}.")
        out.append(f"  - Ability, {d['ability']['name']}: {strip_html(d['ability']['text'])}")
        for m in d["moves"]:
            out.append("  - " + _move_line(m))
    out += ["", "### Tracks", ""]
    for t in g.content["tracks"]:
        out.append(f"- **{t['name']}** ({t['gp']}): types {', '.join(t['chips'])}; {t['laps']} laps; Pit Loss {t['pit']}; "
                   f"Overtake Range {t['range']}. {strip_html(t['rule'])} {strip_html(t['flavor'])}")
    out += ["", "### Tires (two of each)", ""]
    for t in g.content["tires"]:
        out.append(f"- **{t['name']}**, Tire Life {t['life']}: {strip_html(t['text'])}")
    out += ["", "### Race Control (face down, one flipped each lap)", ""]
    for c in g.content["raceControl"]:
        tag = " **Mistake.**" if c.get("mistake") else ""
        extra = f" Extra card: only added at {c['extra']}." if c.get("extra") else ""
        out.append(f"- **{c['name']}** x{c.get('n', 1)}:{tag} {strip_html(c['text'])}{extra}")
    out += ["", "### Pit Wall (face down, drawn)", ""]
    for c in g.content["pitWall"]:
        out.append(f"- **{c['name']}** x{c.get('n', 1)} ({c['when']}): {strip_html(c['text'])}")
    out += ["", "### Quick reference (two copies)", "", html_to_markdown(ref).rstrip(), ""]
    return "\n".join(out)


def _move_line(m):
    what = f"Pull {m['amount']}" if m["kind"] == "pull" else "Overtake"
    return f"Move, {m['name']} ({m['cost']}⚡, {what}): {strip_html(m['text'])}"
