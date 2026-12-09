<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/rulings_mr_foi3.md -->
# MR-FOI3 rulings (operator, Sat 2026-11-28; engine and operator, 8–9 Dec 2026)

| # | Ruling | Time (IST) |
|---|---|---|
| R3-A | This lane writes the live futures-OI code and DDL on its own branch. DDL, role, grants, cron/unit and `data_contracts` rows are engine-owned: authored as drafts here, applied by the operator, entered in STREAMS §3. | 16:27 |
| R3-B | The lane tree is a new worktree `~/meridian-foi`, branch `foi/live-ingest` from `origin/main` (`b24ff39`). | 16:27 |
| R3-C | Stage 1 deploys on the current production box. | 16:27 |
| R3-D | The build follows the OFL 2b discipline (`futoi_live_build_discipline_2026-11-28.md`). | 16:34 |
| R3-E | Dedicated write role `futoi_w`: INSERT/UPDATE/SELECT on `futures_oi_1m` only, RLS to the IST trading day, statement_timeout 15 s, idle-tx 10 s, CONNECTION LIMIT 1. Its DSN is in its own mode-600 file. | 17:31 |
| R3-F | Stage 1 plan rulings Q-OP-1…9 (as in the plan §18): (1) deploy here, MemoryMax = 2× replay peak RSS (floor 256M), rss-cap = 1.5×; (2) one process per session; (3) `trading_day` generated column; (4) DH-904 classed with 429 as throttle; (5) 30 of 377 Dhan-skipped grid points is a verdict threshold, not a stop; (6) CLEAR_STALE_S = 180; (7) write the symbol that resolves, verdict fails; (8) operator generates the `futoi_w` password; (9) Stage 0a files committed with `git add -f` at the lane close. | 18:07 |
| R3-G | Review changes: the unit runs as `ssm-user`; Dhan credentials re-read per call; the Dhan auth stop is day-scoped, never the cross-day latch; a missing calendar-gate credential refuses (exit 2); transient Dhan faults never stop; the hung-run monitor gap goes to the engine (Q-EN-7). | 18:07 |
| R3-H | H2 Board views approved with changes: (1) index pre-check, and R8 over 1 s is a stop; (2) Fyers values operator-only, stated in the view COMMENT; (3) apply after 16:00 IST. Re-posted as `futoi_board_view_FINAL_2026-12-09.md`; the DRAFT is superseded. Source: `claude/engine_review_futoi_board_view_2026-12-09.md` §1. | 9 Dec ~07:45 |
| R3-I | H3 closed as "not needed". Missing after-close reads (7 Dec, all six contracts; 30 Nov, the two FEB contracts) stay unfilled. The official file supersedes the after-close read for day-to-day use. The 15:55 read stays in the writer until about five sessions of 15:45-vs-15:55 data exist; dropping it later is its own gated writer change. Source: same review §2. | 9 Dec ~07:45 |
| R3-J | `service_role` default privileges on `futures_oi_eod` (and on the H2 views) are left as the Supabase default. Operator ruling relayed in `claude/engine_to_futoi_2026-12-09.md` item 4. | 9 Dec 07:03 |
| R3-K | Fyers-sourced values are for the operator only. Before any subscriber release, the fallback is removed or Fyers' redistribution terms are confirmed in writing. Source: engine review change 2. | 9 Dec ~07:45 |
| R3-L | No Board role, grant or route for the futures views until the engine builds the Board tile. `marketview_ro` is not widened. Until then only `postgres` reads the views. Source: engine review §1, answers 1–2 (under the operator's rulings (a)–(c) of 8 Dec). | 9 Dec ~07:45 |
| R3-M | Day-to-day futures OI comes from the official NSE/BSE UDiFF end-of-day files (`futures_oi_eod`) only. The NIFTY near-month intraday OI direction is held back on the Board. Source: `futoi_close_oi_check_record_v2_2026-12-08.md`; built into E4 and H2. | 8 Dec |
