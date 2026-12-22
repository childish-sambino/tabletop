"""Generic core shared by every game: dice, shuffles, content loading, and the game loop.

A game lives in games/<slug>/ and its engine/__init__.py exports this interface.

Module level names:
    NAME             display name
    PLAYERS          (min, max) player count
    HTML, PDF, DATA  filenames in the game folder (rules and layout page, print output, card data)
    BANNED_TERMS     {term: replacement}, old words the rules must no longer use
    THRESHOLDS       game-specific additions to the balance thresholds (see tabletop/balance.py)
    BOTS             {"heuristic": factory(seed)}, each bot has choose(view, legal, sample)
    load_content(game_dir, data_path=None) -> dict
                     reads the card data and validates it, raising ValueError that names the entry

class Game(content) with:
    matchups() -> [{"key": str, "options": dict, "sides": [str, ...]}]
                     every combination the balance sweep should cover
    setup(options, sides, seed, logging=False) -> state
    to_act(state) -> seat or None      None when the game is over
    legal_actions(state) -> [dict]
    action_text(state, action) -> str  unique among the legal actions, what players type
    apply(state, action)               mutates state
    view(state, seat) -> dict          everything that seat may know, nothing else
    render_view(view) -> str           the text a player (or agent) reads
    determinize(state, seat, rng) -> state
                                       a copy of the state with the hidden information (decks, the
                                       other hands) resampled consistently with what seat knows
    result(state) -> {"winner": seat, "metrics": {name: number or bool}}
    handout() -> str                   rules and card text as markdown for player agents

State is a plain JSON-serializable dict. Content (card data) is never stored in it. All randomness
goes through roll() and shuffle() so a seed replays a game exactly, and tests can put values in
state["rng"]["forced"] to control dice. Events go in state["log"] as {"lap": int, "text": str,
"to": None or seat}: None is public, a seat number is private to that seat.
"""

import functools
import html
import json
import random
import re
from html.parser import HTMLParser
from pathlib import Path

from . import ROOT


def resolve_game_dir(arg):
    p = Path(arg)
    if p.is_dir():
        return p.resolve()
    return ROOT / "games" / arg


_JS_DATA = re.compile(r"^\s*window\.CARDS\s*=\s*(.*);\s*$", re.DOTALL)


def load_js_data(path):
    """Read a cards.js file: `window.CARDS = <strict JSON>;`."""
    text = Path(path).read_text(encoding="utf-8")
    m = _JS_DATA.match(text)
    if not m:
        raise ValueError(f"{path}: expected 'window.CARDS = <json>;'")
    return json.loads(m.group(1))


@functools.lru_cache(maxsize=None)
def strip_html(text):
    return html.unescape(re.sub(r"<[^>]*>", "", text))


class _Markdown(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = []
        self.buf = []
        self.lists = []  # stack of ["ol"|"ul", count]
        self.marker = None
        self.heading = None
        self.skip = 0

    def _flush(self):
        text = "".join(self.buf)
        self.buf = []
        parts = [re.sub(r"\s+", " ", p).strip() for p in text.split("\n")]
        parts = [p for p in parts if p]
        if not parts:
            return
        indent = "   " * max(0, len(self.lists) - 1)
        first = True
        for p in parts:
            if self.heading:
                self.lines.append("")
                self.lines.append(self.heading + p)
                self.lines.append("")
            elif self.marker and first:
                self.lines.append(indent + self.marker + p)
            elif self.lists:
                self.lines.append(indent + "   " + p)
            else:
                self.lines.append(p)
                if p is parts[-1]:
                    self.lines.append("")
            first = False
        self.marker = None

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.skip += 1
        elif tag in ("h1", "h2"):
            self._flush()
            self.heading = "# " if tag == "h1" else "## "
        elif tag in ("p", "div"):
            self._flush()
        elif tag in ("ol", "ul"):
            self._flush()
            self.lists.append([tag, 0])
        elif tag == "li":
            self._flush()
            top = self.lists[-1] if self.lists else ["ul", 0]
            top[1] += 1
            self.marker = f"{top[1]}. " if top[0] == "ol" else "- "
        elif tag in ("b", "strong"):
            self.buf.append("**")
        elif tag == "br":
            self.buf.append("\n")

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip -= 1
        elif tag in ("h1", "h2"):
            self._flush()
            self.heading = None
        elif tag in ("p", "div", "li"):
            self._flush()
        elif tag in ("ol", "ul"):
            self._flush()
            if self.lists:
                self.lists.pop()
            if not self.lists:
                self.lines.append("")
        elif tag in ("b", "strong"):
            self.buf.append("**")

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def html_to_markdown(fragment):
    p = _Markdown()
    p.feed(fragment)
    p.close()
    p._flush()
    text = "\n".join(p.lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def _rng(state, extra=0):
    r = state["rng"]
    return random.Random(r["seed"] * 1_000_003 + r["n"] + extra)


def roll(state, sides=6):
    """Roll one die. Values in state["rng"]["forced"] are used first (the test hook)."""
    r = state["rng"]
    if r["forced"]:
        return r["forced"].pop(0)
    v = _rng(state).randint(1, sides)
    r["n"] += 1
    return v


def shuffle(state, items):
    """Shuffle a list in place from the state's seeded stream and return it."""
    _rng(state).shuffle(items)
    state["rng"]["n"] += 1
    return items


def new_rng(seed):
    return {"seed": seed, "n": 0, "forced": []}


def play_game(game, options, sides, bots, seed, logging=False):
    """Play a game to the end with one bot per seat and return the final state."""
    state = game.setup(options, sides, seed, logging=logging)
    return play_state(game, state, bots)


def play_state(game, state, bots):
    """Finish a game from any state. Forced single choices are taken without asking a bot."""
    while True:
        seat = game.to_act(state)
        if seat is None:
            return state
        legal = game.legal_actions(state)
        assert legal, f"no legal actions for seat {seat} in phase {state.get('phase')}"
        if len(legal) == 1:
            game.apply(state, legal[0])
            continue

        def sample(rng, snapshot=state, seat=seat):
            return game.determinize(snapshot, seat, rng)

        choice = bots[seat].choose(game.view(state, seat), legal, sample)
        assert choice in legal, f"bot chose an illegal action: {choice}"
        game.apply(state, choice)
