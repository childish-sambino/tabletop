# Lights Out! (F1 battle card game)

A Pokémon-style F1 card game for the kids. `lights-out.html` is the single source: rules page, race board, and every card are rendered from the data arrays in its `<script>`. `lights-out.pdf` is the print output.

## Decisions so far

- 1v1 race, not a duel. A single gap token on a strip tracks who leads and by how much.
- One shared box set. No collecting, boosters or deck-building.
- 15–20 minute games (8 laps).
- Roster: the 2026 grid, plus legends (Senna, Schumacher, etc.) and recent drivers (Yuki Tsunoda, Daniel Ricciardo).
- Card art boxes are left blank so the kids can draw drivers and helmets.

## Rules version

The HTML is at v0.6, tuned over 10 simulated kid-vs-adult playtest races. A set printed at v0.1 can be brought up to date with the pencil changes in `pencil-edits.md` and a reprinted rules page.

## Printing

Print the PDF on US Letter at 100% scale (no "fit to page"). Cards are 63×88 mm, the same size as Pokémon cards, so they fit Pokémon sleeves. Sleeve each one with an old Pokémon card behind it for stiffness.

Regenerate the PDF after editing the HTML:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer \
  --print-to-pdf="$PWD/lights-out.pdf" "file://$PWD/lights-out.html"
```
