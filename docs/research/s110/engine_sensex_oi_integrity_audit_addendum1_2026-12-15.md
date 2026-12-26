# SENSEX open-interest integrity audit — addendum 1 (15 Dec 2026)

**Written:** 15 Dec 2026, 08:19 IST (engine lane, S110). Adds to `claude/engine_sensex_oi_integrity_audit_2026-12-15.md`. Reads run by the operator on the production box at 08:16 IST (02:46 UTC), read-only, no reserved day.

## A. Cause — 16 Nov, SENSEX, 19 Nov expiry, 77 snapshots from 09:20

| | Stale snapshots | Live snapshots |
|---|---|---|
| Count | 22 | 55 |
| Rows per snapshot | 488 | 488 |
| Rows where stored OI = the vendor's `oi` in `raw` | 488 of 488 | 488 of 488 |
| Rows where stored OI = the vendor's `previous_oi` | 467 of 488 (every stale snapshot) | 217 to 268 |
| Rows whose volume still equals the day's first | 234 to 269 | 234 to 282 |

**Reading.** The stored figure is the figure the vendor sent (488 of 488). In the stale snapshots the vendor's "today" open interest equals its own "previous day" figure on 467 of 488 legs. Volume moved in the stale snapshots as much as in the live ones. So: the vendor (Dhan) reply carried the previous day's open interest in place of the live one, for nearly the whole SENSEX book, on scattered calls, while quotes and volume were live. Our ingest stored it faithfully; it has no fallback for open interest (`ingest_option_chain_local.py`, `extract_option_rows`). **Why the vendor did this is not established.**

## B. Downstream — stored SENSEX rows built on a stale chain run (19 Nov expiry)

| Day | Stale chain runs | `gex_run_v2` | `gamma_metrics` | `gex_cycle_history` |
|---|---|---|---|---|
| 16 Nov | 22 | 22 of 77 | 22 of 77 | 21 of 76 |
| 17 Nov | 23 | 23 of 77 | 23 of 77 | 23 of 77 |
| 18 Nov | 19 | 19 of 77 | 19 of 77 | 19 of 77 |
| 19 Nov | 17 | 17 of 77 | 17 of 77 | 17 of 77 |

Every stale chain run produced gamma rows. 81 runs in all. The 26 Nov expiry (stale on 22, 28, 15, 21 snapshots) was not joined here; `gex_strike_snapshots`, walls, pin and DEX were not read but are built from the same runs.

## C. Contamination register

Twelve columns read; five rows present (ids 1–5), including `SENSEX-CHAIN-OI-VOL0-2026-09-25` (an earlier SENSEX vendor open-interest fault, TD-S95-NEW-1) and `HOLIDAY-FROZEN-CHAIN-2026-10-02`. A new row `SENSEX-CHAIN-OI-PREV-2026-11-16` is given to the operator to insert.

## Repair route (operator, 08:17 IST: "We still have fyers as a proven alternative")

Fyers one-minute option bars with open interest for SENSEX, 16–19 Nov, expiries 19 and 26 Nov; validated against the good Dhan snapshots of the same days before use; originals never overwritten; derived gamma rows rebuilt from the repaired figures. The engine's earlier statement that the figures could not be recovered was wrong: they cannot be recovered from Dhan.
