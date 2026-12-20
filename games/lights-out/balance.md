# Lights Out! balance sweeps

Newest first. See `skills/tabletop/balance.md` for the bars and how to read a report.

## v0.6 baseline (2026-12-20)

Rules version 0.6 as printed, no rule or card changes. Seed 1. Run from the repo root:

```sh
python3 -m tabletop sweep lights-out --bots heuristic,heuristic --n 2000
python3 -m tabletop sweep lights-out --bots heuristic,random --n 1000
python3 -m tabletop sweep lights-out --bots mc8,heuristic --n 1000
python3 -m tabletop sweep lights-out --bots mc8,mc8 --n 1000
```

`mc8` is flat Monte Carlo with K=8 determinized rollouts per legal action, playing out with the heuristic. A game takes about 1.4 s with one `mc8` player, so the Monte Carlo runs use N=1000 per matchup (the minimum for a non-LOW-N cell) and took 11.6 and 22 minutes on a busy 8-core machine.

### What passed and what got flagged

- **Fairness holds under strong play.** With `mc8,mc8` every cell, side, and seat is PASS and the only WARN is one dead card. Norris wins 50.7% at Silverstone and 51.4% at Melbourne.
- **Melbourne leans Piastri for the heuristic only.** `heuristic,heuristic` has Norris at 45.5% at Melbourne (WARN, inside the 45% FAIL edge). A repeat at N=10000 per cell (seed 7) gave 45.9%, so it is a stable result and not noise. It does not become a FAIL under `mc8,mc8` (51.4%, PASS) or `mc8,heuristic` (48.9%, PASS), so it most likely comes from the heuristic playing Norris worse at Melbourne, not from the rules (not confirmed).
- **Seats.** The `heuristic,heuristic` run has Player 1 at 51.0% and the N=10000 repeat has 49.9%. The `mc8,heuristic` run flagged seats at 47.0% and 53.0% (FAIL). With about 2000 games the seat band is only about 2 standard errors wide, the 20000-game heuristic run is dead even, and `mc8,mc8` is 50.0/50.0, so I read it as noise.
- **Skill pays little.** The heuristic beats random 99.7%. But `mc8` wins only 49.0% against the heuristic (want 55-80%, WARN). Flat Monte Carlo with K=8 adds nothing over the heuristic, so either the game is mostly luck at this depth or K=8 is too noisy. A bigger K and a better rollout policy are the next things to try before reading this as a rules problem.
- **Defend is a dead card for every bot.** It is played in 20.6% of draws for the heuristic, 13.5% in `mc8,heuristic`, and 9.7% in `mc8,mc8` (bar 25%). Two other cards, Overtake Mode (19.1%) and Lift and Coast (7.2%), flag only under heuristic play and are used 74-86% of the time by `mc8,mc8`. That looks like a heuristic valuation problem. Defend needs 2 battery and an opponent Overtake at a moment the player holds the card, and even strong play rarely finds it worth it.
- **Metric gauges all pass under strong play:** pole win rate 51-53%, lead changes 3.3-4.3, comebacks 37-39%, close finishes 46-54%. The only gauge miss is Silverstone close finishes at 36.8% for `heuristic,heuristic`. The `heuristic,random` metric WARNs mean nothing because random play wrecks the races.

Open questions for the user, with no rule changes made: whether Defend should be easier to use, and whether the Melbourne WARN is worth fixing in the heuristic (a bot change) before it is read as a Melbourne balance problem.

### Print note: the v0.6 rules page overflows

The overflow flag added to `lights-out.html` shows that page 1 (the rules) overflows its page by 50 CSS px (`scrollHeight` 1106, `clientHeight` 1056). The last line of the left column ("...and they aren't your move.") is clipped at the bottom edge. The committed `lights-out.pdf` has the same clip, so the printed rules page does too. `pdf lights-out` now writes a PDF with a red OVERFLOW flag on page 1 and `check` will fail on it. The committed PDF was left alone so it stays the printed baseline. The next rules-page reprint should trim the page before it is regenerated.

With the flag turned off, the `cards.js` refactor renders 0 differing pixels on all 8 pages against a PDF made from the original HTML.

### Report 1: `heuristic,heuristic`, N=2000

