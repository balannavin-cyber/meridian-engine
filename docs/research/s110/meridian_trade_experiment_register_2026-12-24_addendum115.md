<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum115.md -->

# MERIDIAN TRADE experiment register, addendum 115: the operator's straddle-anchored campaign (a proposal, discussed)

Engine lane, Thu 24 Dec 2026, written after the operator's message of 09:07 IST. **A discussion record. Nothing is registered as an experiment, nothing is built, nothing is run.** Not yet in git.

## 1. The proposal, in the operator's words (09:07 IST)

> "how about we think if this entirely differently. Here is a thought, see if you can develop on it: 1. We base our starting trade based on ATM straddle 2. use the other paramaetrs to fix a starting direction small position lets say 1 lot hedged 3. If it works we follow the market, staying outside the straddle ealry in the week 4. Then basis the move and other parameters on meridian, you need to think this through, when we follow when we begin from the other end 5. When we roll strike towards spot. Can you discuss if you see any merit in investigating this."

The engine's reading of "outside the straddle": the sold strike sits further from the index than the price of the at-the-money straddle, so beyond the straddle's break-even.

## 2. What the stored results say about each part

| Part | Evidence | Source |
|---|---|---|
| One side, moving with the market | Inside an expiry week the market mostly went one way: both sides were reached at 7 % of NIFTY entries and 15 % of SENSEX entries, against 24 % for a random path; at none of the 26 first entries. An observation on 13 overlapping cycles | Addendum 11 (PA-1a step 2); caution in addendum 12 |
| The straddle as the ruler | By the standard pricing model with no skew, a strike one straddle from the index has a delta of about 0.22 at any number of sessions left, carries about 15 % of the straddle's price (0.30 delta: about 24 %, at 0.67 of a straddle), and is reached before expiry about 43 times in 100 (0.30 delta: about 60). Index 26,000, VIX 12: one straddle is about 314 points with four sessions left and 157 with one | Computed by the engine, 24 Dec |
| Starting side from a read | ENTRY-1's lean: near the 90th place against random on NIFTY, 36th on SENSEX, 72nd for both; not told apart from random overall | Addendum 51 (RAND-1) |
| Follow after premium is earned | Positions opened after a harvest: +9,063 on NIFTY (31), -21,163 on SENSEX (28) | Addendum 114 (MP-1) |
| After the first side is stopped: the same side again | -24,787 on NIFTY (14), -26,997 on SENSEX (13) | Addendum 114 |
| After the first side is threatened: the other side at once | CO-1: the order was hold, close, keep and sell calls, close and sell calls, in all four rows; the call spreads themselves lost between about 18,800 and 36,100 rupees in each row | CO-1 result note, 15 Dec |
| The other side into a stretched move, beyond a large open-interest strike | Moves that reached the largest put open-interest strike ended there 20 times in 39 against 11 expected; call side 14 in 32 against 9 | Addendum 111 |
| How wide the day will be | A down day and a day with VIX up run wider than priced; a stretched day tends to continue to the close | Addenda 108, 110 (READ-2) |
| Rolling toward the index late in the week | End move beyond the implied move with one session left: NIFTY 1 entry in 13, SENSEX 54 %. ENTRY-1's entries with one session left lost on both indices | Addenda 11, 46 |
| Rules that act on the position's own price | A harvest at half and a stop at twice the credit has zero expected result before costs; profit has to come from information about side or size of move | Addendum 9 |

## 3. The engine's view

Worth investigating, as a campaign with one ruler, in two steps.

1. **A map of movement before any money** (discovery): for every campaign on the stored year (1 Apr 2025 to 30 Mar 2026) and the thirteen weeks, the index path in units of the straddle: how often a week goes one way; after a move of half a straddle and of one straddle, how often it extends and how often it returns; how that changes with sessions left; how often a strike at each multiple is reached. Index bars and at-the-money option bars only.
2. **The campaign replay**, with few rules fixed beforehand and one decision added per arm: a strangle outside the straddle held (the neutral control); one side on ENTRY-1's lean, unchanged; then follow; then the late roll toward the index; then the other side. Each against margin.

Cautions recorded: distance alone does not remove the problem (about four in ten still reached); the parts that act on the position's own price cannot add expected profit; both mechanical answers to "the start went wrong" have already lost on the thirteen weeks; the starting read is not shown to beat chance.

## 4. The operator's addition and challenge (09:21 IST)

> "hold that thought, since we have not got anywhere in our pursuit to a repeatable edge or framework, how about in addition to the above, we aim to get one leg in no loass possible position start from the other side may be .3 delta or roll forward. I fil to see your point that the week continues in its path pretty much through the week and you say rolling has failed - that points to entries at the wrong time not to do with the strike. We probably are rollng when the market top (at that point in time) and holding on for dear life, we should be ading on a pull back shouldnt we?"

**The engine's reply, recorded.**

1. The engine's wording had blurred two things. What lost outright was selling **against** the move: the stopped side sold again the next morning (-24,787 NIFTY, -26,997 SENSEX). **Following** a winning side was mixed: sold again after a harvest at 10:00 the next day, +9,063 on NIFTY and -21,163 on SENSEX. The call overlay (CO-1) followed a fall by selling calls at the moment the put spread came under pressure, and lost in all four rows; that may be the timing or the rising market of the sample, and the stored results cannot tell the two apart.
2. In every one of those tests the entry was made by the clock or by the position's own price, never by where the market stood in its move. The operator's reading (timing, and adding on a pullback) is consistent with all three and has not been tested.
3. Caution recorded: at the moment it happens a pullback and a turn look alike, and READ-2 says a down day runs wider than priced. Leads for "the pullback is over", all from used weeks: the largest open-interest strike reached (addendum 111); the next morning's first 45 minutes with the position, and the five-session direction with the position (PM-1 stage 2, addendum 82).
4. The no-loss leg, as the engine reads it: nothing new is opened until profit already banked covers what the next position can lose at its stop (strict form: its full width less its credit, which a week rarely provides; the hedge remains the backstop for a gap). It bounds a campaign's loss at the small starting position. It adds no expectation by itself; it confines adding to weeks in which the start proved right. Under MP-1's half-credit harvest 49 of 72 NIFTY positions and 44 of 70 SENSEX positions were harvested. Proposed default for the second move: roll forward on a pullback; the other side at 0.30 delta late in the week, when the move has used up the straddle and a large open-interest strike lies ahead.

## 5. Proposed order (not registered)

1. A file-only reading of the MP-1 ledgers and stored paths: for every follow-on sale, where the index stood in its move since the campaign began, and whether the stopped ones were those sold at the extreme.
2. The map of movement, with pullbacks: depth, length and where they end, by sessions left.
3. The campaign replay: small start, no-loss leg, add on a pullback, the other side late.

## 6. State

Awaiting the operator's word. Each step is defined and registered before it reads anything.
