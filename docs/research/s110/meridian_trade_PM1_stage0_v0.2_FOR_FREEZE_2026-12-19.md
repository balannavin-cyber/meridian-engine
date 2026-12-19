<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PM1_stage0_v0.2_FOR_FREEZE_2026-12-19.md -->

# PM-1 stage 0: the observation points and what followed them. v0.2 FOR FREEZE

Engine lane, Sat 19 Dec 2026, 16:18 IST. **Not frozen until the operator writes "freeze". No code written, nothing run.** v0.1's stage 0 with amendments 1 to 8 of the review relayed at 16:16 IST. This file is frozen on its own; stages 1 and 2 are a separate draft and are not frozen by it.

**Stage 0 reads no database.** It uses the stored baseline paths, the margin history and the registered ENTRY-1 classification, as SX-DIAG did. It involves no Board reading, so it can show nothing about the Board. It tests no exit rule. The 2 x hard stop, ENTRY-1, Q1-R and every existing control are untouched.

## 1. Question for this stage

At defined moments in a position's life, fixed by what was known then: **what did holding on from that moment add or cost, how much room was left to act, and how often was there no chance to act at all?**

## 2. Positions

All 184 baseline positions (0.30 delta, 1 % wide, one lot; 2 x stop; 13:30 expiry-day close). NIFTY and SENSEX apart, never pooled. Every table also marks: the 21 positions the ENTRY-1 read took; and the retrospective subgroup OBS-S1 (SENSEX put spreads entered with two or one sessions left) beside the same NIFTY cells.

**Reconciliation, printed first:** per index, 92 positions = winners + stopped + lost without a stop, and for each of the three how many have each kind of observation point and how many have none. The four positions that lost without being stopped are listed as their own row throughout.

## 3. Observation points (not exit instructions)

"Value" is the booked result if the position were closed at that checkpoint: executable quotes, one tick a leg, charges. It is given in rupees and as a share of the original credit. Every point is fixed using only checkpoints up to and including its own.

| Point | Definition | At most |
|---|---|---|
| **P25, P50, P75** | The first checkpoint with value at least 25 %, 50 %, 75 % of the credit | one each |
| **GB** (gave back) | The first checkpoint with value 25 points of credit or more below the highest value seen so far, that highest being at least 25 % | one |
| **Z** (back to zero) | The first checkpoint after P25 with value at or below zero | one |
| **EOS** (end of session) | For each session other than expiry day on which the position is open at 15:15: the observation at 15:15, valued at the last usable checkpoint from 15:00 to 15:15. If there is none in that window the EOS exists and is marked **"no fresh quote"**; its value is not filled from an older quote. Whether the position survives the night plays no part in whether the EOS exists | one per session |
| **XD** (expiry-day open) | For a position still open when expiry day begins: the first usable checkpoint of expiry day | one |

- A checkpoint at which the hard stop fires is the stop, not an observation point. Positions stopped at expiry day's first usable checkpoint are counted on their own line and have no XD.
- "Open at 15:15" means entered before and not exited at or before 15:15.

## 4. What is recorded at every observation

| Measure | Definition |
|---|---|
| Value at the observation | as above |
| **Incremental holding value** (the primary measure) | final booked result less the value at the observation. Positive: holding on added money |
| Largest later improvement | highest later value, to and including the exit, less the value at the observation |
| Largest later deterioration | lowest later value, to and including the exit, less the value at the observation |
| Premium still to be earned | the cost to close at the observation, in rupees |
| Room to the stop | twice the credit less the cost to close, in rupees |
| Time left | session minutes from the observation to the exit |
| Chances left | usable checkpoints after the observation and before the exit checkpoint |
| **No chance to act** | "chances left" is zero and the exit is a stop: the next usable quote was already the stop |
| Sessions left; whether a night lies between the observation and the exit | from the calendar of the path |

## 5. Two separate descriptions of what followed (amendment 2)

**Final outcome**, independent of the observation: WON (final result above zero), LOST WITHOUT A STOP, STOPPED.

