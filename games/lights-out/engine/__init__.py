"""Lights Out! engine: the game interface described in tabletop/core.py."""

from .bots import HeuristicBot
from .rules import DATA_FILE, Game, load_content

NAME = "Lights Out!"
PLAYERS = (2, 2)
HTML = "lights-out.html"
PDF = "lights-out.pdf"
DATA = DATA_FILE

# Old words the printed rules no longer use. "push" vs "pull" confused every early player.
BANNED_TERMS = {
    "push": "say 'move the token' or 'Boost'",
    "damage": "say 'wear counter'",
}

THRESHOLDS = {
    "metric_bands": {
        "pole_won": (None, 0.60),
        "lead_changes": (1.5, None),
        "comeback": (0.25, 0.50),
        "close_finish": (0.40, None),
    },
    "card_play_rate_min": 0.25,
}

BOTS = {"heuristic": HeuristicBot}

__all__ = ["BANNED_TERMS", "BOTS", "DATA", "Game", "HTML", "NAME", "PDF", "PLAYERS", "THRESHOLDS", "load_content"]
