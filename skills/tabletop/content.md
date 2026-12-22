# Adding content: drivers, tracks, cards

New content must be fair against everything that already exists, so it goes through the engine and the sweep, not just the HTML.

1. Add the entry to `games/<slug>/cards.js` with a unique `id`. Keep the file strict JSON inside `window.CARDS = ...;`. Reuse existing move kinds, abilities, and effects where possible, so the change is data only.
2. A genuinely new effect needs a registry handler in `engine/rules.py` (`MOVES`, `ABILITIES`, `RC_EFFECTS`, `PW_CARDS`), a test for its rule clause, and a line in `rulings.md` for anything ambiguous. `load_content` refuses an id with no handler, so a forgotten one fails at load.
3. Check that a driver's Strong and Weak types exist on some track (or are `WET`). The validator enforces this. In Lights Out a Weak of `none` is allowed, and a track type as a Weak costs a driver 12 to 15 points of win rate on those tracks, so use `WET` or `none`. A track's `chips` are what a Strong or Weak driver matches.
4. Use glossary words only, and make the text fit its card. Run `pdf <game>` and `check <game>`: no OVERFLOW, no banned terms.
5. Run the full sweep (`balance.md`). A new driver must pass against every other driver on every track. A new track must pass for every pairing and stay inside its pole and metric bands. `matchups()` generates the combinations, so a new entry is covered automatically.
6. Tune the new content's numbers (cost, Pull amount, Strong and Weak, range, pit loss), not the printed cards. If only the new content flags, only the new content moves.
7. Run at least one agent game featuring it, with the kid persona (`playtest.md`).
8. Print only the new cards: `pdf <game> --only id,id` writes `tmp/print/<slug>-cards.pdf`. A track's extra Race Control card is picked as `id@Track` (`track_limits@Lusail`); a bare id picks only the base card. Tag the new printed baseline (`<slug>-printed-v<X>`) once the user has printed and applied them.

Sweep cost grows with the roster: matchups are every driver pair times every track, so 6 drivers and 4 tracks is 60 cells. Use `--only` while tuning and a full run to confirm.
