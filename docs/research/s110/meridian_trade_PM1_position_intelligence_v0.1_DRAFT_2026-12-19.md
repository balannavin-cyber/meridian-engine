<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PM1_position_intelligence_v0.1_DRAFT_2026-12-19.md -->

# PM-1: position intelligence and premium retention. Definition, v0.1 DRAFT for review

Engine lane, Sat 19 Dec 2026, 14:05 IST. **Draft. Not frozen. No code written, nothing read, nothing run.** For the operator and the consultant to change; the operator freezes each stage. Exploratory, on the used weeks (24 Aug to late Nov 2026). It tests no exit rule and proposes none. The 2 x hard stop stays exactly as it is in every position; nothing here widens it, overrides it or reverses a position.

## 1. Question

While a position is open, **does anything that could be observed at the time tell apart a position that goes on to win, one that dips and recovers, and one that deteriorates; and is the premium still to be earned worth the risk still carried?**

## 2. Positions

All 184 baseline positions (0.30 delta, 1 % wide, one lot; 2 x stop; 13:30 expiry-day close), NIFTY and SENSEX reported apart and never pooled. Marked within them: the 21 positions the ENTRY-1 read took; and, as a retrospective subgroup, SENSEX put spreads entered with two or one sessions left (OBS-S1).

## 3. Decision points (observation points, not exit instructions)

Each is fixed by what was known at that checkpoint and nothing later. "Value" is the position's booked result if closed at that checkpoint (executable quotes, one tick a leg, charges), as a share of the original credit.

| Point | Definition |
|---|---|
| **P25, P50, P75** | The first checkpoint at which the value is at least 25 %, 50 %, 75 % |
| **GB (gave back)** | The first checkpoint at which the value is 25 points of credit or more below the highest value seen so far, that highest value being at least 25 %. Uses the running peak only |
| **EOS (end of session)** | On each session the position is open, other than expiry day: the last usable checkpoint at or before 15:15 |

A position can have none, some or all of these. A point at or after the stop does not exist.

## 4. What followed each point (used only to compare; never to build the evidence)

| Class | Definition, from the point to the position's exit |
|---|---|
| **CONTINUED** | Ended at or above the point's value, never having been 25 points of credit below it |
| **DIPPED AND RECOVERED** | Was 25 points or more below the point's value at some checkpoint, and ended at or above it |
| **GAVE BACK** | Ended below the point's value, and in profit |
| **DETERIORATED** | Ended at or below zero (every stop is here) |

## 5. Evidence at each point (only what existed and was stored by that checkpoint)

**5a. From the stored paths (no database):** the value now and its change over the last 30 minutes; the highest value so far; premium still to be earned (the cost to close); rupees to the stop line from here; the two set against each other; the index's distance to the sold strike, in per cent and in expected moves for the time left; the index's travel toward the strike since entry and over the last 30 minutes; the bought leg's value against the sold leg's; session minutes to the planned exit; sessions left; whether a night lies ahead.

**5b. From the database, read at the point's own checkpoint:** net gamma sign (V2) and whether it has changed since entry; breadth score and regime, and their change since entry and since the session's first reading; basis change; VIX and its change since entry; implied against realised; the sold strike's implied volatility against the at-the-money one, and the change in that gap since entry (skew on the threatened side); put-side open interest with IV; from 5 Oct only: both walls, whether the sold strike is inside the corridor, whether a wall has moved since entry, and the net-peak strike and whether it has moved. Each reading carries the time it was stored; one stored after the checkpoint is unusable.

**Not available for these weeks, and not rebuilt:** tape; minute-level futures open interest; since-morning flow; the gross pin before late November. Listed in the coverage table as absent.

## 6. Three stages, each frozen and run apart

**Stage 0: the points, from files only.** Build every decision point for all 184 positions. Report counts by point, index, side and sessions left; when in the position's life each falls; and the class counts of section 4. The consultant's four questions on OBS-S1 are answered here (which stopped positions that had shown profit sit among the 26; leave-one-week-out; the two indices over the same calendar days). **No reading is involved, so this stage can show nothing about the Board.**

