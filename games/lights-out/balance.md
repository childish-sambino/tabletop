# Lights Out! balance sweeps

Newest first. See `skills/tabletop/balance.md` for the bars and how to read a report.

## Ferrari, Mercedes, and Alpine drivers (2026-12-22)

Rules v0.6 and the printed cards unchanged. Six drivers added: 28 pairings on 4 tracks, 112 cells.

```sh
python3 -m tabletop sweep lights-out --bots heuristic,heuristic --n 2000 --seed 2
python3 -m tabletop sweep lights-out --bots mc4,mc4 --n 40
```

`mc4` at 40 races a cell is LOW-N per cell, so read it by driver (1120 races each, about +-3 points). It took about 25 minutes.

| Driver | heuristic | mc4 |
| --- | --- | --- |
| Norris | 47.2% | 49.4% |
| Piastri | 49.4% | 48.3% |
| Hamilton | 51.3% | 53.1% |
| Leclerc | 51.7% | 49.4% |
| Russell | 48.9% | 50.6% |
| Antonelli | 47.9% | 52.1% |
| Gasly | 52.0% | 49.2% |
| Colapinto | 51.6% | 47.9% |

No driver or seat FAILs in either run. Hamilton is WARN under `mc4`, 0.1 over the 53% line.

The heuristic run has 13 cell FAILs of 112, the widest at 57.8%. Each was rerun with `mc4` at 400 races (about +-5 points). Nine came back inside 45-55%. Of the other four, three are Antonelli against Gasly (Silverstone, Melbourne, and Lusail), where the bots disagree about who is favored: Gasly for the heuristic, Antonelli at 55.5-57.0% for `mc4`. Hamilton at Silverstone is the only lean both bots show: 57.5% against Norris and 55.2% against Antonelli under `mc4`. He has no wet weakness and Silverstone has the extra Rain! card. The lever, if it matters at the table, is his Weak or Hammer Time.

What the tuning found:

- A track type as a Weak is worth 12 to 15 points on those tracks. New drivers use WET or none.
- A 1⚡ Defend for Gasly was worth about 12 points to the heuristic, and so was +1⚡ for skipping a move for Antonelli. Both were replaced.
- An Overtake that reaches 1 space past the range is worth about 5 points, which its 2 wear counters pay back.
- Most small extras on a move (1 wear, 1 more Pull) are worth 1 or 2 points.

A cold read by one fresh agent (12 questions) led to clearer text on Send It, Energy Saver, and From the Back. No full agent game has been played with these drivers yet.

## Night tracks: Lusail and Las Vegas (2026-12-21)

Rules v0.6 unchanged. Two tracks added as data only, each with one extra Race Control card that already exists: Lusail (FAST, NIGHT, pit 4, range 3, extra Track Limits) and Las Vegas (STREET, NIGHT, pit 3, range 3, extra Slipstream). NIGHT matches no driver's Strong or Weak, so it's only a label. Seed 1.

```sh
python3 -m tabletop sweep lights-out --bots heuristic,heuristic --n 2000
python3 -m tabletop sweep lights-out --bots mc8,mc8 --n 1000 --only lusail
python3 -m tabletop sweep lights-out --bots mc8,mc8 --n 1000 --only las_vegas
```

| Track | heuristic, Norris | mc8, Norris | mc8 seats (P1/P2) | mc8 lead changes | mc8 close finishes |
| --- | --- | --- | --- | --- | --- |
| Lusail | 48.0% PASS | 50.0% [46.9, 53.1] PASS | 50.4 / 49.6 | 4.9 | 47.8% |
| Las Vegas | 46.8% WARN | 47.7% [44.6, 50.8] PASS | 48.1 / 51.9 | 4.4 | 49.8% |

0 FAIL in every run. Las Vegas leans Piastri (Strong: STREET) for the heuristic the way Melbourne does, and the mc8 interval includes 50%. Both new tracks miss the 40% close-finish gauge for the heuristic (37.1% and 38.7%), as Silverstone already did, and pass it under mc8. The only mc8 WARN on each track is Defend's play rate, the dead card noted in the baseline. Each mc8 run took about 18 minutes.

## v0.6 baseline (2026-12-20)

Rules version 0.6 as printed, no rule or card changes. Seed 1. Run from the repo root:

```sh
python3 -m tabletop sweep lights-out --bots heuristic,heuristic --n 2000
python3 -m tabletop sweep lights-out --bots heuristic,random --n 1000
python3 -m tabletop sweep lights-out --bots mc8,heuristic --n 1000
python3 -m tabletop sweep lights-out --bots mc8,mc8 --n 1000
```

