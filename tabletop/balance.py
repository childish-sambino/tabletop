"""Balance sweeps: play many bot games per matchup and compare win rates with explicit thresholds."""

import hashlib
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import ROOT
from .bots import make_bot
from .core import play_game, resolve_game_dir
from .loader import load

BATCH = 100

DEFAULTS = {
    "cell_warn": (0.95, 1.05),    # a matchup cell's win rate, as a share of the expected rate
    "cell_fail": (0.90, 1.10),
    "min_cell_n": 1000,           # a cell with fewer games is LOW-N, never PASS
    "side_fail": (0.94, 1.06),    # each driver (side) overall
    "seat_fail": (0.96, 1.04),    # each seat overall, an engine sanity check for symmetric games
    "skill_vs_random_min": 0.75,
    "skill_strong_band": (0.55, 0.80),
    "metric_bands": {},
    "card_play_rate_min": 0.0,
}


def wilson(w, n, z=1.96):
    """The Wilson score interval for w wins in n games."""
    if n == 0:
        return (0.0, 1.0)
    p = w / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def thresholds(module):
    t = dict(DEFAULTS)
    t.update(getattr(module, "THRESHOLDS", {}))
    return t


def game_seed(seed, key, rot, i):
    return int(hashlib.sha256(f"{seed}:{key}:{rot}:{i}".encode()).hexdigest()[:12], 16)


# ---------------------------------------------------------------- workers

_W = {}


def _init(game_dir, data, bot_names):
    module, game = load(game_dir, data)
    _W.update(module=module, game=game, bots=bot_names)
    _W["matchups"] = {m["key"]: m for m in game.matchups()}


def _run_batch(task):
    key, rot, i0, count, seed = task
    module, game, bot_names = _W["module"], _W["game"], _W["bots"]
    m = _W["matchups"][key]
    players = len(m["sides"])
    side_rot, bot_rot = rot % players, rot // players
    sides = m["sides"][side_rot:] + m["sides"][:side_rot]
    out = {"games": 0, "wins": {s: 0 for s in m["sides"]}, "seat_wins": [0] * players,
           "bot_wins": [0] * len(bot_names), "metrics": {}}
    for i in range(i0, i0 + count):
        gs = game_seed(seed, key, rot, i)
        bot_of = [(s + bot_rot) % len(bot_names) for s in range(players)]
        bots = [make_bot(module, game, bot_names[bot_of[s]], gs + s) for s in range(players)]
        state = play_game(game, m["options"], sides, bots, gs)
        r = game.result(state)
        w = r["winner"]
        out["games"] += 1
        out["wins"][sides[w]] += 1
        out["seat_wins"][w] += 1
        out["bot_wins"][bot_of[w]] += 1
        for k, v in r["metrics"].items():
            out["metrics"][k] = out["metrics"].get(k, 0) + float(v)
    return key, out


def _merge(into, part):
    into["games"] += part["games"]
    for s, w in part["wins"].items():
        into["wins"][s] = into["wins"].get(s, 0) + w
    into["seat_wins"] = [a + b for a, b in zip(into["seat_wins"], part["seat_wins"])]
    into["bot_wins"] = [a + b for a, b in zip(into["bot_wins"], part["bot_wins"])]
    for k, v in part["metrics"].items():
        into["metrics"][k] = into["metrics"].get(k, 0) + v


def _empty(sides, players, nbots):
    return {"games": 0, "wins": {s: 0 for s in sides}, "seat_wins": [0] * players,
            "bot_wins": [0] * nbots, "metrics": {}}


# ---------------------------------------------------------------- sweep

