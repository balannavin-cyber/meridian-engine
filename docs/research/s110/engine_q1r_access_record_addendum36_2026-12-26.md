<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum36_2026-12-26.md -->

# Engine Q1-R access record, addendum 36 (Sat 26 Dec 2026, 19:15 IST). Outcome of addenda 34 and 35

**The rebuild of 23 Dec 2026 (FX-23) is complete on both indices. From the reserved index-days only counts, times, statuses and column names reached chat. No market figure was read.**

| Item | Record |
|---|---|
| The read of addendum 35 (SENSEX 23 Dec, run by the operator ~17:13 IST) | One row: the 15:40:05 history row was written at 15:41:04 with 374 ticks stored; a count now gives 375; one spot row arrived after the write, stamped 15:29:00 and inserted at 08:50:07 on 24 Dec. 375 less 374 equals that one row |
| Cause | `backfill_cas_close_from_daily.py` (08:50 IST on weekdays) writes the previous session's 15:29 spot row when the same-day 16:20 capture missed it. Since 1 Oct 2026 it wrote five rows on three sessions (21 Oct both indices, 8 Nov both, 23 Dec SENSEX). Not daily; entered by the fix lane as an observation |
| Tool | `backfill_cycle.py` on `main` `df66903` (PR #144): the rebuild's spot reads count only rows that had arrived by the row's write time. Box tests before the run: pit-ticks pass, proof-ticks pass, proof-from pass, scoping 6/6 |
| **SENSEX 23 Dec (reserved)**, `--apply --proof-stride 2 --proof-skip-low-ticks --age-tolerance 0.21` | Check: 6 missing legs (14:25:05, 14:35:06, 14:50:06, 15:20:06, 15:25:05, 15:35:05). Proof: 10 rows left out (stored ticks of 0 or 1, 08:30 to 09:15), 36 of 82 compared, 0 different. PROVEN. Written 6; the day now holds 88 rows |
| NIFTY 23 Dec (not reserved) | Done earlier the same day: 6 rows written, 88 rows |
| Reconciler `--recompute 2026-12-23 2026-12-24`, first run (after NIFTY) | 346 expected, 346 recomputed |
| Reconciler, second run (after SENSEX; **SENSEX 23 and 24 Dec reserved**) | 352 expected, 352 recomputed: 88 open rows on each index on each day. Its six licensed columns only |
| Failed runs kept on record | NIFTY from all rows (6 rows different), NIFTY from 09:15 (1), SENSEX from 09:20 on the old tool (1: the tick count at 15:40:05). Nothing was written by any of them |

Still open, in the fix lane's register: FX-24 (nine NIFTY rows of 23 Dec, 08:30 to 09:10, with conviction counted on a calendar that had 25 Dec open). One registered correction with a proof before the Q1-R look.
