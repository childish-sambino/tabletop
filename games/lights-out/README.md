# Lights Out! (F1 battle card game)

A Pokémon-style F1 card game for the kids. The design brief is in [brief.md](brief.md).

The cards are data in `cards.js`, while the rules page and race board are in `lights-out.html`, which also lays out every card from the data. `lights-out.pdf` is the print output.

## Rules version

The rules are at v0.6, tuned over 10 simulated kid-vs-adult playtest races. A set printed at v0.1 can be brought up to date with the pencil changes in `pencil-edits.md` and a reprinted rules page.

## Printed sets

- `lights-out-printed-v0.1`: the cards as first printed.
- `lights-out-printed-v0.6`: the v0.1 cards with the pencil edits, plus the reprinted v0.6 rules page.
- `lights-out-printed-v0.7`: v0.6 plus the Lusail and Las Vegas night tracks and their extra Race Control cards. The rules are still v0.6.
- `lights-out-printed-v0.8`: v0.7 plus the six Ferrari, Mercedes, and Alpine drivers. The rules are still v0.6.
- `lights-out-printed-v0.9`: the full v0.8 set reprinted with solid battery bolts and deeper colors, without the make-your-own cards. The wording is the same and the rules are still v0.6.

Future pencil lists diff against the newest tag.

## Printing

Print the PDF on US Letter at 100% scale (no "fit to page"). Cards are 63×88 mm, the same size as Pokémon cards, so they fit Pokémon sleeves. Sleeve each one with an old Pokémon card behind it for stiffness.

From the repo root, regenerate the PDF after editing the HTML or `cards.js`, then check it:

```sh
python3 -m tabletop pdf lights-out
python3 -m tabletop check lights-out
```

## Records

- [playtest/findings.md](playtest/findings.md): what the agent playtests found, version by version.
- [rulings.md](rulings.md): every call the engine makes where the printed rules are silent.
- [balance.md](balance.md): the balance sweeps.
