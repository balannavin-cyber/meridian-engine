> **STATUS UPDATE (2026-11-03 22:20 IST): Phase 2 is decided, built and live. Read `claude/anon_plug_RESULT_S104.md` first.** Sections 1–3 below (measured state, Phase 1, what Phase 1 does not do) remain accurate. Section 4 ("decision owed") is closed: Marketview now reads through same-origin `/rest/v1/` (nginx to Supabase REST, GET/HEAD only, server-held `marketview_ro` token); the production bundle has no Supabase URL or key. Still open: revoke anon SELECT on the 48, rotate the anon key (update the nginx snippet `apikey` at the same time), replace committed `.env`, standing check.

# Marketview / anon-key exposure — engine-stream plan and measured state (S104, written Tue 2026-11-03 ~19:10 IST)

Answers `claude/brief_marketview_anon_key_exposure.md` (tape stream, 2026-11-03 18:40). This file records what the engine stream **measured** and **changed** before the Phase 2 build.

## 1. Measured before any change (read-only, `bin/roq.sh` as `merdian_ro`; C1/C2/C3/C4 of the brief)

- The anon key is in the bundle (1 JWT, role `anon`, no `service_role`); from the production box with no Google session, `GET /rest/v1/gex_strike_snapshots` returned HTTP 200 with rows (C3 PASS = exposure confirmed).
- `anon` could SELECT **265 relations** (251 in `public`: 175 tables, 76 views; plus 14 in `cron`, `net`, `extensions`, `realtime`, `storage`). In `public`: **116 tables with RLS off (about 30.8 GB)**, 12 readable through policies, 47 with RLS on and no anon policy (empty reads).
- Open and sensitive (RLS off, anon SELECT): `capital_tracker`, `trade_log`, `app_settings`, `exit_alerts`, `eq_watchlist`, the `option_execution_*` and `signal_*outcome*` families, plus vendor-derived history: `option_chain_snapshots` (4.8 GB), `hist_option_bars_1m` (19 GB), `historical_option_chain_snapshots`, `market_ticks`, `eq_price_daily`. (Contents were not read; the 8 probes only confirmed HTTP 200.)
- `anon` held `MAINTAIN` (PG17) on ~190 `public` relations; not exercisable through the REST API. The DELETE/INSERT/UPDATE grants found sit in `cron`, `net`, `storage`, `realtime` (platform defaults); the REST API returns 406 for those schemas, so they are not reachable (probed).
- **Write path that was open: five SECURITY DEFINER functions executable by `anon`**, owner `postgres`: `insert_option_chain_batch` (inserts + updates `gamma_metrics.net_gex`), `insert_option_chain_run`, `trigger_ingest`, `trigger_ingest_nifty`, `trigger_ingest_sensex` (use `pg_net`; presumed to call the retired Edge Functions with `x-cron-secret`, inference not read). 34 more functions were executable by anon with invoker rights.
- Frontend (bundle audit): `.from()` names 39 relations; all quoted relation names = **43**; `rpc()` = `update_parameter` only (not executable by anon since S90-E). The `_1pct` wrappers are `security_invoker`, so five source views are also needed: `v_gex_abs_exposure`, `v_gex_greeks_l2_net`, `v_gex_greeks_l2_strike`, `v_gex_net_gamma_river`, `v_gex_strike_terrain`. **Allow-list = 48.**
- Engine scripts use `SUPABASE_SERVICE_ROLE_KEY` first and `SUPABASE_ANON_KEY` only as a fallback.

## 2. Phase 1 — applied 2026-11-03 ~18:58 IST (operator, Supabase SQL editor, one execution)

`sql/2026-11-03_s104_anon_shrink.sql` (rollback `sql/2026-11-03_s104_anon_shrink_ROLLBACK.sql`): `REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon`; `GRANT SELECT` on the 48; default privileges revoked for `postgres` in `public`; `EXECUTE` revoked from PUBLIC/anon/authenticated on the five functions and re-granted to `service_role`.

Verified: catalogue `anon_select` 48, `anon_maintain` 0, `anon_exec_write_fns` 0. The 48 relations unchanged vs the before-snapshot (47 rows + `v_dealer_flow_sim` 500, known timeout TD-S81-NEW-4); the 8 sensitive probes went from 200 to 401. Marketview Board and Health render with data.

## 3. What Phase 1 does NOT do

- The 48 relations stayed public by key until the Phase 2 proxy (now live); they are still anon-readable until the revoke step.
- 34 non-write functions remain executable by anon; `authenticated` privileges (TD-S92-NEW-4) and duplicate anon policies (TD-S103-NEW-11) untouched; the PUBLIC default for EXECUTE on new functions is not changed.
- The retired Edge Functions and their `x-cron-secret` are still deployed.
- API-log review for use of the two insert RPCs and `trigger_ingest*` in the last 7 days: owed.

## 4. Standing facts for the other streams

- Tape: the six `tape_*` tables have RLS on and no anon grant (ADR-031 D6). Keep it that way. A `/tape` page needs its own role and token; it does not work through the Marketview proxy (see RESULT doc section 5).
- Retail: separate Supabase project; this exposure does not apply. Do not point any retail component at the engine project's keys.
- Register mapping: TD-S89-NEW-5 audit done; TD-S81-NEW-2 partly done; TD-S84-NEW-5 closed for `public`; TD-S92-NEW-4, TD-S103-NEW-11, TD-S90-NEW-8 open.