def sweep(game_arg, bot_names, n=2000, seed=1, jobs=None, data=None, only=None):
    """Run the sweep. Returns (report text, result dict)."""
    game_dir = resolve_game_dir(game_arg)
    module, game = load(game_dir, data)
    th = thresholds(module)
    started = time.time()
    jobs = jobs or os.cpu_count() or 1
    matchups = [m for m in game.matchups() if not only or only in m["key"]]
    if not matchups:
        raise SystemExit(f"no matchup matches '{only}'")
    players = len(matchups[0]["sides"])
    rotations = players * (players if len(set(bot_names)) > 1 else 1)
    per_rot = -(-n // rotations)
    total_per_cell = per_rot * rotations

    tasks = []
    for m in matchups:
        for rot in range(rotations):
            for i0 in range(0, per_rot, BATCH):
                tasks.append((m["key"], rot, i0, min(BATCH, per_rot - i0), seed))

    cells = {m["key"]: _empty(m["sides"], players, len(bot_names)) for m in matchups}
    if jobs == 1:
        _init(str(game_dir), str(data) if data else None, bot_names)
        for task in tasks:
            key, part = _run_batch(task)
            _merge(cells[key], part)
    else:
        with ProcessPoolExecutor(max_workers=jobs, initializer=_init,
                                 initargs=(str(game_dir), str(data) if data else None, bot_names)) as pool:
            for key, part in pool.map(_run_batch, tasks, chunksize=1):
                _merge(cells[key], part)

    result = analyze(module, game, matchups, cells, bot_names, th)
    result.update({"game": game_dir.name, "version": getattr(game, "version", ""), "bot_names": bot_names,
                   "n": total_per_cell, "seed": seed, "seconds": round(time.time() - started, 1)})
    return format_report(module, result, th), result


def _verdict(rate, n, th, expected):
    lo_f, hi_f = (expected * x for x in th["cell_fail"])
    lo_w, hi_w = (expected * x for x in th["cell_warn"])
    if n < th["min_cell_n"]:
        return "LOW-N"
    if rate < lo_f or rate > hi_f:
        return "FAIL"
    if rate < lo_w or rate > hi_w:
        return "WARN"
    return "PASS"


def _band_verdict(w, n, lo, hi, th):
    """PASS inside the band. Outside it, FAIL only if the whole 95% interval is outside and there are enough games."""
    rate = w / n if n else 0.0
    if lo <= rate <= hi:
        return "PASS"
    ci_lo, ci_hi = wilson(w, n)
    if n >= th["min_cell_n"] and (ci_lo > hi or ci_hi < lo):
        return "FAIL"
    return "WARN"


def _strength(name):
    """Bots from weakest to strongest: random, then a game's own bot, then Monte Carlo (more rollouts is stronger)."""
    if name == "random":
        return 0.0
    if name.startswith("mc"):
        return 2.0 + (int(name[2:]) / 1000 if name[2:].isdigit() else 0.0)
    return 1.0


def analyze(module, game, matchups, cells, bot_names, th):
    players = len(matchups[0]["sides"])
    expected = 1 / players
    res = {"expected": expected, "matchups": [], "sides": {}, "seats": [], "bots": [], "options": {},
           "play_rates": {}, "skill": None, "fail": 0, "warn": 0}

    def count(verdict):
        if verdict == "FAIL":
            res["fail"] += 1
        elif verdict in ("WARN", "LOW-N"):
            res["warn"] += 1

    pooled = _empty([], players, len(bot_names))
    side_tot = {}
    by_option = {}
    for m in matchups:
        c = cells[m["key"]]
        first = m["sides"][0]
        n = c["games"]
        w = c["wins"][first]
        rate = w / n if n else 0.0
        v = _verdict(rate, n, th, expected)
        count(v)
        res["matchups"].append({"key": m["key"], "side": first, "n": n, "wins": w, "rate": rate,
                                "ci": wilson(w, n), "verdict": v})
        _merge(pooled, c)
        for s, ws in c["wins"].items():
            t = side_tot.setdefault(s, [0, 0])
            t[0] += ws
            t[1] += n
        for k, val in m["options"].items():
            slot = by_option.setdefault(f"{k}={val}", _empty([], players, len(bot_names)))
            _merge(slot, c)

    for s, (w, n) in side_tot.items():
        rate = w / n
        lo, hi = (expected * x for x in th["side_fail"])
        v = _band_verdict(w, n, lo, hi, th)
        count(v)
        res["sides"][s] = {"n": n, "wins": w, "rate": rate, "ci": wilson(w, n), "verdict": v}
    total = pooled["games"]
    for seat, w in enumerate(pooled["seat_wins"]):
        rate = w / total
        lo, hi = (expected * x for x in th["seat_fail"])
        v = _band_verdict(w, total, lo, hi, th)
        count(v)
        res["seats"].append({"seat": seat, "n": total, "wins": w, "rate": rate, "ci": wilson(w, total), "verdict": v})
    if len(set(bot_names)) > 1:
        for i, name in enumerate(bot_names):
            w = pooled["bot_wins"][i]
            res["bots"].append({"bot": name, "n": total, "wins": w, "rate": w / total, "ci": wilson(w, total)})
        a, b = sorted(res["bots"][:2], key=lambda x: -_strength(x["bot"]))  # a is the stronger bot, however they were listed
        if "random" in bot_names:
            strong = a
            ok = strong["rate"] >= th["skill_vs_random_min"]
            res["skill"] = {"kind": "vs random", "bot": strong["bot"], "rate": strong["rate"],
                            "ok": ok, "need": f">= {th['skill_vs_random_min']:.0%}"}
        else:
            lo, hi = th["skill_strong_band"]
            res["skill"] = {"kind": "strong vs weak", "bot": a["bot"], "rate": a["rate"],
                            "ok": lo <= a["rate"] <= hi, "need": f"{lo:.0%} to {hi:.0%}"}
        if not res["skill"]["ok"]:
            res["warn"] += 1

    bands = th["metric_bands"]
    for opt, c in sorted(by_option.items()):
        n = c["games"]
        rows = []
        for name, (lo, hi) in bands.items():
            val = c["metrics"].get(name, 0.0) / n
            bad = (lo is not None and val < lo) or (hi is not None and val > hi)
            rows.append({"metric": name, "value": val, "lo": lo, "hi": hi, "verdict": "WARN" if bad else "PASS"})
            if bad:
                res["warn"] += 1
        res["options"][opt] = {"n": n, "metrics": rows,
                               "means": {k: v / n for k, v in c["metrics"].items() if not k.startswith(("drawn.", "played."))}}
    for k in pooled["metrics"]:
        if k.startswith("drawn."):
            cid = k[len("drawn."):]
            drawn = pooled["metrics"][k]
            played = pooled["metrics"].get("played." + cid, 0.0)
            rate = played / drawn if drawn else 0.0
            bad = rate < th["card_play_rate_min"]
            res["play_rates"][cid] = {"drawn": drawn, "played": played, "rate": rate, "verdict": "WARN" if bad else "PASS"}
            if bad:
                res["warn"] += 1
    return res


def _pct(x):
    return f"{x * 100:.1f}%"


def _ci(ci):
    return f"[{ci[0] * 100:.1f}, {ci[1] * 100:.1f}]"


def format_report(module, r, th):
    L = []
    L.append(f"Balance sweep: {module.NAME} v{r['version']} | bots {','.join(r['bot_names'])} | N={r['n']} per matchup | seed {r['seed']} | {r['seconds']}s")
    L.append("")
    L.append("Matchups (first side's win rate, Wilson 95% interval)")
    for m in r["matchups"]:
        L.append(f"  {m['key']:<42} n={m['n']:<6} {m['side']} {_pct(m['rate']):>6} {_ci(m['ci']):<16} {m['verdict']}")
    L.append("")
    L.append("Sides overall")
    for s, v in r["sides"].items():
        L.append(f"  {s:<12} n={v['n']:<7} {_pct(v['rate']):>6} {_ci(v['ci']):<16} {v['verdict']}")
    L.append("Seats")
    for v in r["seats"]:
        L.append(f"  Player {v['seat'] + 1:<5} n={v['n']:<7} {_pct(v['rate']):>6} {_ci(v['ci']):<16} {v['verdict']}")
    if r["bots"]:
        L.append("")
        L.append("Bots")
        for b in r["bots"]:
            L.append(f"  {b['bot']:<12} n={b['n']:<7} {_pct(b['rate']):>6} {_ci(b['ci'])}")
        s = r["skill"]
        L.append(f"  skill check ({s['kind']}): {s['bot']} wins {_pct(s['rate'])}, want {s['need']}: {'PASS' if s['ok'] else 'WARN'}")
    L.append("")
    L.append("Metrics per option value")
    for opt, o in r["options"].items():
        L.append(f"  {opt} (n={o['n']})")
        for row in o["metrics"]:
            lo = "" if row["lo"] is None else f">= {row['lo']}"
            hi = "" if row["hi"] is None else f"<= {row['hi']}"
            L.append(f"    {row['metric']:<14} {row['value']:>7.3f}  want {(lo + ' ' + hi).strip():<14} {row['verdict']}")
        extra = {k: v for k, v in o["means"].items() if k not in {x['metric'] for x in o["metrics"]}}
        L.append("    other means: " + ", ".join(f"{k} {v:.2f}" for k, v in extra.items()))
    if r["play_rates"]:
        L.append("")
        L.append(f"Card play rates (played / drawn, want >= {th['card_play_rate_min']:.0%})")
        for cid, v in r["play_rates"].items():
            L.append(f"  {cid:<16} {v['played']:>8.0f} / {v['drawn']:<8.0f} {_pct(v['rate']):>6}  {v['verdict']}")
    L.append("")
    L.append(f"Verdict: {r['fail']} FAIL, {r['warn']} WARN")
    return "\n".join(L) + "\n"


def cmd_sweep(args):
    module, _ = load(args.game, args.data)
    bots = args.bots.split(",")
    if len(bots) == 1:
        bots = bots * 2
    report, result = sweep(args.game, bots, n=args.n, seed=args.seed, jobs=args.jobs, data=args.data, only=args.only)
    print(report, end="")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = Path(args.out) if args.out else ROOT / "tmp" / "balance" / f"{resolve_game_dir(args.game).name}-{stamp}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"JSON: {out}")
    return 0


def cmd_sim(args):
    module, game = load(args.game)
    names = args.bots.split(",")
    sides = args.sides.split(",")
    options = json.loads(args.options) if args.options else game.matchups()[0]["options"]
    seed = args.seed
    bots = [make_bot(module, game, names[s % len(names)], seed + s) for s in range(len(sides))]
    state = play_game(game, options, sides, bots, seed, logging=True)
    lap = None
    for e in state["log"]:
        if e["lap"] != lap:
            lap = e["lap"]
            print(f"\n-- Lap {lap} --" if lap else "-- Setup --")
        print(("  [private to Player %d] " % (e["to"] + 1) if e["to"] is not None else "  ") + e["text"])
    r = game.result(state)
    print(f"\nWinner: Player {r['winner'] + 1} ({sides[r['winner']]})")
    print(json.dumps(r["metrics"]))
    return 0
