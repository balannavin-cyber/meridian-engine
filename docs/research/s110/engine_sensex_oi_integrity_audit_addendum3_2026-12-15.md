# SENSEX open-interest integrity audit — addendum 3: the chain fill (15 Dec 2026)

**Written:** 15 Dec 2026, 16:57 IST (engine lane, S110). Adds to the audit record and addenda 1–2. No reserved day was read or written.

## Operator approvals

- 08:23 IST: Fyers Prime active; this lane runs the pull and the fix.
- 16:36 IST ("Lets go"): in-place fill of `oi` on the stale chain rows, the vendor original kept in `raw`, with an audit table.

## Checks before the fill (SQL editor, read-only)

| Check | Result |
|---|---|
| Stale runs, by run, both expiries, 16–19 Nov | 167 (81 on the 19 Nov expiry, 86 on the 26 Nov expiry); same per-group counts in four separate reads |
| Legs in those runs | 82,564 |
| To change (Fyers bar exists and differs) | 32,742 |
| Already equal to Fyers | 3,788 |
| No Fyers bar earlier that day (no trade yet): kept | 46,034 |
| Keep rule (fixed before the read: on good runs, legs with no Fyers bar off from the day's first figure by under 1 % of their own total, all 8 groups) | **Passed.** 0.000 % to 0.049 %; 6 legs differ of about 121,000. These legs hold 0.02 % to 11.4 % of the book |

## The fill (operator, SQL editor as postgres, 16:52 IST)

One `DO` block (`01_fill_main.sql`, syntax checked with a Postgres parser before delivery). It creates `public.option_chain_oi_repair` (RLS on; all revoked from PUBLIC, anon, authenticated, service_role; SELECT and a policy for `merdian_ro`), logs every leg with old and new `oi` and `oi_change`, the source and the Fyers bar time, then updates `public.option_chain_snapshots`. It refuses unless: no earlier audit rows for this repair; exactly 167 stale runs; exactly 32,742 legs to change; rows updated equal rows logged; no run still equal to the day's first total afterwards.

Fill rule: `oi` = open interest of the last finished one-minute Fyers bar before the run (bar start at or before the run's minute less one minute), same expiry, strike and type, same day. `oi_change` = new `oi` less the vendor's `previous_oi` where present.

## Read-back (16:52 IST) — exact in all 8 groups

| Expiry | Day | Runs | Legs filled | Chain = Fyers | `raw` still holds the original |
|---|---|---|---|---|---|
| 19 Nov | 16 Nov | 22 | 5,131 | 5,131 | 5,131 |
| 19 Nov | 17 Nov | 23 | 5,109 | 5,109 | 5,109 |
| 19 Nov | 18 Nov | 19 | 4,504 | 4,504 | 4,504 |
| 19 Nov | 19 Nov | 17 | 4,198 | 4,198 | 4,198 |
| 26 Nov | 16 Nov | 22 | 3,306 | 3,306 | 3,306 |
| 26 Nov | 17 Nov | 28 | 4,175 | 4,175 | 4,175 |
| 26 Nov | 18 Nov | 15 | 2,636 | 2,636 | 2,636 |
| 26 Nov | 19 Nov | 21 | 3,683 | 3,683 | 3,683 |

Total 32,742 legs, 167 runs.

## Known limit

495 filled legs (246 on 16 Nov and 249 on 17 Nov, 19 Nov expiry) used a Fyers bar older than two minutes, about 11 minutes old: a short gap in the Fyers bars on those two days. The other 32,247 legs used a bar about one minute old.

## Archive

`historical_option_chain_snapshots` holds no SENSEX row for 16 Nov 09:00 to 19 Nov 16:00 IST (read 16:55 IST), under these run ids or any other. The archive block (`03_fill_archive.sql`) updated 0 archive rows and appended the repair note to the register row (confirmed 16:57 IST: `chain_repaired_noted` true). **Open item:** why the archive has no rows for those days.

## Still to do

- Rebuild of `gex_strike_snapshots`, `gamma_metrics`, `gex_strike_v2`, `gex_run_v2`, `gex_cycle_history` for the 167 runs: a prove-then-replace tool; plan put to the operator 16:55 IST, not yet approved.
- Ingest guard; chain-card content check.
- Re-read of the SENSEX 19 Nov cycle in X1, X4, PA-1 and PA-1b after the rebuild.
- The same audit on the history before 26 Aug.
- A ticket to the vendor with the counts.
