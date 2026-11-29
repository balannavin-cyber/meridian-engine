
## §S108 — Session 108: the V2 writer hook is in the live gamma script with its flag off; ADR-033 accepted; a futures-OI table and its writer role exist (2026-11-26 → 11-29)

Doc Protocol v5.1: a table of what changed, no narrative. Decision: ADR-033 §10. Detail: ENH-150 (update);
`tech_debt.md` S108 paragraph; `docs/research/s108/`; STREAMS X11, X13. Recorded at the S108 doc-close (2026-11-29).

**§A — code.**

| Component | Kind | State |
|---|---|---|
| `compute_gamma_metrics_local.py` | live writer of `gamma_metrics`, `gex_strike_snapshots` | **Changed 2026-11-28 (`b9ecffa`):** three insertions call the V2 hook after the V1 writes and print `gamma_v2_status=<status>` once per run. V1 payloads, exit code and stdout otherwise identical on 486 of 486 golden runs. sha256 `68316364…` |
| `gamma_v2_writer.py` | hook | `write_v2_bounded`: runs `write_v2` in a daemon thread, joins with `MERDIAN_GAMMA_V2_TIMEOUT_S` (default 10 s). Statuses: `DISABLED`, `SKIPPED_SHADOW`, `NO_ROWS`, `INPUT_ERROR`, `WRITE_ERROR`, `OK n=<rows>`, `TIMEOUT`, `THREAD_ERROR`. **Off unless `MERDIAN_GAMMA_V2=1`.** sha256 `b93ff77e…` |
| `tests/test_gamma_v2_hook_isolation.py`, `tests/test_gamma_v2_hook_patch_roundtrip.py` | offline tests | New (`cee6654`). Pass on Local and on the box (3.10.12). Not in `tests/run_offline.sh` |
| `scripts/gamma_v2_writer_hook_patch.py` | patch script | Calls `write_v2_bounded`; applied once to produce `b9ecffa` |

**§B — tables.**

| Component | Kind | Reads / written by | State |
|---|---|---|---|
| `gex_strike_v2`, `gex_run_v2` | tables | written by the backfill only, until stage two | **19,224 runs**, 2026-05-25 → 2026-11-26, all `v2-1.2-gss` (26 Nov: 174 runs, 32,934 strike rows, written 2026-11-27). Live rows will carry `v2-1.2` |
| `p3b2_invariant_checks` | table | `p3b2_sweep` by hand | D1 (planted faults) run on production 2026-11-27 18:28 IST and rolled back: 7 of 7, no row left. **No job** |
| `public.futures_oi_1m` | table (RLS on) | writer `services/futoi` as `futoi_w` (not yet started); readers `merdian_ro`, `service_role` | **CREATED 2026-11-29 about 15:20 IST** by the operator (`sql/2026-11-30_futoi_futures_oi_1m.sql`, on branch `foi/live-ingest` at `1a91342`). One row per index-futures contract per minute. `ts` is true UTC, **not** the `hist_*` convention. Empty at this close. Owner lane: futures OI (STREAMS X13) |
| `data_contracts` | rows | contract runner | Two rows added 2026-11-29: `futures_oi_1m:NIFTY`, `futures_oi_1m:SENSEX` (tier 3, cadence 1, freshness 5). They read MISSING until the writer runs, and at every 09:15 cycle |

**§C — roles.**

| Role | State |
|---|---|
| `futoi_w` | **CREATED 2026-11-29.** LOGIN, NOINHERIT, connection limit 1, statement timeout 15 s, idle-in-transaction 10 s. SELECT, INSERT, UPDATE on `futures_oi_1m` only, each limited by RLS to the current IST trading day; no DELETE. Password set by the operator, recorded nowhere |

**Not changed by this section.** No view, no function, no cron line. No V1 arithmetic. The Board and Marketview are
untouched by S108 (`d7642c2`).
