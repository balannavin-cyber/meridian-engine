# Experiment register, addendum 1: X4, X3, R3, DIAG-1 and the cycle-list correction

Engine lane. Sun 13 Dec 2026, 20:50 IST. Read with `claude/meridian_trade_experiment_register_2026-12-13_v2.md`. Entered **before** any of these is run on market data. Source: the consultant's review of X1c, relayed by the operator at 20:32 IST (eight rulings).

Everything below runs on weeks already used, so every result is exploratory. A favourable result is not a validation. No further outcome-driven variant on these weeks will be presented as one. Nothing here authorises live trading or capital.

Also ruled, and adopted: the "17.6 %" and "20.7 % on margin" figures are withdrawn as performance statements. They applied one December margin snapshot to historical weeks. Margin percentages are not quoted again until historical margin can be estimated.

## Registered

| ID | What is run | Exact rules | What is reported |
|---|---|---|---|
| FIX-1 | Corrected weekly cycle list | A day belongs to a cycle only if it is not marked closed in `trading_calendar` and spot took more than one value in that day's gamma runs. X1c took 2 Oct 2026, a holiday with repeated closing prints, as an entry day for SENSEX expiry 8 Oct | That cycle rerun from its correct first day; the original X1c record is kept unchanged in its own file; the corrected record is separate |
| X4 | Harvest and redeploy, as a weekly campaign | First position exactly as the X1 HARVEST arm. If it closed by HARVEST: one new spread, chosen by the same entry rule from the 10:00 run of the next session of the cycle, never on expiry day; one lot; harvest at half its own credit; risk exit at twice its credit. At most one redeployment a week. No redeployment after a risk exit. Lots never increase | Per week and entry: HOLD, HARVEST, and the campaign (both positions): rupees after costs, charges, cycles in the market out of the week's grid points, the larger maximum loss carried, whether the redeployment lost, and the reason when no redeployment happened |
| X3 | Wall exit added to the price risk exit | X1 exits kept. Signal at a cycle when the stored put wall of the front expiry, taken from rows stored by that cycle's run time, is at or below the short strike on two consecutive stored rows, having been above the short at some cycle since entry. Rows with no wall are skipped. The position closes at the next cycle with usable quotes, at executable sides. The price risk exit still comes first | Per week and entry: the X1 result and the X3 result side by side; the exit reason of each; the number of signal cycles; then the count of weeks where the wall exit (a) avoided a larger loss, (b) closed before a recovery, (c) only added costs, (d) changed nothing because another exit came first |
| R3 | One wider risk exit | HOLD and HARVEST with the risk exit at three times the credit in place of twice. No other multiple is run on these weeks | Side by side with the base: rupees, worst point reached, worst week, and the loss as a share of the maximum loss |
| DIAG-1 | Quotes around all nine risk exits of X1c | No rule involved. For each: the legs' bid and ask, each spread, usability, cost to close, cost as a multiple of the credit, and spot, at 09:15, 09:20, 09:25, 09:30, 09:45 of the exit day, at the exit cycle with two cycles before and four after, and at the last cycle of the previous session | Whether each breach of the risk line was a single cycle or persisted, and whether it came with an overnight move in spot |

Both entries are run: CONTROL on every cycle; WALL on cycles that have a stored wall. X3 needs a stored wall history and so runs only from the weeks of 6 Oct 2026.

## Limits stated in advance

- The columns that tell a change of wall ranking from a change of the wall window exist only from 5 Dec 2026; on these weeks the two cannot be separated.
- "Two consecutive stored rows" is the engine's choice, made before any run, because the stored wall changed 9 to 59 times a week in X1.
- CHK-1 did not cover strike selection or charges. Those remain unverified by separate code.
- The engine's earlier remark that opening quotes are the least reliable of the day is withdrawn as unproven; DIAG-1 is the test of it.

## Code

`run_x4_x3.py` (X4, X3, R3, FIX-1), `diag_x1_risk_exits.py` (DIAG-1), and a next-cycle signal exit in `merdian_compute/situations/harvest.py`. Tests in the engine's sandbox before delivery: ledger 12 cells and 22 mutants; runner 8 cells and 10 mutants.
