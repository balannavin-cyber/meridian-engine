
## 15. Hand-added at the S109 doc-close (2026-12-05) — NOT produced by the generator

Each count names its source. Nothing above is edited.

| Relation | Rows / range | Source of the figure |
|---|---|---|
| `gex_run_v2`, live rows (`v2-1.2`) | from 2026-12-01: 87 runs per symbol on 1 and 2 Dec, 84 on 3 Dec | operator's counts, 1–5 Dec. 4 Dec was not counted at this close |
| `gex_run_v2`, history | 19,224 runs to 2026-11-26 as at §14. **27 Nov and 30 Nov expected to hold no rows; not read** | TD-S109-NEW-8 |
| `gex_strike_v2`, live | strikes per run 120–180 (NIFTY), 110–250 (SENSEX): the ranges written into its contract rows from a read of 1–4 Dec | `sql/2026-12-05_s109_gamma_v2_contracts.sql` |
| `expiry_contract_stop` | **6** rows | post-apply check, 4 Dec |
| `gex_cycle_history` | **6,753** rows; 43 columns; the three new columns NULL on every row | operator's read-back, 5 Dec 10:05 IST |
| `data_contracts` | + 12 rows (8 `tape_live_*`, 4 V2) | read-backs, 4 and 5 Dec |
| `index_futures_snapshots` | **152** rows on each of nine trading days, 2026-11-20 → 12-03 | operator's read, 4 Dec 07:23 IST |
| `option_chain_snapshots` | first row 2026-08-24 10:00:05 UTC for both symbols; two expiries per cycle, each with its own `run_id` (174 run ids on a full day; 168 on 3 Dec); one `ts` per run for all legs; the front expiry's `run_id` equals the gamma `run_id` (78 of 78 on 30 Nov) | operator's reads, 4–5 Dec |

**Measured about stored inputs in S109.**

- `option_chain_snapshots` has indexes on `run_id`, on `(run_id, strike, option_type)` (unique) and on
  `(ts DESC, symbol, expiry_date)`; none leads with `symbol`. A count by symbol and date over months timed out;
  the H1-B replay read it by `run_id` taken from `gamma_metrics`.
- NIFTY runs on 2026-08-25 have no chain rows stored (73 runs returned `NO_FORWARD` in the replay).
- The four `tape_live_*` tables use `ts_ist`, not `ts`, as their time column.
- `v_gex_strike_walls` and `v_gex_strike_rank` are scoped to the latest run; history is compared through per-run
  copies of their bodies, not through the views (AR §D.64.14).
- The offline `tape_events:NIFTY` and `tape_chain_events:NIFTY` products read MISSING on 30 Nov, newest day
  2026-11-06 (the order-flow lane's to explain).
