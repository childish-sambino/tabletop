# Printing

1. `python3 -m tabletop pdf <game>` writes the game's PDF from its HTML with headless Chrome (set `$CHROME` if Chrome isn't in the usual place).
2. `python3 -m tabletop check <game>` fails on any `OVERFLOW` flag (a page or card whose text doesn't fit gets a red border and an OVERFLOW label), fails on banned terms in the handout, and writes `tmp/print-check/<slug>/sheet.png` (a contact sheet) and `rules-1.png`. Read both images. The rules must fit one page.
3. Add `--against OLD.pdf` to compare page by page, pixel by pixel. Use it after a refactor that shouldn't change the print.
4. Print on US Letter at 100% scale, never "fit to page", so cards stay 63 x 88 mm.
5. Never send a file to a printer. Give the user the PDF path and `open <pdf>` only when asked.

`pdf <game> --only id,id` prints just those cards, with no rules page, for reprinting a few cards. `pdf <file.md>` makes a PDF from a markdown file (needs pandoc), for reference documents such as a pencil-edit list.

## Pencil edits for a printed set

When the rules change after a set was printed:

1. `git diff <slug>-printed-v<X> -- games/<slug>/cards.js games/<slug>/<slug>.html` against the newest printed tag.
2. Write `games/<slug>/pencil-edits.md` card by card in "cross out / write" form, with short additions, grouped by card type, with "No changes" lists. Reprint the rules page instead of editing it. Lights Out's `pencil-edits.md` is the example.
3. Check that every changed field in the diff has a line, and that every line maps to a change.
4. `pdf games/<slug>/pencil-edits.md` makes a reference PDF to read at the table while editing cards. It isn't for printing unless the user asks.
5. Tag the new baseline after the user finishes.

Keep changes pencil-able: number changes and crossings-out over new text. New cards are fine, but keep them few.
