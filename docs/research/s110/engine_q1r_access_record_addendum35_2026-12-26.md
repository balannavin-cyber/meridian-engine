<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum35_2026-12-26.md -->

# Engine Q1-R access record, addendum 35 (Sat 26 Dec 2026, 17:15 IST). Outcome of addendum 34 so far, and one read entered before it runs

## 1. Outcome so far (from the fix lane's reports of 13:15, 13:30 and 17:10 IST)

| Run | Result |
|---|---|
| NIFTY 23 Dec (not reserved), proof from 09:15 | NOT PROVEN, 37 of 82 compared, 1 row different (09:15:05; the writer saw one tick). Nothing written |
| NIFTY 23 Dec, proof from 09:20 (rows with stored ticks of 0 or 1 left out: ten rows) | DONE; the missing rows are written |
| **SENSEX 23 Dec (reserved)**, proof from 09:20 | NOT PROVEN, 36 of 82 compared, 1 row different: 15:40:05, column `session_gate_ticks` only. Nothing written. Reached chat: counts, times and column names only |
| Reconciler | Not yet run |

## 2. Read entered before it runs

| Item | Record |
|---|---|
| Reserved index-day | **SENSEX 23 Dec 2026** |
| Why | To find why the stored tick count of the 15:40:05 row differs from the rebuilt one: whether spot rows stamped at or before 15:40:05 were inserted after that row was written |
| Statement | The fix lane's single read-only statement of 26 Dec 17:10 IST, run by the operator in the SQL editor: one row of `gex_cycle_history` (SENSEX, 15:40 to 15:41) against counts of `market_spot_snapshots` rows for that day |
| What it returns | The row's time and write time; the stored tick count; the count of spot rows now; the count that arrived after the write; and the stamp and arrival times of those late rows. **No spot value, no price, no open interest** |
| What reaches chat and project knowledge | Those counts and times only |

## 3. Reconciler, changed order

`--recompute 2026-12-23 2026-12-24` may run now for NIFTY's new rows and again after SENSEX is written. Its second pass recomputes from the stored rows, so a second run changes nothing it should not. It writes only its six licensed columns, on both indices, and prints counts only. Covered by addendum 34.
