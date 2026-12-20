<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum58.md -->

# MERIDIAN TRADE experiment register, addendum 58: PM-1 stage 0 result

Engine lane, Sat 19 Dec 2026, written 16:37 IST. **EXPLORATORY: used weeks; no Board reading is involved; no exit rule is tested.** Recorded as it came. "IHV" is incremental holding value: the final booked result less the value at the observation. A sum of IHV is accounting on these paths, not a proposed rule.

## 1. Procedure

Frozen 16:24 IST (addendum 57). Run on the box about 16:35 IST on `de33e7a` (PR #83); box test 7 of 7 cells, 14 of 14 planted defects. **Exit 0; all four checks pass in both indices** (totals by side equal the record; every final result equals the stop arm's own; value plus IHV equals the final result at every observation; 92 positions). Full output: `runtime/s1/pm1-stage0.log` on the box (510 lines).

## 2. Reconciliation

| | Won | Stopped | Lost without a stop | Stopped with no observation point at all | Stopped at expiry day's first quote |
|---|---|---|---|---|---|
| NIFTY | 57 | 33 | 2 | 14 | 3 |
| SENSEX | 46 | 44 | 2 | 10 | 5 |

Every winner has P25 and P50. Winners that reached P50 before any GB: 43 of 57 and 30 of 46.

## 3. What holding on added or cost after each point (sum of IHV, rupees)

| Point | NIFTY: positions, sum | SENSEX: positions, sum | SENSEX without its late puts |
|---|---|---|---|
| P25 | 68: **+42,650** | 71: **-38,611** | 52: +4,582 |
| P50 | 63: +24,462 | 58: -16,190 | 47: -6,609 |
| P75 | 54: +15,352 | 49: +3,208 | 40: +5,968 |
| GB (gave back 25 points from a peak of 25 % or more) | 49: +27,528 | 55: -41,777 | 39: -3,760 |
| Z (back to zero after P25) | 29: +15,064 | 43: -24,481 | 29: +8,895 |
| XD (expiry day's first quote) | 59: +26,550 | 56: -14,519 | 44: -8,068 |

- Both indices together, P25: +4,039. Closing every position at 25 % would have left the combined total about where it was, lowering NIFTY by 42,650 and raising SENSEX by 38,611.
- **SENSEX's late put spreads (OBS-S1) carry the whole of its negative holding value at P25:** 19 of the 26 reached P25; from there 8 won, 10 were stopped, 1 lost; sum -43,193. NIFTY's 18 late puts that reached P25: 16 won; sum +16,624.
- By sessions left at entry, SENSEX at P25: +1,653 (4), +4,762 (3), -16,865 (2), -28,160 (1).

## 4. The same event meant opposite things in the two indices

| After the point, positions that went on to be stopped or to lose | NIFTY | SENSEX |
|---|---|---|
| GB | 11 of 49 | 25 of 55 |
| Z | 11 of 29 | 24 of 43 |
| GB, late puts only | 2 of 12 | 11 of 16 |
| Z, late puts only | 2 of 5 | 11 of 14 |

A position back at zero after being up a quarter of the credit went on to win 18 times in 29 on NIFTY and 19 in 43 on SENSEX. No path event at these points reads the same way in both indices.

## 5. End of session (15:15), by sessions still ahead; mean IHV

| | NIFTY in profit | NIFTY in loss | SENSEX in profit | SENSEX in loss |
|---|---|---|---|---|
| 4 ahead | +154 (8) | +2,667 (5) | -590 (8) | +727 (8) |
| 3 ahead | +759 (22) | +106 (11) | -346 (21) | +1,386 (14) |
| 2 ahead | +584 (39) | +1,203 (11) | -363 (35) | +467 (14) |
| 1 ahead (night before expiry) | +333 (54) | +1,697 (8) | -272 (52) | **-1,448 (9)** |

- Being in loss at a close did **not** mark the positions to drop: on average they recovered, in both indices, except SENSEX on the night before expiry day (9 positions, sum -13,032, 6 stopped, median 55 session minutes to the exit).
- On SENSEX the positions **in profit** at a close lost ground on average from there at every horizon.
- Followed by a stop at the next session's first quote: 8 on NIFTY and 10 on SENSEX. Every one had usable quotes after 15:15 that evening. "No chance to act" was true of no end-of-session observation; of one SENSEX position at GB, Z and XD; of none on NIFTY.
- Fresh quotes: no end-of-session observation lacked one.

## 6. OBS-S1

- Leave one expiry week out: SENSEX's late puts stay between -35,591 and -49,341 (full: -49,679); NIFTY's between +2,389 and +15,350 (full: +8,179). The observation does not rest on one week.
- Of SENSEX's 23 stopped positions that had reached P25, 10 are late puts; of the 10 that had reached P50, 2.
- Calendar-matched: over SENSEX's late-put intervals **only 12 of 26 were comparable**; on those SENSEX fell more than NIFTY 7 times and less 5 times, median fall 0.60 % each. Over NIFTY's late-put intervals (22 comparable) NIFTY fell more 6 times and less 15, medians 0.50 % and 0.54 %. The 14 not comparable arise because the stored NIFTY paths have no index level between a NIFTY expiry-day close and the next NIFTY entry, which is when SENSEX's two-sessions-left puts begin. **The comparison is thin and does not settle whether the index or the calendar is the cause.** A continuous index series needs the database (`market_spot_snapshots`) and is proposed for stage 1.

## 7. Against the nine frozen expectations

| # | Expectation | Result |
|---|---|---|
| 1 | 57 / 33 / 2 and 46 / 44 / 2; every winner has P25 and P50 | **Held** |
| 2 | After P25: NIFTY above +30,000; SENSEX below -10,000 | **Held** |
| 3 | After P50: NIFTY positive; SENSEX within 15,000 of zero | NIFTY held; SENSEX **not held** (-16,190) |
| 4 | After P75: positive in both, under 10,000 on SENSEX | **Held** |
| 5 | Seven in ten that returned to zero after P25 went on to lose | **Not held**: 11 of 29 and 24 of 43 |
| 6 | In loss at a close: negative mean IHV; in profit: positive | **Not held**, and nearly the reverse |
| 7 | Every first-checkpoint stop is an end-of-session observation with no chance to act | **Not held**: none was. The engine overlooked that quotes continue after 15:15 |
| 8 | 8 to 14 of the 23 are late puts; SENSEX fell more on 40 to 60 % of comparable intervals | Held (10; 7 of 12), on a comparison too thin to rest on |
| 9 | Nine in ten winners reach P50 before any GB | **Not held**: 43 of 57 and 30 of 46 |

Four held, one in part, four not. The engine's belief that a position's own state (in loss at the close; back to zero) would mark the ones to drop is not supported on these weeks.

## 8. What stage 0 leaves for stages 1 and 2

1. The path alone does not separate SENSEX's failing late puts from NIFTY's recovering ones: the same events (GB, Z, a close in profit) preceded opposite outcomes. Whether any Board reading at those moments differs between them is the question for stage 1 and 2, and it is now a sharper one.
2. There was time: at GB the median SENSEX late put had 315 session minutes and 62 usable quotes before its exit.
3. A blanket take-profit is not supported: it moves money from NIFTY to SENSEX and leaves the total unchanged.
4. Add to the stage 1 read list: a continuous index-level series for both indices, to redo the calendar-matched comparison.
