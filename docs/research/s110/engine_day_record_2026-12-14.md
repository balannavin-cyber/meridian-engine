# Engine lane: day record, Mon 14 Dec 2026 (S110)

Written 16:44 IST (clock read). Operator-run reads and applies; every figure below is from a pasted result.

## 1. Kite one-login flow, first trading morning

| Step | Evidence |
|---|---|
| Operator login about 06:48 IST; result page all steps passing | operator, 06:49 ("Done. All steps check out") |
| Retail adoption 06:48:33; tape token write and profile 06:48:32; 08:40 verify profile ok | `claude/retail/retail_to_engine_ked_first_morning_2026-12-14.md` |
| Tape ran: 75 grid points per wall, 150 labels per index | A3 read, 16:07 |
| First cycle and the day's capture | `cycle_health` day summary, below |
| **09:30 Telegram summary** | **not confirmed by the operator.** The morning is not yet counted as clean morning one of five |

## 2. Capture, 79 judged cycles (09:15 to 15:45)

OK on 79 of 79: NIFTY chain, gamma metrics, per-strike gamma, cycle history; both spot feeds; `gex_run_v2` both; `gex_strike_v2:SENSEX`; `futures_oi_eod` both; `equity_intraday_last`; tape events both.

| Not OK | Count | Cause |
|---|---|---|
| `breadth_indicators_daily` | 79 MISSING | **real**: newest 9 Dec, 3 trading days behind |
| weighted breadth, both | 78 STALE, 1 MISSING | follows from breadth |
| `option_chain_snapshots:SENSEX` and `gamma_metrics`, `gex_strike_snapshots`, `gex_cycle_history` for SENSEX | 79 DEGRADED | **range fault** (engine's, of 12 Dec): 894 complete rows against 900–1150. Corrected today, section 4 |
| `gex_strike_v2:NIFTY` | 79 DEGRADED | **range fault** (seed of 5 Dec): 118 rows against 120–180. Corrected today |
| `v_gex_pin_gross`, both | 79 MISSING | **checker fault**, section 3 |
| `futures_oi_1m`, both | 1 MISSING (09:15) | first-cycle artefact: the day's first row is stored after the checker looks. Ingest verdict pass, 2,346 of 2,346 rows |
| tape cycle, label, wall, both | 2 MISSING (09:15, 09:20) | first-cycle artefact: the tape's first grid point is 09:20, stored about a minute later |

Open item: cards carry no per-feed session start, so the first one or two cycles of every day will read MISSING for futures and tape.

## 3. Gross-pin rule card: false MISSING, cause measured, fix merged

- The view held one row per index throughout (read 09:29; parity job logged every run).
- Cause: the checker's as-of is its start (the mark plus about 1 s). The cycle's gamma run is stored 22 to 23 s after its stamp, 26 to 30 s after the mark, all rows in one instant. The checker reads this view after that. The view shows only the newest run, which is then newer than the as-of bound, so the bounded read returns nothing. A hand run at 09:31, away from the mark, read OK.
- The engine's first explanation (a half-written run) was wrong and was withdrawn on the storage-time read.
- Fix: `check_contracts_shadow.py`, on a live run an empty bounded read is repeated up to the present (S110 E2). PR #53, merge `1906581`. Local: `S110 E2 PASS`. **Not yet pulled on the box** (waits for the PA-1b replay to finish). First proof: Tue 15 Dec, 09:15 cycle.

## 4. Applies (operator, SQL editor)

| Time (IST) | What | Read-back |
|---|---|---|
| about 16:30 | Row ranges: `option_chain_snapshots:SENSEX` 900–1150 → **620–1150** (seen 692–1040 over 2,267 in-session cycles from 1 Nov); `gex_strike_v2:NIFTY` 120–180 → **90–180** (seen 104–158 over 2,111). Rule: 90 % of the lowest down to a ten, 110 % of the highest up to a ten. `gex_strike_snapshots:SENSEX` 110–270 unchanged (seen 132–260) | matched |
| 16:42:01 | `wall.move_to_stop.enabled.NIFTY` = 1 (switch on) | one open row, read as 1 |
| 16:42:49 | rollback drill: row closed | read NULL |
| 16:43:33 | switch on again | two rows, one closed, one open, read as 1 |

**State:** the expiry-day wall window is ON for NIFTY for the 15 Dec expiry. Rollback is the one `update … set valid_to = now()` statement.

## 5. Gates

| Gate | Result |
|---|---|
| SC-1, gross-pin parity, SENSEX full session | **Passed:** 88 runs 08:30:21 to 15:45:04, 88 comparable, 88 equal on all four flags, 0 unequal. NIFTY session: Wed 16 Dec |
| SC-1, gross-pin card judged by the checker | Not passed (section 3). Re-read after the fix is on the box |
| SC-2, true write time seen on real rows | **Passed:** 150 labels and 75 wall rows per index, all with `written_at`; stored 42.6 to 76.9 s after the grid time |

## 6. Code merged today

PR #51 `4dcc571` (PA-1), PR #52 `bee3239` (PA-1b), PR #53 `1906581` (checker E2). Box at `bee3239`.

## 7. Q1-R

Addenda 8, 9 and 10 of today. Addendum 10 records the operator's paste of the NIFTY Board of this reserved day; the sample ruling is owed by the operator with the consultant.
