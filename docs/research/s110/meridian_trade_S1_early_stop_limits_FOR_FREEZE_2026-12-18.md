# MERIDIAN TRADE — S1: early-stage loss limits of 25 % and 50 % of the credit (for freeze)

Engine lane, Fri 18 Dec 2026. Source: the operator's consolidated brief of 18 Dec 2026 (sections 9 and 11: "Run S1 only").
EXPLORATORY. Every week here has been used before. Nothing in this text is a trading rule, and no result of it validates one.

## 1. Question

On the unchanged LIFE-1 positions, how many large losses does a tight loss limit on the first day prevent, and how many
positions that would have won does it close?

## 2. Positions (unchanged)

The 184 LIFE-1 positions: per index and weekly expiry, a put credit spread and a call credit spread, entered at 10:00
with 4, 3, 2 and 1 sessions left, short strike nearest 0.30 own delta, bought leg 1 % of spot further out, one lot,
planned close at the first 5-minute checkpoint at or after 14:30 on expiry day. Sessions 24 Aug 2026 to the day before
each index's first reserved day. Two SENSEX entries (week of 24 Sep, 2 sessions left) are at 10:10, as logged.

A second, separate cohort is run through the same arms and never mixed with the first: the PA-1b **wall** put spreads
(short strike just below the stored put wall; 23 on NIFTY, 25 on SENSEX). They are different strikes at the same entry
moments, chosen by a rule fixed on 14 Dec; they are not a subset of the 0.30-delta positions. A 0.30-delta put whose
entry moment also had a wall trade is flagged in the ledger (`wall_ok`), nothing more.

## 3. Convention, read from the code in use since X1 (`harvest.simulate`) and kept

- Credit **C**: short bid less long ask at the entry checkpoint, as quoted, before slippage and charges.
- Price to close **L**: short ask less long bid at a checkpoint, as quoted.
- A checkpoint is a 5-minute cycle (09:15 to 15:40) after entry at which both legs have a usable quote. A cycle with
  no run or an unusable quote is not a checkpoint.
- A stop at multiple **m** fires at the first checkpoint where L is at or above m x C. It is filled at that
  checkpoint's own quotes plus one tick of slippage a leg. No fill is ever given at the line itself.
- So "2 x credit" is the price to close reaching twice the credit: a loss of about 1 x C before costs. This matches
  the brief's terminology lock; no discrepancy was found. A loss limit of 25 % (50 %) of the credit is m = 1.25 (1.50).
- The trigger is gross (quoted prices). Results are reported after slippage and charges.

## 4. The early stage (the point to be frozen)

**Every checkpoint on the position's entry date.** From the first checkpoint of the next session the later rule applies.
This is the brief's recommended reading (section 9.2). It is an experimental convention for S1 only. The series-level
schedule is S2 and is not answered here.

## 5. Arms

| Arm | Entry date | Later sessions |
|---|---|---|
| HOLD | no stop | no stop |
| S0 | m = 2.00 | m = 2.00 |
| S1a | m = 1.25 | m = 2.00 |
| S1b | m = 1.50 | m = 2.00 |

Nothing else differs. A stopped position is closed and not reopened. The 2.00 in the later sessions of S1a and S1b is
a bridge for comparison, not approval of a 2 x stop on ordinary days.

## 6. Not in S1

No market reading of any kind, no profit harvest, no change of exit time, no rolling, no keeping or moving the bought
leg, no added positions, no exposure limits, no other percentages.

## 7. Checks that decide the run's exit code

1. HOLD totals equal LIFE-1's (NIFTY puts -22,563, calls -2,151; SENSEX puts -79,461, calls -46,947).
2. S0 on puts equals PA-1b's recorded result: 0.30-delta +2,863 (NIFTY) and -48,994 (SENSEX) on 46; wall +33,623 on 23
   and +3,621 on 25. Calls were never run with a stop, so S0 on calls has no earlier figure.
3. The new stop code equals the existing ledger code on S0 for every position.

## 8. Reported (per index; puts and calls apart; never pooled across indices)

Each arm: total, mean, median, wins and rate, mean win, mean loss, worst trade, worst expiry week, drawdown over the
weeks in order; by sessions left at entry; by expiry week. Each stop: the line, the price paid, the overrun, whether it
came at the first checkpoint of a session, whether the price was back under the line within three checkpoints
(15 minutes) of the same session, and the sold leg and bought leg apart. For positions stopped on the entry date: their
results under HOLD and under S0, positions that would have won and what was given up, positions that would have lost
and what was saved. A ledger file with one row for each position and arm. Margin and return on capital: not measured.

## 9. Expectations, written before any run (engine)

LIFE-1 found that on an ordinary day a position's worst point is on average 7 to 9 % of its width worse than its start.
The credit is about 17 to 18 % of the width, so a loss of 25 % of the credit is about 4.4 % of the width and 50 % is
about 8.8 %.

1. S1a stops at least one third of the 0.30-delta positions on the entry date in every index-side; S1b at least 15 %.
2. In every index-side, more than half of S1a's entry-date stops are positions that HOLD would have won.
3. S0's total is at or above S1a's total in at least three of the four 0.30-delta index-sides.

These are stated so the result can contradict them. They are not targets.

## 10. Limits

Thirteen weeks an index, overlapping positions, the two indices share the weeks. Nothing between 5-minute points is
seen. A stop does not cap a loss across a gap. The SENSEX put wall is built from open interest, which has two
registered defect periods (25 to 29 Sep; 16 to 19 Nov); wall entries on those days are labelled, not removed. No
threshold is changed after the run.
