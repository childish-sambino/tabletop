# Pencil edits: v0.1 cards to v0.6 rules

These are the pencil changes that bring the first printed set (v0.1) up to the v0.6 rules. Reprint the rules page (page 1 of `lights-out.pdf`) instead of editing it. No new cards are needed.

"Cross out" means strike through the words. "Write" means pencil in the new words next to them.

## Driver cards

**Oscar Piastri**
- Ability (Ice Cold): cross out "Oscar never rolls for Mistake cards. They can't touch him." Write "When a Mistake card makes you roll, roll 2 dice and keep the higher one."
- Undercut: cross out "This Pull can cross the middle."
- Switchback: cross out "Defend cards can't stop it."
- Bottom: change "Weak: HOT" to "Weak: WET".

**Lando Norris**: no changes.

## Track cards

- **Silverstone**: change Overtake Range 2 to **3**.
- **Melbourne**: change Overtake Range 1 to **2**.

## Tire cards (both copies of each)

- **Soft**: change Tire Life 30 to **3**. Cross out "Every Pull +1, so Push pulls 2." Write "Boost pulls 2."
- **Medium**: change Tire Life 50 to **5**.
- **Hard**: change Tire Life 70 to **7**.
- **Intermediate**: change Tire Life 50 to **5**. Cross out "every Pull +1". Write "Boost pulls 2".

## Race Control cards

- **Safety Car** (both copies): cross out "Move the token to the leader's 1." Write "Lead bigger than 3? Move the token to the leader's 3."
- **Red Flag**: cross out "Move the token to the leader's 1." Write "Lead bigger than 3? Move the token to the leader's 3."
- **Virtual Safety Car**: cross out "No moves". Write "No Pulls or Overtakes".
- **Lock-Up**: change "push the token" to "move the token".
- **Track Limits**: change "push the token" to "move the token".

No changes: Green Flag (3), Rain! (2), Sun's Out, Yellow Flag, Backmarkers, Slipstream, Debris.

## Pit Wall cards

- **Defend** (all 3): cross out "Play when your opponent Overtakes you." Write "When they say 'Overtake!', pay 2⚡." Cross out "Take 1 wear counter." Write "They get their ⚡ back."
- **Fast Pit Stop** (both): write "One per stop. Not during a Safety Car or VSC."
- **Perfect Start**: change the tag "Lap 1 only" to "Your turn". Cross out "Pull 2." Write "Lap 1: Pull 2. Any other lap: Pull 1."
- **Lift and Coast** (both): underline "You can't use a move this turn."
- **Race Engineer** (both): cross out "Push now, push now!" (this game has no Push).

No changes: Overtake Mode (2), Fastest Lap (2), Tire Management (2), Strategy Call, Late Braking.

## Quick reference cards (both)

- Step 3: change "Draw 1 (max 5 in hand)" to "Draw 1, or discard 1 and draw 2".
- Step 4: change "Play Pit Wall cards" to "Up to 3 cards + ONE move, any order".
- Step 5: change "One move. Push: ⚡ = Pull 1" to "Boost: ⚡ = Pull 1".
- Step 6: add "Max 5 cards."
- Bottom: in "Pit: push token", change "push" to "move".

## Race Board

- Help text at the bottom: change "Pit stops push the token" to "Pit stops and penalties move the token". At the end, add "The middle isn't a space."

## Blank cards

No changes.

## Night tracks (new cards)

Print the four new cards with `python3 -m tabletop pdf lights-out --only "lusail,las_vegas,track_limits@Lusail,slipstream@Las Vegas"`: the Lusail and Las Vegas Track cards and their extra Race Control cards (Track Limits for Lusail, Slipstream for Las Vegas). The only edit to an already printed card is on the rules page: under Season mode, change "Race both tracks." to "Race every track."

## Ferrari, Mercedes, and Alpine drivers (new cards)

Print the six new cards with `python3 -m tabletop pdf lights-out --only "hamilton,leclerc,russell,antonelli,gasly,colapinto"`. No printed card or rule changes.
