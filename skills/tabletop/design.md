# Design: from a brief to v0.1

## The brief

Copy `templates/brief.md` to `games/<slug>/brief.md` and fill every field with the user: theme, players (min and max), ages, play time, rounds or laps, components on hand, print format, tone and art, must-haves, and must-avoids. Ask rather than guess. The brief is the first thing a new session reads, so keep it current.

## v0.1 rules

- 5 or fewer turn steps, so they fit one quick-reference card. The whole rules sheet fits one page. If it doesn't, cut rules, not font size.
- One word per concept. Keep a glossary in the game's README, and put renamed words in the engine's `BANNED_TERMS` so `check` catches a stale one. Lights Out had "push" (move the token away) and "pull" (toward you), and every playtester mixed them up until the move was renamed Boost.
- Print the real numbers on the card. "Tire Life 30" with "each counter = 10" confused everyone. Print Tire Life 3.
- Kid-readable sentences. If an 8-year-old has to ask what a line means, rewrite it.
- Components from around the house: dice, coins, paperclips, pennies. Don't require a special token.
- Cards are 63 x 88 mm (Pokemon size, so they fit sleeves), 9 to a US Letter sheet, with blank cards and blank art boxes so kids can draw their own content. Copy Lights Out's print CSS (`@page`, `.sheet`, `.card`) and its split: card data in `cards.js`, layout and rules in the HTML.
- Pick an ending that comes down to the last lap. A game that's decided at the halfway point is a bad game.

## Player count

A 1v1 strip, like Lights Out's gap token, only works for two. For three or more, use per-player positions (a track for each player, or scores). The core handles any count: `PLAYERS = (min, max)`, seats are 0-based, and `matchups()` lists the side lineups to sweep. When a game supports 3 or more, a sweep rotates seats, so `seat_fail` in `balance.md` is the check for first-player advantage.

## Lights Out design lessons

Each of these was found in playtests and fixed in a later version. Check a new design against them.

- A leader who runs out of reach: if pulling away can't be answered, add an overtake range and a catch-up.
- A cap that turns into a comeback rule: the token stops at 6, so a pit stop when far behind is free. Players loved it, so it stayed, but check the numbers.
- A reaction card that always works kills attacks. Defend now costs 2 and refunds the attacker, so attacks are worth trying.
- Unlimited plays per turn makes huge combo turns. Cap at 3.
- Immunity abilities are no fun to play against. Ice Cold became "roll 2 dice and keep the higher".
- Dead cards clog the hand. Add an outlet: discard 1, draw 2.
- A bonus that applies to everything snowballs. Soft's Boost bonus applies to Boost only.
- A deck that runs out stalls the game. Reshuffle the discards.
- Free pits stack. Fast Pit Stop doesn't work under a Safety Car or VSC.

## Before the engine

Read the rules aloud once. List every place a player must choose a number, a target, or a timing, because each one becomes an action text in the engine. Then go to `engine.md`.
