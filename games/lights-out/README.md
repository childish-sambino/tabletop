# Lights Out! (F1 battle card game)

A Pokémon-style F1 card game for the kids. The design brief is in [brief.md](brief.md).

Cards are data in `cards.js`. The rules page, race board, and card layout are in `lights-out.html`. `lights-out.pdf` is the print output.

## Rules version

The rules are at v0.6, tuned over 10 simulated kid-vs-adult playtest races. A set printed at v0.1 can be brought up to date with the pencil changes in `pencil-edits.md` and a reprinted rules page.

## Printing

Print the PDF on US Letter at 100% scale (no "fit to page"). Cards are 63×88 mm, the same size as Pokémon cards, so they fit Pokémon sleeves. Sleeve each one with an old Pokémon card behind it for stiffness.

Regenerate the PDF after editing the HTML:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer \
  --print-to-pdf="$PWD/lights-out.pdf" "file://$PWD/lights-out.html"
```
