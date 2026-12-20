# tabletop

A toolkit and a Claude Code skill for making homemade card and board games: write a design brief, build a rules engine, playtest with bots and agents, check every combination for fairness, and print the cards. [Lights Out!](games/lights-out/README.md), a 1v1 F1 card game, is the first game.

Everything is Python standard library. There is nothing to install.

## Layout

```
tabletop/          the generic core: seeded dice on a JSON state, game loader,
                   referee CLI, bots, balance sweep, PDF tools
games/<slug>/      one folder per game
  brief.md           the design brief
  cards.js           card data (window.CARDS = strict JSON)
  <slug>.html        rules page, board, and card layout (prints to the PDF)
  engine/            the game's rules as code
  playtest/          agent playtest logs, findings, and the rules handouts
  rulings.md         every call the printed rules leave open
  balance.md         recorded balance sweeps
skills/tabletop/   the Claude Code skill and its docs and templates
tests/             unit tests
```

## Commands

Run these from the repo root. `<game>` is a folder name under `games/`.

- `python3 -m tabletop ref <game> new|view|act|log`: referee a game turn by turn. The engine keeps all the state, so players only see a `view`.
- `python3 -m tabletop sim <game> --sides a,b --options JSON --bots A,B`: play one game with logging on and print the log.
- `python3 -m tabletop sweep <game> --bots A,B --n 2000`: play thousands of games per matchup and report win rates against fairness thresholds.
- `python3 -m tabletop handout <game>`: print the rules and card text as the markdown that player agents read.
- `python3 -m tabletop pdf <game> [--only id,id]`: print the game's HTML to PDF with headless Chrome. `pdf <file.md>` makes a PDF from a markdown file (needs pandoc).
- `python3 -m tabletop check <game> [--against OLD.pdf]`: look for text overflow and renamed words, make a contact sheet, and compare the PDF pixel by pixel with an older one.

Run the tests with `python3 -m unittest discover -s tests`.

## The skill

Link the skill into another repo with:

```sh
ln -s ../../../tabletop/skills/tabletop .claude/skills/tabletop
```

Lights Out! is an unofficial fan project. It is not affiliated with Formula 1 or any team.

## License

MIT.