```
Balance sweep: Lights Out! v0.6 | bots heuristic,heuristic | N=2000 per matchup | seed 1 | 1.8s

Matchups (first side's win rate, Wilson 95% interval)
  norris vs piastri @ silverstone            n=2000   norris  49.7% [47.5, 51.9]     PASS
  norris vs piastri @ melbourne              n=2000   norris  45.5% [43.3, 47.7]     WARN

Sides overall
  norris       n=4000     47.6% [46.1, 49.1]     PASS
  piastri      n=4000     52.4% [50.9, 53.9]     PASS
Seats
  Player 1     n=4000     51.0% [49.5, 52.5]     PASS
  Player 2     n=4000     49.0% [47.5, 50.5]     PASS

Metrics per option value
  track=melbourne (n=2000)
    pole_won         0.474  want <= 0.6         PASS
    lead_changes     2.761  want >= 1.5         PASS
    comeback         0.420  want >= 0.25 <= 0.5 PASS
    close_finish     0.503  want >= 0.4         PASS
    other means: final_margin 2.57, penalties 0.00, overtakes 1.59, defends 1.32
  track=silverstone (n=2000)
    pole_won         0.491  want <= 0.6         PASS
    lead_changes     3.084  want >= 1.5         PASS
    comeback         0.455  want >= 0.25 <= 0.5 PASS
    close_finish     0.368  want >= 0.4         WARN
    other means: final_margin 2.94, penalties 0.01, overtakes 1.90, defends 1.50

Card play rates (played / drawn, want >= 25%)
  defend               5633 / 27370     20.6%  WARN
  fast_pit_stop        4323 / 12126     35.7%  PASS
  overtake_mode        3422 / 17921     19.1%  WARN
  fastest_lap         21022 / 22375     94.0%  PASS
  tire_management     13517 / 17252     78.4%  PASS
  lift_and_coast        696 / 9646       7.2%  WARN
  race_engineer       24296 / 24497     99.2%  PASS
  strategy_call       12568 / 12575     99.9%  PASS
  perfect_start        9987 / 11050     90.4%  PASS
  late_braking         3620 / 9415      38.4%  PASS

Verdict: 0 FAIL, 5 WARN
JSON: tmp/balance/lights-out-20261220-164518.json
```

### Report 2: `heuristic,random`, N=1000

```
Balance sweep: Lights Out! v0.6 | bots heuristic,random | N=1000 per matchup | seed 1 | 0.9s

Matchups (first side's win rate, Wilson 95% interval)
  norris vs piastri @ silverstone            n=1000   norris  50.2% [47.1, 53.3]     PASS
  norris vs piastri @ melbourne              n=1000   norris  49.9% [46.8, 53.0]     PASS

Sides overall
  norris       n=2000     50.0% [47.9, 52.2]     PASS
  piastri      n=2000     50.0% [47.8, 52.1]     PASS
Seats
  Player 1     n=2000     49.9% [47.7, 52.0]     PASS
  Player 2     n=2000     50.1% [48.0, 52.3]     PASS

Bots
  heuristic    n=2000     99.7% [99.3, 99.8]
  random       n=2000      0.4% [0.2, 0.7]
  skill check (vs random): heuristic wins 99.7%, want >= 75%: PASS

Metrics per option value
  track=melbourne (n=1000)
    pole_won         0.503  want <= 0.6         PASS
    lead_changes     1.495  want >= 1.5         WARN
    comeback         0.013  want >= 0.25 <= 0.5 WARN
    close_finish     0.176  want >= 0.4         WARN
    other means: final_margin 4.13, penalties 0.01, overtakes 0.32, defends 0.09
  track=silverstone (n=1000)
    pole_won         0.494  want <= 0.6         PASS
    lead_changes     1.590  want >= 1.5         PASS
    comeback         0.015  want >= 0.25 <= 0.5 WARN
    close_finish     0.144  want >= 0.4         WARN
    other means: final_margin 4.26, penalties 0.01, overtakes 0.38, defends 0.10

Card play rates (played / drawn, want >= 25%)
  defend                194 / 8953       2.2%  WARN
  fast_pit_stop        3214 / 7599      42.3%  PASS
  overtake_mode        3942 / 10743     36.7%  PASS
  fastest_lap          7898 / 10424     75.8%  PASS
  tire_management      7107 / 9737      73.0%  PASS
  lift_and_coast       1711 / 6819      25.1%  PASS
  race_engineer        9052 / 11357     79.7%  PASS
  strategy_call        4566 / 5643      80.9%  PASS
  perfect_start        3886 / 5209      74.6%  PASS
  late_braking         2116 / 5466      38.7%  PASS

Verdict: 0 FAIL, 6 WARN
JSON: tmp/balance/lights-out-20261220-164519.json
```

### Report 3: `mc8,heuristic`, N=1000

