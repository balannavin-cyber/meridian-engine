<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum34_2026-12-26.md -->

# Engine Q1-R access record, addendum 34 (Sat 26 Dec 2026, 10:55 IST). Entered before the runs

**What:** the fix lane's rebuild of the history rows missing on 23 Dec 2026 (FX-23), and the session reconciler's second pass after it. This is repair of stored rows, not research. No result is computed from them.

| Item | Record |
|---|---|
| Reserved index-days touched | **SENSEX 23 Dec 2026** (rebuild and reconciler) and **SENSEX 24 Dec 2026** (reconciler only: the held-cycle streak carries across dates). NIFTY 23 and 24 Dec are not reserved |
| Tools | `backfill_cycle.py history` on `main` `6c27f37` (PR #136), with `--apply --proof-stride 2 --proof-from 09:15 --age-tolerance 0.21`; then `reconcile_gex_cycle_history_session_local.py --recompute 2026-12-23 2026-12-24` |
| What the tools print | Counts of runs and rows; IST times of missing runs and of differing proof rows; column names of differing columns; `PROVEN` or `NOT PROVEN`; rows written; per leg `open_rows` and `carry_from`. No price, strike, open interest, gamma or any other market figure |
| What reaches chat and project knowledge | Those counts, times, statuses and column names only |
| What is written | Only the rows of runs that have none (six on NIFTY at the 09:39 check; SENSEX to be counted by its own check), and the reconciler's six licensed columns on 23 and 24 Dec |
| Not done | No reserved day's figures are read into chat. No error text from a reserved day is pasted unless its digits were replaced by `#` in the SQL itself |

Ruled by the engine on the fix lane's report of 26 Dec ~10:50 IST. The outcome is entered in the next addendum.