**Stage 1: the readings, coverage only.** One database read (section 8) of the 5b evidence at every point's checkpoint. Report, per reading and index: how many points have it, how old it was, how many are unusable and why, and its mix of states. **No class of section 4 is joined in this stage.** If a reading is missing at more than half the points of an index it is dropped from stage 2 for that index and listed as dropped.

**Stage 2: the comparison.** Frozen only after stage 1's coverage is on record. For each point type, index and evidence item: the share of points that DETERIORATED under each state of the item (for a number: below and above that index's median at that point type, the median taken over all points of that type). Then the accounting of section 7.

## 7. Stage 2: how a result is read (to be fixed at the stage 2 freeze; proposed now)

- **A lead** is an evidence item whose two states differ by 20 points or more in the share DETERIORATED, with 8 or more points in each state, **in the same direction in both indices**, and still so with any one expiry week left out. Anything else is "no lead" or "insufficient evidence". A lead in one index only is listed apart as "one index".
- There are about 25 items, 5 point types and 2 indices. Several will cross a line by chance. A lead is a reason to test forward; it is not a finding.
- **The cost of acting, in rupees, beside every lead:** if every position in the lead's "bad" state had been closed at that point: the losses avoided on those that DETERIORATED, the profit given up on those that did not, and the net. And, with no reading at all, the same three figures for closing every position at P25, at P50 and at P75. These are sums of values already seen at checkpoints. They are accounting, not rules, and the hard stop is untouched in all of them.
- EOS is read separately for positions in profit and positions in loss at the close, and for the night before expiry day.

## 8. Database access (stage 1 only)

| Item | Scope |
|---|---|
| Where and when | The production box, outside 08:30 to 15:55 IST on trading days, under `ulimit -v 700000`, as the read-only role |
| Dates | 24 Aug 2026 to the day before each index's first Q1-R reserved day (NIFTY to 26 Nov, SENSEX to 30 Nov). The code refuses any later day. **No Q1-R day is read.** No access-register entry is needed for these dates; one is made anyway, recording that fact |
| Tables | `option_chain_snapshots`, `gex_run_v2`, `gex_strike_v2`, `gamma_metrics`, `gex_cycle_history`, `market_spot_snapshots`, `market_breadth_intraday`, `index_futures_snapshots`, `futures_oi_eod`, `india_vix_history`, `trading_calendar`, `expiry_contract_stop`, `data_contamination_ranges` |
| Output | Files under `runtime/s1/` on the box. Only counts, coverage and, in stage 2, the comparison tables are pasted |
| Defect days | Points on registered defect days are marked and reported apart |

## 9. Expectations, written before stage 0

1. **Stage 0:** more than nine in ten winners reach P50 before any GB point. Of SENSEX's 23 stopped positions that had shown a quarter of the credit, between 8 and 14 are among the 26 late put spreads.
2. **Stage 0, EOS:** positions in loss at a session's close DETERIORATE at least 20 points more often than positions in profit, in both indices.
3. **Stage 1:** walls and net peak are present at under half the points; breadth at over four in five; skew at over nine in ten.
4. **Stage 2:** the path evidence (5a), above all the index's distance to the sold strike in expected moves and the value's change over the last 30 minutes, gives more leads than the Board evidence (5b).
5. **Stage 2:** no Board reading is a lead in both indices at P25.
6. **Stage 2, accounting:** closing every position at P25 lowers NIFTY's total and raises SENSEX's; at P50 it lowers both.

The engine's overall expectation: the position's own economics will separate the classes better than the Board's readings do on these weeks, and the clearest single lead will be the end-of-session state. If expectation 5 fails, the Board has more to say about an open position than the engine thinks.

## 10. Limits

Thirteen weeks; positions of one week move together; values and readings exist at 5-minute checkpoints; the classes of section 4 are known only in hindsight and the point definitions were written after SX-DIAG's result was seen. No tape. Walls and net peak from 5 Oct only. A lead here cannot show that acting on it would have worked.
