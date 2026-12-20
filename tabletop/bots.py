"""Generic bots: uniform random, and flat Monte Carlo over determinized rollouts.

A bot has choose(view, legal, sample) -> action. `sample(rng)` returns a state that is consistent
with what the bot knows (hidden information resampled), which Monte Carlo uses for its rollouts.
"""

import random

from .core import play_state


class RandomBot:
    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def choose(self, view, legal, sample=None):
        return self.rng.choice(legal)


class MonteCarloBot:
    """For each legal action, play k random determinizations to the end with rollout bots and keep the best."""

    def __init__(self, game, rollout_factory, k=8, seed=0):
        self.game = game
        self.rollout_factory = rollout_factory
        self.k = k
        self.rng = random.Random(seed)

    def choose(self, view, legal, sample):
        seat = view["me"]
        base = self.rng.randrange(2 ** 32)
        best, best_wins = legal[0], -1
        for ai, action in enumerate(legal):
            wins = 0
            for i in range(self.k):
                rng = random.Random(base + i)  # the same worlds for every action
                state = sample(rng)
                self.game.apply(state, action)
                bots = [self.rollout_factory(base + i + 7 * s) for s in range(2)]
                final = play_state(self.game, state, bots)
                wins += final["winner"] == seat
            if wins > best_wins:
                best, best_wins = action, wins
        return best


def make_bot(game_module, game, name, seed):
    if name == "random":
        return RandomBot(seed)
    if name == "mc" or (name.startswith("mc") and name[2:].isdigit()):
        k = int(name[2:]) if name[2:] else 8
        rollout = game_module.BOTS["heuristic"]
        return MonteCarloBot(game, rollout, k, seed)
    if name in game_module.BOTS:
        return game_module.BOTS[name](seed)
    raise SystemExit(f"unknown bot '{name}'. Try random, mc, mc<K>, or one of {', '.join(game_module.BOTS)}")