```
Balance sweep: Lights Out! v0.6 | bots mc8,heuristic | N=1000 per matchup | seed 1 | 695.1s

Matchups (first side's win rate, Wilson 95% interval)
  norris vs piastri @ silverstone            n=1000   norris  50.7% [47.6, 53.8]     PASS
  norris vs piastri @ melbourne              n=1000   norris  48.9% [45.8, 52.0]     PASS

Sides overall
  norris       n=2000     49.8% [47.6, 52.0]     PASS
  piastri      n=2000     50.2% [48.0, 52.4]     PASS
Seats
  Player 1     n=2000     47.0% [44.8, 49.2]     FAIL
  Player 2     n=2000     53.0% [50.8, 55.2]     FAIL

Bots
  mc8          n=2000     49.0% [46.8, 51.2]
  heuristic    n=2000     51.0% [48.8, 53.2]
  skill check (strong vs weak): mc8 wins 49.0%, want 55% to 80%: WARN

Metrics per option value
  track=melbourne (n=1000)
    pole_won         0.487  want <= 0.6         PASS
    lead_changes     2.245  want >= 1.5         PASS
    comeback         0.431  want >= 0.25 <= 0.5 PASS
    close_finish     0.544  want >= 0.4         PASS
    other means: final_margin 2.53, penalties 0.01, overtakes 0.90, defends 0.64
  track=silverstone (n=1000)
    pole_won         0.509  want <= 0.6         PASS
    lead_changes     2.289  want >= 1.5         PASS
    comeback         0.465  want >= 0.25 <= 0.5 PASS
    close_finish     0.499  want >= 0.4         PASS
    other means: final_margin 2.63, penalties 0.02, overtakes 0.98, defends 0.66

Card play rates (played / drawn, want >= 25%)
  defend               1304 / 9674      13.5%  WARN
  fast_pit_stop        2585 / 7010      36.9%  PASS
  overtake_mode        5042 / 10261     49.1%  PASS
  fastest_lap          9252 / 10184     90.8%  PASS
  tire_management      7842 / 9451      83.0%  PASS
  lift_and_coast       2336 / 6616      35.3%  PASS
  race_engineer       10258 / 10960     93.6%  PASS
  strategy_call        5147 / 5580      92.2%  PASS
  perfect_start        4587 / 5144      89.2%  PASS
  late_braking         2770 / 5184      53.4%  PASS

Verdict: 2 FAIL, 2 WARN
JSON: tmp/balance/lights-out-20261220-165655.json
```

### Report 4: `mc8,mc8`, N=1000

```
Balance sweep: Lights Out! v0.6 | bots mc8,mc8 | N=1000 per matchup | seed 1 | 1328.6s

Matchups (first side's win rate, Wilson 95% interval)
  norris vs piastri @ silverstone            n=1000   norris  50.7% [47.6, 53.8]     PASS
  norris vs piastri @ melbourne              n=1000   norris  51.4% [48.3, 54.5]     PASS

Sides overall
  norris       n=2000     51.0% [48.9, 53.2]     PASS
  piastri      n=2000     48.9% [46.8, 51.1]     PASS
Seats
  Player 1     n=2000     50.0% [47.9, 52.2]     PASS
  Player 2     n=2000     50.0% [47.8, 52.1]     PASS

Metrics per option value
  track=melbourne (n=1000)
    pole_won         0.532  want <= 0.6         PASS
    lead_changes     3.328  want >= 1.5         PASS
    comeback         0.365  want >= 0.25 <= 0.5 PASS
    close_finish     0.535  want >= 0.4         PASS
    other means: final_margin 2.69, penalties 0.03, overtakes 0.57, defends 0.46
  track=silverstone (n=1000)
    pole_won         0.509  want <= 0.6         PASS
    lead_changes     4.297  want >= 1.5         PASS
    comeback         0.388  want >= 0.25 <= 0.5 PASS
    close_finish     0.459  want >= 0.4         PASS
    other means: final_margin 2.87, penalties 0.01, overtakes 0.64, defends 0.51

Card play rates (played / drawn, want >= 25%)
  defend                975 / 10065      9.7%  WARN
  fast_pit_stop        3074 / 7675      40.1%  PASS
  overtake_mode        8121 / 9463      85.8%  PASS
  fastest_lap          7716 / 8915      86.6%  PASS
  tire_management      8084 / 9451      85.5%  PASS
  lift_and_coast       6656 / 8980      74.1%  PASS
  race_engineer        8532 / 9664      88.3%  PASS
  strategy_call        4062 / 4880      83.2%  PASS
  perfect_start        3959 / 4653      85.1%  PASS
  late_braking         4068 / 4731      86.0%  PASS

Verdict: 0 FAIL, 1 WARN
JSON: tmp/balance/lights-out-20261220-171903.json
```
