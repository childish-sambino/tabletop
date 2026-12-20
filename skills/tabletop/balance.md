# Balance: is it fair?

Fair means the win comes from luck of the draw plus skill: playing the right cards in the right combination, taking the right risks, and playing the odds. A particular driver, seat, or card should not decide the game. The sweep measures that with bots. It can't tell if the game is fun.

## Commands

```sh
python3 -m tabletop sweep <game> --bots heuristic,heuristic --n 2000
python3 -m tabletop sweep <game> --bots heuristic,random --n 1000
python3 -m tabletop sweep <game> --bots mc8,heuristic --n 1000
python3 -m tabletop sweep <game> --bots mc8,mc8 --n 1000
```

A sweep runs on every core by default (`--jobs N` sets fewer), and a Monte Carlo sweep takes about 10 to 20 minutes, which ran a laptop's fans hard on battery. Before starting a full one, say how long it will take, and offer `--jobs 2` or so for running it quieter when the user is off power (it takes proportionally longer). The heuristic sweeps finish in seconds.

Add `--only KEY` for one matchup, `--data PATH` to try a changed `cards.js` without editing it, and `--jobs N`. Each run also writes JSON to `tmp/balance/`. Bots are `random`, `heuristic` (the game's own), and `mc<K>` (flat Monte Carlo with K determinized rollouts per action, playing out with the heuristic). A matchup is played over every seat rotation, and with two different bots over every bot rotation too, so seat and bot assignment cancel out.

## The bars

| Bar | Default | Why |
| --- | --- | --- |
| Cell (one matchup) | WARN outside 47.5-52.5%, FAIL outside 45-55% for 2 players | At N=2000 a cell's 95% interval is about +-2.2 points. The FAIL edge is more than 4 standard errors from 50%, so a FAIL is real. |
| Minimum cell games | 1000 | Under that a cell is LOW-N and never PASS. |
| Side (each driver or faction overall) | outside 47-53%: FAIL only if the whole 95% interval is outside the band and there are at least 1000 games, otherwise WARN | Pooled over many cells, so a tighter band is safe. A point estimate alone isn't enough: at 2000 games a fair game lands outside 47-53% about 7% of the time. |
| Seat | outside 48-52%: FAIL only if the whole 95% interval is outside the band and there are at least 1000 games, otherwise WARN | In a symmetric game a real seat edge is either an engine bug or a genuine first-player advantage. At 2000 games a fair game falls outside 48-52% about 7% of the time, and at 500 about 21%, so a WARN at those sizes is a cue to run more games. |
| Skill vs random | WARN under 75% | A heuristic that can't beat random means the bot or the engine is wrong, or the game is all luck. |
| Skill band, strong bot vs weak | WARN outside 55-80% | Skill should pay, but a kid can still win. Above 80% the game is solved by a good player. |
| Metric bands | per game, WARN only | Luck and shape gauges (see below). |
| Card play rate | WARN under 25% | A card that's drawn and rarely played is dead. |

For a game with N players the expected win rate is 1/N and the bands scale with it.

## Reading a report

1. Matchups: the first side's win rate and 95% interval per matchup. Look for any FAIL, and for one side that's WARN in many cells.
2. Sides overall, then seats. Seats are the engine sanity check: for a symmetric game a seat FAIL, which needs enough games to clear the noise, points at a bug or a first-player edge. A seat WARN means run more games (a bigger `--n`, or a mirror run of the same bot) before acting on it.
3. Bots: the skill checks, graded by bot strength (random, then the game's own bot, then `mc<K>`), whatever order you list them in. `mc8,heuristic` at 55-80% is healthy. Close to 50% means the Monte Carlo bot adds nothing (the game is mostly luck, or the rollout is too noisy).
4. Metrics per option value (per track): Lights Out uses pole win rate as its luck gauge (the qualifying winner winning should be at most 60%), lead changes (at least 1.5), comebacks (25-50% of races won by someone who trailed at halfway), and close finishes (at least 40% within 2 steps). Pick gauges like these for a new game.
5. Card play rates, and the final FAIL and WARN counts.

Metric bands only mean something for bots that play well, so judge them on `heuristic,heuristic` and `mc8,mc8` runs, not on `heuristic,random`.

## When something FAILs

1. Confirm with `mc8,mc8`. If a heuristic-only FAIL disappears under strong play, the bot was misplaying that driver, not the rules.
2. Change the new content first (the driver's cost or Pull, its Strong and Weak types, a track's range or pit loss), then the shared numbers (laps, card counts).
3. Iterate with `--n 500` and confirm at `--n 2000`.
4. If a printed set exists, report the finding and the lever. Don't change printed cards without the user's go-ahead.

## Record keeping

Append every full sweep to `games/<slug>/balance.md`: the rules version, date, commands, bots, N, the reports, and a short plain read of what passed and what flagged.

## What the sim can't tell you

Whether it's fun, whether the wording is clear, whether the pacing drags, and whether a strategy is boring to play. That's what agent playtests (`playtest.md`) are for. Ten agent games can't tell 55/45 from 50/50, and a sweep can't tell a dull dominant strategy from an interesting one.
