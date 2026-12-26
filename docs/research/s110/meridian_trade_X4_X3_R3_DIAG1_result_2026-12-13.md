# MERIDIAN TRADE — X4, X3, R3, DIAG-1 and FIX-1: result

**Written:** Sun 13 Dec 2026, 23:50 IST (engine lane, S110).
**Registered before running in:** `claude/meridian_trade_experiment_register_2026-12-13_addendum1.md`.
**Code:** `meridian-engine` `e90e944` (PR #50), `run_x4_x3.py` version `X4X3-v1`, `diag_x1_risk_exits.py`.
**Runs (production box, UTC 13 Dec):** NIFTY finished 15:39; SENSEX finished 16:11 (a first SENSEX run was stopped after a stray paste and wrote nothing; this is the one clean rerun); diagnostics 15:55.
**Status of evidence:** exploratory. Every week here has been used before. One lot, rupees per lot after charges, one tick of slippage per leg each way. No live trading or capital use follows from this.

All totals below were computed by script from the two printed logs, not by hand.

## 1. What was run

Per weekly cycle and per entry (CONTROL = short put 1 % below spot; WALL = short put just below the stored put wall), seven arms:

| Arm | Rule |
|---|---|
| HOLD | hold to 14:30 on expiry day; risk exit at 2x credit |
| HARVEST | close at half the credit, then stay flat |
| X4 campaign | harvest, then open one new spread the next session |
| R3-HOLD / R3-HARVEST | same, risk exit at 3x credit |
| X3-HOLD / X3-HARVEST | same as base, plus exit when the stored wall drops to or below the short strike for 2 stored rows, executed at the next cycle |

Weeks: 13 per index for CONTROL (expiries 1 Sep to 23 Nov NIFTY; 3 Sep to 26 Nov SENSEX). WALL has 7 NIFTY weeks and 6 SENSEX weeks (no wall stored before October; SENSEX 29 Oct skipped, spot not above wall). X3 needs wall history, so it covers 8 CONTROL weeks per index.

## 2. FIX-1: the 8 Oct SENSEX week

The holiday of 2 Oct is no longer taken as an entry day. Entry is now 5 Oct. Result: HOLD -2,668 (risk exit), HARVEST +989. The SENSEX control set is now 13 weeks, not 12.

## 3. Totals

| Group | Weeks | HOLD | HARVEST | X4 campaign | R3-HOLD | R3-HARVEST |
|---|---|---|---|---|---|---|
| NIFTY CONTROL | 13 | +8,703 | +546 | +4,039 | +3,508 | -503 |
| NIFTY WALL | 7 | +9,380 | +3,178 | +9,777 | +18,676 | +10,542 |
| SENSEX CONTROL | 13 | +3,352 | +11,034 | +10,695 | -2,986 | +7,308 |
| SENSEX WALL | 6 | +12,633 | +8,005 | +7,339 | +15,161 | +8,005 |

Worst week and lowest running total:

| Group | HOLD worst / lowest | R3-HOLD worst / lowest | X4 worst / lowest |
|---|---|---|---|
| NIFTY CONTROL | -3,603 / -8,454 | -5,282 / -13,649 | -3,603 / -9,985 |
| NIFTY WALL | -5,038 / -5,038 | +967 / never below 0 | -5,038 / -5,038 |
| SENSEX CONTROL | -6,438 / -12,803 | -6,438 / -19,141 | -2,781 / -5,472 |
| SENSEX WALL | -2,013 / never below 0 | +515 / never below 0 | -717 / never below 0 |

## 4. R3 (risk exit at 3x instead of 2x)

- **CONTROL: worse on both indices.** NIFTY +8,703 becomes +3,508; SENSEX +3,352 becomes -2,986. Of the 10 control weeks stopped at 2x, 8 were still stopped at 3x, at a larger loss. The two that survived to the planned close also lost (NIFTY 15 Sep -2,910; SENSEX 8 Oct -2,692).
- **WALL: better, on two weeks only.** The two wall-arm stops (NIFTY 13 Oct, SENSEX 22 Oct) both survived at 3x and closed in profit (-5,038 to +4,258; -2,013 to +515). That is one week per index.
- Loss as a share of maximum loss was not printed by the runner; it is in the results files and is still owed.

Reading: a wider stop does not repair the control position. The wall-arm improvement rests on two weeks and cannot carry a conclusion.

## 5. X3 (exit when the wall drops to or below the short strike)

29 entries had wall history.

| Outcome for the HOLD arm | NIFTY CONTROL | NIFTY WALL | SENSEX CONTROL | SENSEX WALL | All |
|---|---|---|---|---|---|
| Avoided a larger loss | 1 | 1 | 2 | 0 | 4 |
| Closed before a recovery | 4 | 3 | 5 | 3 | 15 |
| Changed nothing | 3 | 3 | 1 | 3 | 10 |

Totals over the same entries, HOLD against X3-HOLD: NIFTY CONTROL +11,383 to -44; NIFTY WALL +9,380 to -1,805; SENSEX CONTROL +9,334 to +5,535; SENSEX WALL +12,633 to +90.

The four weeks it helped: NIFTY 13 Oct (both entries), SENSEX 8 Oct and 22 Oct (control). The registered category "only added costs" cannot be separated from "closed before a recovery" with this printout; both are counted in the second row.

Reading: as defined, this exit fails. It fired in 19 of 29 entries and cut a position that went on to profit in 15 of them. This agrees with the X1 finding that the stored wall changes 9 to 59 times a week: a wall drop below the strike is too common to be an exit signal on its own.

## 6. X4 (harvest, then redeploy once)

| Group | Redeployed | Losing second positions | Second positions, total | Campaign vs HARVEST | Campaign vs HOLD |
|---|---|---|---|---|---|
| NIFTY CONTROL | 6 of 13 | 1 | +3,493 | +4,039 vs +546 | below (+8,703) |
| NIFTY WALL | 4 of 7 | 0 | +6,599 | +9,777 vs +3,178 | above (+9,380) |
| SENSEX CONTROL | 9 of 13 | 3 | -339 | +10,695 vs +11,034 | above (+3,352) |
| SENSEX WALL | 5 of 6 | 2 | -666 | +7,339 vs +8,005 | below (+12,633) |

Not redeployed: no harvest (8 entries), no session left (6), no run at entry (1). The five losing second positions were -1,175, -2,013, -2,178, -3,557 and -3,242; the last two are both SENSEX, the 26 Nov and 19 Nov weeks.

Cycles in market and peak maximum loss were not printed; they are in the results files and are still owed.

Reading: redeploying added on NIFTY (10 second positions, 1 loser, +10,092) and took away on SENSEX (14 second positions, 5 losers, -1,005). The two indices disagree, so there is no general answer yet.

## 7. DIAG-1: the nine control risk exits

In all nine, both legs had usable quotes at the exit cycle and the short-leg spread was narrow (0.1 to 0.45 on NIFTY; 0.4 to 7.75 on SENSEX against prices of 166 to 618). **None was caused by a bad quote.**

| Week | Exit | Cost / credit at exit | After the breach | Overnight move before it |
|---|---|---|---|---|
| NIFTY 1 Sep | 26 Aug 12:05 | 2.16 | above the line 4 cycles, then 1.99 | none (entry day) |
| NIFTY 15 Sep | 11 Sep 09:15 | 2.86 | stayed 2.86 to 2.94 | spot 23,477.80 to 23,255.90 |
| NIFTY 29 Sep | 24 Sep 09:45 | 2.19 | stayed 2.03 to 2.28 | spot 23,446.80 to 23,271.55 |
| NIFTY 6 Oct | 1 Oct 09:15 | 2.14 | 1.80 next cycle; 2 of 5 opening cycles above | spot 22,620.45 to 22,524.60 |
| NIFTY 13 Oct | 8 Oct 11:30 | 2.35 | stayed 2.04 to 2.15 | none (intraday fall) |
| SENSEX 3 Sep | 31 Aug 10:20 | 2.01 | moved between 1.88 and 2.08 | small |
| SENSEX 10 Sep | 8 Sep 09:15 | 2.47 | rose to 2.84 | spot 76,132.81 to 75,843.83 |
| SENSEX 1 Oct | 28 Sep 10:45 | 2.00 | moved between 1.98 and 2.06 | spot 73,895.74 to 73,589.11 |
| SENSEX 22 Oct | 22 Oct 09:15 | 3.46 | stayed 2.64 to 3.47 | spot 73,852.90 to 73,181.52 |

- Four exits were at 09:15. Three of those stayed above the line for all five opening cycles; one (NIFTY 6 Oct) did not.
- Four exits were marginal: the cost touched the line and moved either side of it (NIFTY 1 Sep, NIFTY 6 Oct, SENSEX 3 Sep, SENSEX 1 Oct). In all four, the 3x arm lost more.
- Five followed a clear move, four of them overnight.

Reading: the stops were real prices. The earlier idea that opening quotes caused them stays withdrawn. The marginal ones were not rescued by waiting.

## 8. What stands after this

1. HOLD against HARVEST is still split by index: NIFTY control favours hold, SENSEX control favours harvest. Unchanged.
2. A wider stop is not the answer for the control position.
3. The wall-drop exit, as defined, is rejected. The definition is not to be adjusted on these weeks.
4. Redeploy after harvest: NIFTY for, SENSEX against.
5. The WALL entry beat CONTROL on HOLD in total on both indices over 7 and 6 weeks, but the wall distance still varies week to week, so the comparison stays confounded as recorded for X1.

## 9. Still owed

- R3 loss as a share of maximum loss; X4 cycles in market and peak maximum loss (from the results files).
- Box test output for PR #50 has not been pasted to the engine.
- Strike selection and charges are still not rechecked by separate code.
