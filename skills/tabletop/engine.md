# Engine: rules as code

Every game has `games/<slug>/engine/` and every rule runs through it. Use Lights Out's `engine/` as the template: `rules.py` (state machine, registries, content validation), `view.py` (what a player sees, and the handout), `bots.py` (a heuristic bot), and `__init__.py` (the interface exports).

## The interface

The module docstring of `tabletop/core.py` is the spec. In short, `engine/__init__.py` exports `NAME`, `PLAYERS`, `HTML`, `PDF`, `DATA`, `BANNED_TERMS`, `THRESHOLDS`, `load_content`, `Game`, and `BOTS`. A `Game(content)` has `matchups`, `setup`, `to_act`, `legal_actions`, `action_text`, `apply`, `view`, `render_view`, `determinize`, `result`, and `handout`. `python3 -m tabletop` finds a game by its folder name and loads the engine from there.

## State

- State is a plain JSON dict. The referee saves it with `json.dumps`, and search copies it with `copy.deepcopy`. No classes, sets, or tuples in it.
- Content (card data) lives in the `Game`, never in state. State holds ids.
- All randomness goes through `roll(state)` and `shuffle(state, items)`. They derive each value from `state["rng"]` (a seed and a counter), so a seed replays a game exactly. A test puts values in `state["rng"]["forced"]` and the next rolls pop from it.
- Events go in `state["log"]` as `{"lap", "text", "to"}`. `to` is `None` for public events and a seat for private ones, such as a draw or a peek. Write each event with the printed card text, so a log shows what the players saw.
- Take a forced single choice automatically (Lights Out's `_auto`), so a player is only asked real questions.

## Views and hidden information

- `view(state, seat)` returns everything that seat may know and nothing else: its own hand, the other hands' sizes, the deck's size, public piles, and the events it may see. Never the other hands, the deck order, or another seat's peek.
- `render_view(view)` writes the board as text, with every card's printed text each time. Show the choices as exact action strings.
- `action_text` strings are what players type, so they must be unique among the legal actions. Dedupe look-alikes (two orderings that read the same).
- `determinize(state, seat, rng)` returns a state consistent with what `seat` knows, with the hidden cards reshuffled. Monte Carlo bots use it. If it only deep-copies, bots will cheat on hidden information.

## Registries and validation

Map each card id to a handler in a dict (`MOVES`, `RC_EFFECTS`, `PW_CARDS` in Lights Out). `load_content` checks that every id in `cards.js` has a handler and that every reference (a driver's Strong type, a track name) resolves, and raises a `ValueError` naming the entry. New data without code then fails loudly instead of doing nothing.

## Rulings

Every judgment call goes in `games/<slug>/rulings.md`, one line each, so the user can review them and fold the keepers into the rules page. A wrong ruling skews the sweep without anyone noticing.

## Tests

- One test per clause of the printed rules, built with `game.setup(...)` and then fields set directly. Lights Out's `tests/lo.py` has the helpers (`make`, `act`, `texts`) and `start_turn` is exported by `rules.py`.
- A random-bot fuzz (200 games) that checks invariants after every action: value ranges, card counts add up, action texts are unique, the game ends.
- Hidden-information tests: the rendered view and its JSON contain no card from another hand or the deck.
- A `determinize` test: it keeps what the seat knows, preserves the hidden multiset, and actually varies.
- A referee replay: record a bot game, replay its action texts through `ref act` (saving and loading each step), and compare the final state.
- Check a new guard by breaking the code it guards: copy the file aside, make the change, run the test and see it fail, copy the file back. Never use `git stash`.

## Speed

A heuristic game should take about 10 ms or less, because sweeps play hundreds of thousands and Monte Carlo plays rollouts inside every decision. Keep views cheap and avoid deep copies in `apply`.