`mc8` is flat Monte Carlo with K=8 determinized rollouts per legal action, playing out with the heuristic. A game takes about 1.4 s with one `mc8` player, so the Monte Carlo runs use N=1000 per matchup (the minimum for a non-LOW-N cell) and took 11.6 and 21.7 minutes on a busy 8-core machine.

### What passed and what got flagged

- **Fairness holds under strong play.** With `mc8,mc8` every side and seat is PASS, Norris wins 51.6% at Silverstone (PASS) and 52.7% at Melbourne (WARN, 0.2 points over the 52.5% line, and the interval [49.6, 55.8] includes 50%). Over both tracks Norris wins 52.1% [50.0, 54.3]. The only other WARN is one dead card.
- **Melbourne leans Piastri for the heuristic, and nothing else.** `heuristic,heuristic` has Norris at 45.5% at Melbourne (WARN, inside the 45% FAIL edge). A repeat at N=10000 per cell (seed 7) gave 45.9%, so it is stable. `mc8,heuristic` has Norris at 46.3% there (WARN) but `mc8,mc8` has him at 52.7%, so the lean follows the heuristic player, not the track (not confirmed beyond these runs). Under strong play the Melbourne lean reverses slightly to Norris, so the drivers are fair to within what N=1000 can resolve.
- **Seats.** `heuristic,heuristic` has Player 1 at 51.0%, and an N=10000 repeat has 49.9% over 20000 games per seat. `mc8,heuristic` has 48.9/51.0 and `mc8,mc8` has 49.1/50.8, all PASS. The first Monte Carlo pass of `mc8,heuristic`, run before the bot fixes below, had flagged 47.0/53.0, and this rerun doesn't reproduce it. The evidence for fair seats is the large mirror runs: 20000 games per seat at 49.9/50.1 for the heuristic and 2000 per seat at 49.1/50.8 for `mc8`. Neither shows a first-player edge. A seat gap of 1 to 2 points can't be ruled out at N=1000 per cell.
- **Skill pays little.** The heuristic beats random 99.7%. But `mc8` wins only 47.0% against the heuristic (want 55-80%, WARN). Flat Monte Carlo with K=8 adds nothing over the heuristic, so either the game is mostly luck at this depth or K=8 is too noisy. A bigger K and a better rollout policy are the next things to try before reading this as a rules problem.
- **Defend is a dead card for every bot.** It is played in 20.6% of draws for the heuristic, 13.3% in `mc8,heuristic`, and 9.3% in `mc8,mc8` (bar 25%). Two other cards, Overtake Mode (19.1%) and Lift and Coast (7.2%), flag only under heuristic play and are used 74-86% of the time by `mc8,mc8`. That looks like a heuristic valuation problem. Defend needs 2 battery and an opponent Overtake at a moment the player holds the card, and even strong play rarely finds it worth it.
- **Metric gauges all pass under strong play:** pole win rate 48-53%, lead changes 2.2-4.3, comebacks 37-46%, close finishes 47-54%. The only gauge miss is Silverstone close finishes at 36.8% for `heuristic,heuristic`. The `heuristic,random` metric WARNs mean nothing because random play wrecks the races.

Open questions for the user, with no rule changes made: whether Defend should be easier to use, and whether the Melbourne WARN is worth fixing in the heuristic (a bot change) before it is read as a Melbourne balance problem.

### Bot fixes and the rerun

The first Monte Carlo pass used a bot with two flaws in how it guessed the hidden state: while ordering Race Control cards with Strategy Call it reshuffled the very cards it had just peeked at, and while choosing a starting tire it could see the opponent's real pick. The Monte Carlo sweeps (reports 3 and 4) were rerun after both were fixed. The two heuristic reports were rerun too and came out identical, since the heuristic never calls those paths. A referee leak (whether the defender holds a Defend) was fixed in the same round. It affects only what an agent player is shown, not the sweeps.

### Print note: the rules page overflow is fixed

In the printed v0.6 rules page the last line of the left column ("...and they aren't your move.") was clipped at the bottom edge. The page now fits: a `line-height` of 1.22 instead of 1.33 on the two-column rules text, with no word changed, and pages 2-8 render with 0 differing pixels against the old PDF. The `lights-out-printed-v0.6` tag still marks what was printed, so reprint page 1 (see `pencil-edits.md`).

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
Balance sweep: Lights Out! v0.6 | bots mc8,heuristic | N=1000 per matchup | seed 1 | 698.0s

