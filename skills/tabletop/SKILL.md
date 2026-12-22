---
name: tabletop
description: Design, playtest, balance, and print homemade tabletop card and board games with the tabletop repo, from a design brief (theme, player count, ages, play time) to a printable PDF. Use when making a new game, changing a game's rules or cards, adding content such as drivers, tracks, or cards, checking every combination for fairness, running simulated or agent playtests, explaining how to play a game, or making a fresh print and a pencil-edit list for a set that's already printed. Lights Out, an F1 card game, is the worked example.
---

# Tabletop

A toolkit for homemade card and board games. The engine owns all game state, bots play thousands of games to check fairness, agents playtest for clarity and fun, and headless Chrome prints the cards. Run every command from the tabletop repo root with `python3 -m tabletop ...`. It's stdlib-only Python, so there's nothing to install.

## Where things are

```
tabletop/         core: seeded dice, game loader, referee, bots, balance sweep, PDF tools
games/<slug>/     one folder per game
  brief.md          the design brief (templates/brief.md)
  cards.js          card data, window.CARDS = strict JSON
  <slug>.html       rules page, board, and card layout; prints to <slug>.pdf
  engine/           the rules as code (interface in tabletop/core.py)
  playtest/         player-brief.md, findings.md, logs/g<N>.md, rules/v<X>.md handouts
  rulings.md        every call the printed rules leave open
  balance.md        recorded sweeps, newest first
  pencil-edits.md   changes for an already printed set
skills/tabletop/  this skill: design.md, engine.md, balance.md, playtest.md, content.md, print.md, templates/
tests/            unit tests (python3 -m unittest discover -s tests)
```

## Commands

- `ref <game> new <name> --sides a,b --options JSON [--seed N]`, then `ref <game> view <name> [--seat N]`, `ref <game> act <name> --seat N "<action text>"`, and `ref <game> log <name> [--private]`: referee a game turn by turn.
- `sim <game> --sides a,b --options JSON --bots A,B`: one bot game, with its log.
- `sweep <game> --bots A,B [--n 2000] [--only KEY]`: win rates per matchup against thresholds. Bots are `random`, `heuristic`, and `mc<K>`.
- `handout <game>`: the rules and card text as markdown, for player agents.
- `pdf <game> [--only id,id]`, `pdf <file.md>`, and `check <game> [--against OLD.pdf]`: print and verify.

## The loop

1. Brief: fill `templates/brief.md` into `games/<slug>/brief.md` with the user. Ask for theme, players, ages, play time, and components on hand. See `design.md`.
2. v0.1 design: rules on one page, 5 or fewer turn steps, cards as data, the print layout. `design.md`.
3. Engine and tests: a registry per card effect, one test per printed rule clause, `rulings.md` for every call. `engine.md`.
4. Sim sanity: random-bot fuzz with invariants, then a first `sweep`. A heuristic that can't beat random 75% of the time means the bot or the engine is wrong.
5. Agent playtests and revisions: fresh player agents, the referee CLI, then a revision. `playtest.md`.
6. Full sweep: every combination, `mc8` confirmation of any FAIL, recorded in `balance.md`. `balance.md` here covers the bars.
7. Print: `pdf`, `check`, read the sheets. Pencil list for a printed set. `print.md`.

Adding drivers, tracks, or cards to an existing game: `content.md`.

## Hard rules

- The engine owns all state. Never referee from memory or track tokens by hand. Agents see only `view` output and the handout.
- Never send anything to a printer. Make the PDF, give the user its path, and `open` it only when asked.
- The repo is public. Use made-up names for personas and examples. No family names, addresses, local paths, or emails.
- Respect printed sets. A tag `<slug>-printed-v<X>` marks what was printed. Don't move it, and diff against it for pencil edits.
- Player agents run on Sonnet, never Fable. Tell each that its caller is Quad, the top-level agent loop, and to say "Quad" when it refers to its caller in a message back.
- The sim decides fairness. Agents judge clarity and fun. Ten agent games can't tell 55/45 from 50/50, and a bot sweep can't tell if a card is boring.
- Don't change a game's rules or cards to fix a sweep result without the user's go-ahead when a set is already printed. Report the flag and the lever instead.

## Explaining a game to the user

Run `handout <game>`, read it, and summarize the turn steps in a few lines. Then say what wins. Offer a bot demo with `sim` if they want to see a race.

## Games so far

- `lights-out`: 1v1 F1 race, 8 laps, a gap token on a strip. Eight drivers and four tracks. Its `engine/` is the template for new engines.
