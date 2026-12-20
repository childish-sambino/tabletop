# Agent playtests

Bots measure fairness. Agents measure whether a first-time player understands the rules and has fun. Run agent games only after the engine, its tests, and a first sweep pass, so a referee error can't be blamed on hand-tracked state. Every referee error in the Lights Out playtests came from hand-tracked tokens, hands, and card text.

## Protocol

1. For each game, spawn two fresh player agents with the `Agent` tool: `model: "sonnet"`, `subagent_type: "general-purpose"`, one named persona each. Use two personas: a kid aged 8 to 12 who skims and goes with a first guess, and an adult casual gamer who notices ambiguity and dominant strategies. Give each persona a made-up name. Use `templates/player-brief.md` with its `{HANDOUT}` and `{PERSONA}` filled in, and save the handout first with `handout <game> > games/<slug>/playtest/rules/v<X>.md`. Never use Fable. Each agent's prompt says its caller is Quad, the top-level agent loop. Continue an agent turn by turn with `SendMessage`.
2. Rotate driver, track, and seat across games so every combination gets agent play. Run two games in parallel with different pairs and tracks.
3. Referee only through the CLI: `ref <game> new <name> --sides ... --options ...`, then for each turn `ref <game> view <name>` and send its output to that agent verbatim. Never paraphrase it, add to it, or preview a draw. Card text is in every view for a reason.
4. The agent replies with the exact action texts, in order. Apply them one at a time with `ref <game> act <name> --seat N "<text>"`. After any action that reveals cards to that player (a draw, Race Engineer, Purple Sector, a peek), if they have actions left, send the new view and ask them to confirm or change the rest.
5. A rejected action goes back to the agent with the engine's reason, and is logged as a wording finding. Conditional plays must be stated exactly ("play Fastest Lap only if..."). Never guess a conditional for a player, because a guessed Fastest Lap wasted the card once. Ask instead.
6. A reaction decision (Defend) is a live message to the defender, sent during the attacker's turn. While one is pending, tell the attacker nothing about whose turn it is or why (the referee's "Next: Player N (defend)" line is for you alone): a waiting message would tell them the defender holds the card. Send them a view only once the decision is made.
7. Answer a rules question only if the agent truly can't go on, and log it as a finding.
8. Collect a lap note every lap. At the end, ask for: a fun score from 1 to 10, the best moment, the most annoying and the most boring parts, which rules they guessed, whether luck or skill decided it, whether they'd play again, one change, and votes on the candidate fixes.
9. Save `ref <game> log <name> --private` plus the feedback to `playtest/logs/g<N>.md`, and append the game to `playtest/findings.md` (`templates/findings.md`).
10. Revise between games, preferring pencil-able changes (numbers and crossings-out over new text). Update the HTML rules, `cards.js`, the engine, the tests, and `rulings.md`, bump `version`, then run the tests, a quick `sweep --n 500`, and `check`. Save the new handout as `playtest/rules/v<X>.md`.
11. Use new agents for every game, so each reads the rules cold. A returning pair's second race only tests whether the game stays fun once learned.

## When to stop

At convergence, not a fixed count: the sweep passes, the fun average is steady or up (both personas at 7 or more), players and the Monte Carlo bot find no new exploit or dominant play, and what's left is polish with agreed fixes.

## Lessons from Lights Out

- Hand-tracked state caused every referee error: a fabricated peek, a deck desync, omitted card text, a token slip. The engine fixes these by construction.
- Previewing draws ("extra draws" text) let a player deny the other. Never preview.
- Show card text every time. A player who can't see Tire Management's text can't use it.
- Free-pit exploits and always-works reactions were found by agents in a few games. The sweep found balance drift they couldn't see.
