"""The ref subcommand: referee a game turn by turn. The engine keeps all the state.

State files live in tmp/playtest/<slug>/<name>.json as {"options", "sides", "state"}. Seats are
1-based on the command line and 0-based inside.
"""

import json
import random
import re
import sys
from pathlib import Path

from . import ROOT
from .core import resolve_game_dir
from .loader import load


def _path(args):
    base = Path(args.dir) if args.dir else ROOT / "tmp" / "playtest" / resolve_game_dir(args.game).name
    return base / f"{args.name}.json"


def _save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _norm(text):
    return re.sub(r"\s+", " ", text.strip().lower()).rstrip(".")


def _events(state, seat, start):
    return [e["text"] for e in state["log"][start:] if e["to"] in (None, seat)]


def cmd_ref(args):
    module, game = load(args.game)
    path = _path(args)
    if args.action == "new":
        return _new(args, game, path)
    if not path.exists():
        print(f"no game named '{args.name}' ({path})", file=sys.stderr)
        return 2
    data = json.loads(path.read_text(encoding="utf-8"))
    state = data["state"]
    if args.action == "view":
        seat = args.seat - 1 if args.seat else game.to_act(state)
        if seat is None:
            seat = 0
        print(game.render_view(game.view(state, seat, choices=True)), end="")
        return 0
    if args.action == "act":
        return _act(args, game, path, data)
    if args.action == "log":
        print(_log(game, data, args.private), end="")
        return 0
    return 2


def _new(args, game, path):
    if path.exists():
        print(f"{path} already exists. Pick another name or delete it.", file=sys.stderr)
        return 2
    sides = args.sides.split(",")
    options = json.loads(args.options) if args.options else {}
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(2 ** 31)
    state = game.setup(options, sides, seed, logging=True)
    _save(path, {"options": options, "sides": sides, "state": state})
    print(f"Created {path}. Seed {seed}.")
    print(f"Next: Player {game.to_act(state) + 1} ({state['phase'].replace('_', ' ')})")
    return 0


def _act(args, game, path, data):
    state = data["state"]
    to_act = game.to_act(state)
    if to_act is None:
        print("The game is over.", file=sys.stderr)
        return 2
    seat = args.seat - 1
    legal = game.legal_actions(state)
    texts = [game.action_text(state, a) for a in legal]
    if seat != to_act:
        print(f"It is Player {to_act + 1}'s turn ({state['phase'].replace('_', ' ')}), not Player {args.seat}'s.", file=sys.stderr)
        print("Legal for Player %d:\n%s" % (to_act + 1, "\n".join("  " + t for t in texts)), file=sys.stderr)
        return 2
    want = _norm(args.text)
    for a, t in zip(legal, texts):
        if _norm(t) == want:
            start = len(state["log"])
            game.apply(state, a)
            _save(path, data)
            for e in _events(state, seat, start):
                print(e)
            nxt = game.to_act(state)
            print("Game over." if nxt is None else f"Next: Player {nxt + 1} ({state['phase'].replace('_', ' ')})")
            return 0
    print(f"Not a legal action for Player {args.seat} right now: '{args.text}'", file=sys.stderr)
    print("Legal actions:\n" + "\n".join("  " + t for t in texts), file=sys.stderr)
    return 2


def _log(game, data, private):
    state = data["state"]
    out = [f"# Game log: {' vs '.join(data['sides'])}", "",
           f"Options: `{json.dumps(data['options'])}`. Seed: {state['rng']['seed']}.", ""]
    lap = None
    for e in state["log"]:
        if e["to"] is not None and not private:
            continue
        if e["lap"] != lap:
            lap = e["lap"]
            out += ["", f"## Lap {lap}" if lap else "## Setup", ""]
        tag = f" (private to Player {e['to'] + 1})" if e["to"] is not None else ""
        out.append(f"- {e['text']}{tag}")
    if game.to_act(state) is None:
        r = game.result(state)
        out += ["", f"Winner: Player {r['winner'] + 1} ({data['sides'][r['winner']]})."]
    return "\n".join(out) + "\n"