Matchups (first side's win rate, Wilson 95% interval)
  norris vs piastri @ silverstone            n=1000   norris  52.4% [49.3, 55.5]     PASS
  norris vs piastri @ melbourne              n=1000   norris  46.3% [43.2, 49.4]     WARN

Sides overall
  norris       n=2000     49.4% [47.2, 51.5]     PASS
  piastri      n=2000     50.6% [48.5, 52.8]     PASS
Seats
  Player 1     n=2000     48.9% [46.8, 51.1]     PASS
  Player 2     n=2000     51.0% [48.9, 53.2]     PASS

Bots
  mc8          n=2000     47.0% [44.9, 49.2]
  heuristic    n=2000     52.9% [50.8, 55.1]
  skill check (strong vs weak): mc8 wins 47.0%, want 55% to 80%: WARN

Metrics per option value
  track=melbourne (n=1000)
    pole_won         0.481  want <= 0.6         PASS
    lead_changes     2.235  want >= 1.5         PASS
    comeback         0.410  want >= 0.25 <= 0.5 PASS
    close_finish     0.532  want >= 0.4         PASS
    other means: final_margin 2.56, penalties 0.01, overtakes 0.88, defends 0.62
  track=silverstone (n=1000)
    pole_won         0.494  want <= 0.6         PASS
    lead_changes     2.256  want >= 1.5         PASS
    comeback         0.461  want >= 0.25 <= 0.5 PASS
    close_finish     0.484  want >= 0.4         PASS
    other means: final_margin 2.70, penalties 0.03, overtakes 0.94, defends 0.68

Card play rates (played / drawn, want >= 25%)
  defend               1292 / 9692      13.3%  WARN
  fast_pit_stop        2584 / 6999      36.9%  PASS
  overtake_mode        5020 / 10230     49.1%  PASS
  fastest_lap          9231 / 10197     90.5%  PASS
  tire_management      7871 / 9471      83.1%  PASS
  lift_and_coast       2391 / 6642      36.0%  PASS
  race_engineer       10219 / 10972     93.1%  PASS
  strategy_call        5140 / 5566      92.3%  PASS
  perfect_start        4542 / 5133      88.5%  PASS
  late_braking         2732 / 5151      53.0%  PASS

Verdict: 0 FAIL, 3 WARN
JSON: tmp/balance/lights-out-20261220-180940.json
```

### Report 4: `mc8,mc8`, N=1000

```
Balance sweep: Lights Out! v0.6 | bots mc8,mc8 | N=1000 per matchup | seed 1 | 1302.8s

Matchups (first side's win rate, Wilson 95% interval)
  norris vs piastri @ silverstone            n=1000   norris  51.6% [48.5, 54.7]     PASS
  norris vs piastri @ melbourne              n=1000   norris  52.7% [49.6, 55.8]     WARN

Sides overall
  norris       n=2000     52.1% [50.0, 54.3]     PASS
  piastri      n=2000     47.9% [45.7, 50.0]     PASS
Seats
  Player 1     n=2000     49.1% [47.0, 51.3]     PASS
  Player 2     n=2000     50.8% [48.7, 53.0]     PASS

Metrics per option value
  track=melbourne (n=1000)
    pole_won         0.529  want <= 0.6         PASS
    lead_changes     3.377  want >= 1.5         PASS
    comeback         0.369  want >= 0.25 <= 0.5 PASS
    close_finish     0.536  want >= 0.4         PASS
    other means: final_margin 2.69, penalties 0.03, overtakes 0.61, defends 0.45
  track=silverstone (n=1000)
    pole_won         0.518  want <= 0.6         PASS
    lead_changes     4.266  want >= 1.5         PASS
    comeback         0.441  want >= 0.25 <= 0.5 PASS
    close_finish     0.475  want >= 0.4         PASS
    other means: final_margin 2.80, penalties 0.01, overtakes 0.68, defends 0.49

Card play rates (played / drawn, want >= 25%)
  defend                939 / 10084      9.3%  WARN
  fast_pit_stop        3091 / 7663      40.3%  PASS
  overtake_mode        8097 / 9431      85.9%  PASS
  fastest_lap          7688 / 8904      86.3%  PASS
  tire_management      8006 / 9410      85.1%  PASS
  lift_and_coast       6651 / 9017      73.8%  PASS
  race_engineer        8588 / 9696      88.6%  PASS
  strategy_call        4086 / 4897      83.4%  PASS
  perfect_start        4054 / 4723      85.8%  PASS
  late_braking         4041 / 4755      85.0%  PASS

Verdict: 0 FAIL, 2 WARN
JSON: tmp/balance/lights-out-20261220-175802.json
```