**What holding did after the observation**, measured from the observation's own value, so it is defined the same way whether the position was then in profit or in loss. Four classes, exclusive and complete:

| Class | Definition |
|---|---|
| **BETTER, NO DIP** | incremental holding value at or above zero, and the largest later deterioration smaller than 25 points of credit |
| **BETTER AFTER A DIP** | incremental holding value at or above zero, and a later deterioration of 25 points of credit or more |
| **A LITTLE WORSE** | incremental holding value below zero by less than 25 points of credit |
| **MUCH WORSE** | incremental holding value below zero by 25 points of credit or more |

The two are shown side by side and never merged. Both are known only in hindsight and are used to describe, never to build an observation.

## 6. Tables

For each kind of point, per index, with puts and calls apart and by sessions left at entry:

1. How many positions have the point; when it falls (session minutes from entry; share of the position's life).
2. Value at the point, premium still to be earned, room to the stop (medians).
3. Final outcome counts, and the four classes of section 5.
4. Incremental holding value: sum, mean, median; and split by final outcome. **Each position appears once in any one sum.** For EOS the tables are by sessions left at that close (so a position appears once per table), and separately for positions in profit and in loss at the close, and for the night before expiry day.
5. Largest later improvement and deterioration (medians); time left and chances left (medians); the count with **no chance to act**.
6. For EOS and XD: how many were followed by a stop at the next session's first usable checkpoint.

**OBS-S1 (retrospective, registered as such):**

- Of each index's stopped positions that had reached P25, and P50: how many are in the late put cells.
- The late put cells' totals with each expiry week left out in turn, for both indices.
- **Calendar-matched comparison.** From the stored paths, one index-level series per index at the 5-minute checkpoints. For each late put position: the largest fall of its own index, in per cent, over the position's life; and the largest fall of the other index over the same clock interval. An interval where the other index's series covers under nine tenths of the checkpoints is "not comparable" and counted. Reported: how often SENSEX fell more than NIFTY over SENSEX's late-put intervals, the same over NIFTY's, and the medians. This separates "SENSEX moved more" from "SENSEX's last two sessions fell on different days".

## 7. Checks the run makes on itself

Every position's final result equals the recorded one (per index and side, to the rupee, side by side). For every observation: value at the observation plus incremental holding value equals the final result exactly. Counts in section 2 add to 92 per index. If any fails, the run says its tables are not to be used.

## 8. Expectations, written before any stage 0 figure

Derived from figures already on record (addenda 45 and 54), so several are near-arithmetic; they are stated so the run can contradict them.

1. **Reconciliation:** NIFTY 57 won, 33 stopped, 2 lost without a stop; SENSEX 46, 44, 2. Every winner has P25 and P50.
2. **Holding on after P25** added money on NIFTY (sum of incremental holding value above +30,000) and **cost money on SENSEX** (sum below -10,000).
3. **After P50:** added money on NIFTY; on SENSEX the sum lies between -15,000 and +15,000.
4. **After P75:** added money in both indices, less than 10,000 on SENSEX.
5. **Z:** at least seven in ten positions that returned to zero after P25 ended LOST or STOPPED, in both indices.
6. **EOS:** positions in loss at a close have a negative mean incremental holding value, and positions in profit a positive one, in both indices.
7. **No chance to act:** every stop at a session's first checkpoint (8 on NIFTY, 10 on SENSEX) is an EOS with no chance to act; fewer than five other observations in each index have none.
8. **OBS-S1:** of SENSEX's 23 stopped positions that reached P25, between 8 and 14 are late puts. Over SENSEX's late-put intervals, SENSEX fell more than NIFTY on between 40 % and 60 % of comparable intervals: the two indices did not move differently; the days differed.
9. More than nine in ten winners reach P50 before any GB.

## 9. Limits

Thirteen weeks; positions of one week move together; values exist at 5-minute checkpoints only, so a first attainment may be late by up to five minutes and a "no chance to act" may hide an unquoted interval. The point definitions were written after SX-DIAG's result was seen. A sum of incremental holding value is accounting on these paths: it does not show that closing at a point would have worked, and it is not a proposed rule.
