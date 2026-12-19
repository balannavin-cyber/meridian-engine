<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum48.md -->

# MERIDIAN TRADE experiment register, addendum 48: ENTRY-1F retention check; a secret shown in the conversation

Engine lane, Sat 19 Dec 2026, written 12:12 IST.

## 1. Retention check for ENTRY-1F (addendum 47, section 3): closed

Evidence: the operator's read of `cron.job` (12:12 IST; job names, schedules, active flags and commands; no market row), and a search of the repository for deletes.

| Finding | Detail |
|---|---|
| Scheduled jobs | 30 rows; **4 active**: job 39 (`build_market_breadth_latest`), 46 (`prune-market-ticks`), 47 (`p3b_invariants`), 48 (`gross_pin_parity`) |
| The only active delete | Job 46 removes `market_ticks` rows older than one hour. `market_ticks` is not read by the ENTRY-1 code |
| The old cleanup | Job 19 (`cleanup_gamma_engine_daily`) is **inactive** |
| Tables the ENTRY-1 code reads | `option_chain_snapshots`, `gex_run_v2`, `gex_strike_v2`, `gex_strike_snapshots`, `gamma_metrics`, `gex_cycle_history`, `market_spot_snapshots`, `india_vix_history`, `futures_oi_eod`, `index_futures_snapshots`, `market_breadth_intraday`, `trading_calendar`, `expiry_contract_stop`, `data_contamination_ranges`, `active_breadth_universe` |
| Deletes of those tables in the repository | Only inside backfill, rehearsal, fixture and test scripts, each run by hand on a named window; no scheduled one |
| Practice | The August entries were read in full on 19 Dec, about 16 weeks after they were stored |

Nothing scheduled removes an ENTRY-1 input before February. Not covered by this check: a manual delete, and what job 39 does inside the database (it was not opened; its name says it builds).

## 2. A secret was shown in the conversation (the engine's error)

The engine asked for the `command` column. Twenty-five of the stored commands carry a request-header secret for the old Supabase ingest functions, in plain text, and it is now in the engine's conversation record. The value is not repeated here or anywhere else. All twenty-five jobs are inactive.

- The engine should have asked for job id, name, schedule and active flag, and for the commands of active jobs only.
- For the operator to decide: if those ingest functions are still deployed, change that secret; and remove the 26 inactive jobs so the secret no longer sits in `cron.job`.
- To be filed as a tech-debt row at close: a plain-text secret stored in scheduled-job commands.

## 3. Noted in the same read

Job 48 (`gross_pin_parity`) is still scheduled every minute in market hours. Its dates are 14 and 16 Dec, so it now writes nothing. Its removal is already on the engine's list.
