# MERIDIAN System Map

**Market Structure Intelligence & Options Decision Engine**

---

| Field | Value |
|---|---|
| Document | `MERDIAN_System_Map.md` |
| Location | `docs/registers/` |
| Type | File / table / runner / orchestration index — "what lies where" lookup |
| Established | 2026-05-09 (Session 23 — created per Doc Protocol v4 Rule 9.1) |
| Update rule | Inline, same commit as the code change. Update triggers in Doc Protocol v4 Rule 1. |
| Source authority | `merdian_reference.json` is the machine-queryable inventory; this Map is the human-readable, lookup-optimised layer above it. When the two disagree, the JSON wins on file paths and exact statuses; this Map wins on architectural narrative and pipeline ordering. |

---

## Purpose

A single answer to "where does X live? what writes to what? what calls what?" Replaces digging through V17/V18/V19 master appendices for routine inventory questions. Used at session start (CLAUDE.md Rule 0 read order #3) to ground decisions in current architecture.

This is the **production** map. Research scripts (`experiment_*.py`, etc.) are not catalogued here — they live in `docs/research/` and `merdian_reference.json`. Patches, hotfix scripts, and one-off migrations are not catalogued unless they introduce permanent infrastructure.

## How to read this map

- **Status column** uses the JSON's status taxonomy (ACTIVE / LIVE / STABLE / PRODUCTION / DISABLED / RETIRED). Where the JSON's status is verbose, this Map summarises and links the JSON entry for full text.
- **Per-row links to JSON** are by file or table name. Look up `merdian_reference.json` → `files.<name>` or `tables.<name>` for the canonical entry.
- **Sections are domain-scoped, not alphabetical.** Within a section, ordering is by execution order or architectural prominence.

---

## §A — Script index (production scripts)

### A.1 Capture & ingest layer (data acquisition)

| Script | Local | AWS | Reads | Writes | Status |
|---|---|---|---|---|---|
| `capture_market_spot_snapshot_local.py` | ✅ | ✅ | Dhan REST `/marketfeed/quote/index` | `market_spot_snapshots` | ACTIVE |
| `capture_index_futures_snapshot_local.py` | ✅ | ✅ | Dhan REST + dynamic contract resolution | `index_futures_snapshots` | ACTIVE — V17E dynamic contract |
| `ws_feed_zerodha.py` | ✅ | ❌ | Zerodha KiteTicker WebSocket (NIFTY full chain) | `option_chain_snapshots` (Zerodha rows) | ACTIVE — Session 13 task registered |
| `ingest_option_chain_local.py` | ✅ | ✅ | Dhan REST option chain | `option_chain_snapshots` (live cadence), `historical_option_chain_snapshots` (HOCS — point-in-time 5m historical archive; S35 cataloguing) | ACTIVE — currently failing 401 on Local (V18A) — name is misleading: writes both live AND historical archive |
| `ingest_breadth_from_ticks.py` | ✅ | ✅ | Dhan tick feed | `market_breadth_intraday`, `equity_intraday_last` | ACTIVE — C-08 fix 2026-04-19 |
| `ingest_equity_eod_local.py` | ✅ | ✅ | Dhan REST EOD | `equity_eod` | ACTIVE — cursor-gated full coverage |
| `capture_postmarket_1600.py` | ❌ | ✅ | Dhan REST | `market_spot_snapshots` (16:00 close) | ACTIVE (AWS only) |
| `run_market_close_capture_once.py` | ❌ | ✅ | Dhan REST | end-of-day snapshots | ACTIVE (AWS only) — V18A AWS parity |

### A.2 Compute layer (5-min cycle, runs in Step order within `run_option_snapshot_intraday_runner.py`)

| Script | Local | AWS | Reads | Writes | Status |
|---|---|---|---|---|---|
| `build_market_state_snapshot_local.py` | ✅ | ✅ | `option_chain_snapshots`, `gamma_metrics`, `market_breadth_intraday`, `momentum_snapshots`, `volatility_snapshots`, `iv_context_snapshots` | `market_state_snapshots` | ACTIVE — V18A `flip_distance_pct` canonical |
| `compute_gamma_metrics_local.py` | ✅ | ✅ | `option_chain_snapshots` | `gamma_metrics` (with V18A `gamma_zone` field) | ACTIVE |
| `compute_iv_context_local.py` | ✅ | ✅ | `option_chain_snapshots` | `iv_context_snapshots` | ACTIVE — runs morning via `MERDIAN_IV_Context_0905` |
| `compute_volatility_metrics_local.py` | ✅ | ✅ | `option_chain_snapshots`, India VIX | `volatility_snapshots` | ACTIVE — IV=0 filter, ATM fallback | — compute_volatility_metrics_local.py — S48 FIX: TARGET_TABLE corrected from hardcoded "compute_volatility_metrics" (non-existent, 404 graceful handler) to canonical "volatility_snapshots" per ADR-006. Reads from volatility_snapshots for prior-cycle history. Writes to volatility_snapshots (production, no shadow post-S48). Both AWS + LOCAL fixed. Silent failure for 2+ months due to 404 handler exiting exit_code=0.
| `build_momentum_features_local.py` | ✅ | ✅ | `market_spot_snapshots`, `market_spot_session_markers` | `momentum_snapshots` | ACTIVE — `ret_session` live (ENH-01) |
| `build_wcb_snapshot_local.py` | ✅ | ✅ | constituent ticks | `weighted_constituent_breadth_snapshots` | ACTIVE — continues even when Dhan options auth broken |
| `build_trade_signal_local.py` | ✅ | ✅ | `market_state_snapshots`, ICT pattern context **— superseded S76: the `ict_htf_zones` attach raises `42703` on every call and has never returned a row (§S76.A)** | `signal_snapshots` | ACTIVE — 6 ENH-35 changes applied (ADR-007 codification) + 4 ICT columns |
| `build_signal_regret_log_v1.py` | ✅ | ❌ | `signal_snapshots`, `market_spot_snapshots` | `signal_regret_log` | ACTIVE — 614 rows (V18A baseline) |

### A.3 ICT layer (Inner Circle Trader pattern detection)

| Script | Local | AWS | Reads | Writes | Status |
|---|---|---|---|---|---|
| `build_ict_htf_zones.py` | ✅ | ✅ | `hist_spot_bars_5m`, `hist_spot_bars_15m`, etc. | `ict_htf_zones` | PRODUCTION — ENH-37, patched Session 15. **Superseded S76 — its invoker is unresolved:** on no crontab, no systemd unit, no orchestrator, and its Windows task is Disabled; it nonetheless runs, **once daily**, with start times spread 00:18–04:00 UTC across 16 sampled weekdays, and it **did not run at all on 2026-09-10** — the only pipeline script absent on an otherwise normal day. §S76.D. |
| `build_ict_htf_zones_historical.py` | ✅ | ❌ | historical OHLCV | `ict_htf_zones` (backfill) | PRODUCTION — historical builder, patched Session 15 |
| `detect_ict_patterns.py` | ✅ | ✅ | `hist_spot_bars_5m`, `ict_htf_zones` | `hist_pattern_signals` | PRODUCTION — ENH-37 |
| `detect_ict_patterns_runner.py` | ✅ | ✅ | runner harness | calls `detect_ict_patterns` | PRODUCTION — ENH-37, wired by `patch_runner_ict.py` |
| `detect_po3_session_bias.py` | ✅ | ❌ | `hist_spot_bars_5m`, sweep events | `po3_session_state` | ACTIVE — ENH-75 SHIPPED 2026-04-29 |
| `build_atm_option_bars_mtf.py` | ✅ | ❌ | `option_chain_snapshots` | `hist_atm_option_bars_5m`, `hist_atm_option_bars_15m` | STABLE — 27,082 + 9,601 rows |
| `build_hist_pattern_signals_5m.py` | ✅ | ❌ | `hist_spot_bars_5m`, `ict_htf_zones` | `hist_pattern_signals` (backfill) | STABLE — 6,318 rows |
| `build_spot_bars_mtf.py` | ✅ | ❌ | `market_spot_snapshots` | `hist_spot_bars_5m`, `hist_spot_bars_15m` | STABLE — ENH-71 instrumented, 42,324 rows |

### A.4 Runners & orchestration

| Script | Local | AWS | Purpose | Status |
|---|---|---|---|---|
| `run_option_snapshot_intraday_runner.py` | ✅ | ❌ | Live 5-minute options runner — Steps 1–8 including signal build | ACTIVE — V18E CREATE_NO_WINDOW |
| `run_merdian_shadow_runner.py` | ❌ | ✅ | AWS shadow 5-minute cycle | ACTIVE — V18E breadth ingest disabled (Guard 3) |
| `run_market_tape_1m.py` | ✅ | ❌ | 1-minute tape (DhanError 401 every run) | DISABLED — see TD register |
| `run_ict_htf_zones_daily.py` | ✅ | ❌ | **NEW S29 (TD-061 closure).** Python orchestrator for `MERDIAN_ICT_HTF_Zones_0845` task — replaces `.bat` chain. Runs `build_ict_htf_zones.py --timeframe both` → `--timeframe H` → `generate_pine_overlay.py` in sequence; rc-fold via `max()`; preserves bit-identical banner log format. `sys.executable` ensures pythonw propagation to child subprocesses. | ACTIVE — first scheduled fire 2026-05-15 08:45 IST |
| `gamma_engine_supervisor.py` | ✅ | ❌ | Restarts crashed runners; emits heartbeat | ACTIVE — V17E clean exit |
| `start_supervisor_clean.ps1` | ✅ | ❌ | Kills existing supervisor, starts fresh | ACTIVE — V18E |
| `run_equity_eod_until_done.py` | ✅ | ✅ | EOD recovery + AWS EOD ingest | ACTIVE |
| `trading_calendar.py` | ✅ | ✅ | Calendar gate; weekday + non-holiday lookup | ACTIVE — V18E rule-based rewrite |
| `stage2_db_contract.py` | ✅ | ✅ | Contract validation before DB writes | ACTIVE — V18E calendar week-ahead check |

### A.5 Token, auth, dashboards, monitoring

| Script | Local | AWS | Purpose | Status |
|---|---|---|---|---|
| `refresh_dhan_token.py` | ✅ | ✅ | Daily Dhan token refresh + TOTP retry | ACTIVE — V18E TOTP retry on InvalidTOTP |
| `merdian_signal_dashboard.py` | ✅ | ❌ | Live signal table, Pine refresh, trade-log button | ACTIVE — V19, ENH-84 refresh button |
| `merdian_live_dashboard.py` | ✅ | ❌ | Live session state + token countdown | ACTIVE — V18E v2 |
| `gamma_engine_monitor_dashboard.py` | ✅ | ❌ | Operational monitoring dashboard | ACTIVE |
| `gamma_engine_alert_daemon.py` | ✅ | ❌ | Alert emission on operational thresholds | ACTIVE |
| `merdian_pipeline_alert_daemon.py` | ✅ | ❌ | Pipeline-stage alerting | RUNNING (PID 19636 as of 2026-04-26 14:17 IST) |
| `gamma_engine_telemetry_logger.py` | ✅ | ❌ | Heartbeat / telemetry capture | ACTIVE — supervisor write failure tracked (M-07) |
| `evaluate_shadow_vs_live.py` | ✅ | ✅ | Shadow vs live comparison (returns 0 rows below threshold) | FUNCTIONAL |

### A.6 Phase 4A execution (manual signal capture + trade logging)

| Script | Local | AWS | Purpose | Status |
|---|---|---|---|---|
| `merdian_trade_logger.py` | ✅ | ❌ | Manual trade entry coupled with signal_snapshots row | ACTIVE — V18G Phase 4A |
| `build_option_execution_outcomes_v1.py` | ✅ | ❌ | Compute outcomes from logged trades | NEEDS MIGRATION — must read from new schema |

### A.7 Manual / shadow scripts (not in live pipeline)

These exist but are not wired into any scheduler. Used for shadow A/B tests or manual research runs.

| Script | Purpose | Status |
|---|---|---|
| `compute_smdm_local.py` | SMDM (Simple Market Direction Model) shadow layer | MANUAL |
| `compute_options_flow_local.py` | Options flow shadow features | MANUAL |
| `compute_momentum_features_v2_local.py` | Shadow momentum v2 | MANUAL |
| `build_shadow_signal_v3_local.py` | Shadow signal architecture | MANUAL |

### A.8 Utility / core abstractions

| Script | Purpose | Status |
|---|---|---|
| `merdian_utils.py` | Shared utilities — paginated reads, NIFTY Thursday→Wed weekly handling | STABLE — v2 paginated |
| `archive_market_tape_history.py` | Periodic compression of market tape history | ACTIVE |
| `archive_option_chain_history.py` | Periodic compression of option chain history | ACTIVE |

### A.9 Backups, retired, deprecated — DO NOT USE

These exist on disk but are not authoritative. Listed for completeness so future sessions don't accidentally use them.

| File | Original | Disposition |
|---|---|---|
| `build_ict_htf_zones_PRE_S15.py` | Pre-Session-15 build_ict_htf_zones | BACKUP — keep for rollback |
| `build_ict_htf_zones_historical_PRE_S15.py` | Pre-Session-15 historical builder | BACKUP — keep for rollback |
| `ingest_breadth_intraday_local.py` | Daily breadth ingester | RETIRED 2026-04-16 (commit 4599bb8) — superseded by `ingest_breadth_from_ticks.py` |
| `ingest_option_execution_price_history_v2.DEAD` | Old execution price ingester | RETIRED — DO NOT USE |
| `run_market_tape_1m.pre_premarket_fix.DEAD` | Old market tape runner | RETIRED — DO NOT USE |
| `run_all_experiments_overnight.py` | Overnight research batch | STABLE but research-only, not production |
| Session-17 `_PRE_S17_TD060.py` snapshots | Pre-TD-060 detector versions | BACKUP — see CLAUDE.md Rule 22 |
| `run_ict_htf_zones_daily.bat` | Pre-S29 bat wrapper for ICT_HTF_Zones_0845 task | **ORPHANED 2026-05-14 (S29 TD-061 closure)** — task now points to `run_ict_htf_zones_daily.py`. Delete in cleanup pass after a week of stability. |
| `run_eod_breadth_refresh.ps1` | Pre-S29 PowerShell wrapper for EOD_Breadth_Refresh task | **ORPHANED 2026-05-14 (S29 TD-061 closure)** — task now points direct to `pythonw.exe run_equity_eod_until_done.py`. Delete in cleanup pass after a week. |
| `run_iv_context_once.ps1` | Pre-S29 PowerShell wrapper for IV_Context_0905 task | **ORPHANED 2026-05-14 (S29 TD-061 closure)** — task now points direct to `pythonw.exe compute_iv_context_local.py`. Delete in cleanup pass after a week. |
| `run_po3_session_bias_once.bat` | Pre-S29 bat wrapper for PO3_SessionBias_1005 task | **ORPHANED 2026-05-14 (S29 TD-061 closure)** — task now points direct to `pythonw.exe detect_po3_session_bias.py`. Delete in cleanup pass after a week. |
| `migrate_to_pythonw.ps1` | One-off S29 migration script — bulk re-register of 18 Task Scheduler tasks to `pythonw.exe` + Hidden + IgnoreNew settings. v2 (after v1 regex bug captured shell redirection metacharacters into `pythonw` arguments). | **ONE-OFF S29 (2026-05-14)** — archive after S29 close commit. Not for ongoing use. v1 abandoned due to regex undercatch. |
| `patch_s29_td_new_i_j.py` | v1 patch script for TD-NEW-I + TD-NEW-J | **ABANDONED S29** — regex undercaught threshold sites + risked docstring breakage. Delete after S29 close commit. Replaced by v2. |
| `patch_s29_td_new_i_j_v2.py` | v2 patch script — applied 2026-05-14 evening | **APPLIED S29** — single-use; keep on disk for evidence trail with backups (`merdian_daily_audit_PRE_S29_TD_NEW_I_J_V2.py`, `capture_spot_1m_v2_PRE_S29_TD_NEW_I_J_V2.py`). |

---

## §B — Table index

All 36 currently-tracked tables in `merdian_reference.json`. Grouped by domain.

### B.1 Spot, options, futures (live tape)

| Table | Written by | Read by | Status |
|---|---|---|---|
| `market_spot_snapshots` | `capture_market_spot_snapshot_local.py`, `capture_postmarket_1600.py` | `build_momentum_features_local.py`, signal regret log, outcome engine, all spot-derived computations | LIVE — 1-min cadence; canonical timeline (V16 architectural principle) |
| `market_spot_session_markers` | `capture_market_spot_snapshot_local.py` (PreOpen capture) | `build_momentum_features_local.py` for `ret_session` | ACTIVE — V18A `open_0915_ts` (NOT `open_0915` — that column does not exist) |
| `option_chain_snapshots` | `ingest_option_chain_local.py` (Dhan REST), `ws_feed_zerodha.py` (Kite WS) | `compute_gamma_metrics_local.py`, `compute_iv_context_local.py`, `compute_volatility_metrics_local.py`, ATM bar builder | LIVE — dual cadence; Dhan currently failing 401 on Local (V18A) |
| `index_futures_snapshots` | `capture_index_futures_snapshot_local.py` | basis computation | LIVE — V17E dynamic contract resolution |
| `market_ticks` | `ws_feed_zerodha.py` (Kite WebSocket; AWS) | `ingest_breadth_from_ticks.py` (last 10 min only) | LIVE — high-rate ephemeral. **CRITICAL RULE (S29 codified):** retention via pg_cron `prune-market-ticks` (jobid 46) every 30 min, 1-hour horizon. Originally jobid 45 (`30 14 * * 1-5`, 2-day horizon, RETIRED 2026-05-14) which failed for 14+ consecutive weekdays causing 62 GB bloat — see `CASE-2026-05-14-breadth-cascade-token-and-bloat.md`. Worst-case DELETE workload now ~1 GB (30 min of accumulation), well inside Postgres statement_timeout. Table was previously absent from System Map B-section despite being a live tape table — the catalog gap obscured the retention-stability dependency. |
| `historical_option_chain_snapshots` (HOCS) | `ingest_option_chain_local.py` (writer; despite name, this is a **point-in-time historical archive**, not the live `option_chain_snapshots` writer); `fill_2026_04_16_breeze_v3.py` (S35 surgical fill, `source='breeze_backfill_s35'`) | `build_ict_primitives.py` (ENH-106 v8 dual-source chain reader — `_prefetch_hocs_for_tuple` reads on post-2026-04-01 retests per `CHAIN_TIER_BOUNDARY_UTC`); ad-hoc cohort analysis | ACTIVE — post-2026-04-01 chain-history canonical (~2.67 GB / 2.67M rows / 41 trading days as of S35); keyed on `symbol` text not `instrument_id` uuid; `ltp` not `close`; 5-min cadence; `run_id` NOT NULL (backfill scripts must set; v3 generates UUID per invocation); `source` text column annotates writer provenance (`ingest_option_chain_local` for ingest cycles; `'breeze_backfill_s35'` for S35 Breeze surgical fill). **Strike-coverage structural limit (TD-S35-NEW-1):** `ingest_option_chain_local` captures ATM±N strikes per cycle; retests with large spot drift can miss held-strike. **Pre-2026-04-01 chain history is in `hist_option_bars_1m` (vendor-sourced) — that table is 54.8M rows of vendor-purchased 1m OHLC data covering pre-Apr-2026 window; ENH-106 v8 routes per-tuple to whichever table covers the anchor.** Cross-refs: ADR-013 PROPOSED (Breeze canonical adoption), ENH-109 PROPOSED (Breeze graduation), TD-S35-NEW-1/2/3, Deployment Topology §1.6. |

### B.2 Computed metrics (5-min cycle outputs)

| Table | Written by | Read by | Status |
|---|---|---|---|
| `gamma_metrics` | `compute_gamma_metrics_local.py` | `build_market_state_snapshot_local.py`, signal builder | LIVE — V18A `gamma_zone` field, raw columns. ENH-80 will add zone-bound columns. |
| `iv_context_snapshots` | `compute_iv_context_local.py` | `build_market_state_snapshot_local.py`, signal builder | ACTIVE — morning via `MERDIAN_IV_Context_0905` |
| `volatility_snapshots` | `compute_volatility_metrics_local.py` | `build_market_state_snapshot_local.py`, signal builder | LIVE |
| `momentum_snapshots` | `build_momentum_features_local.py` | `build_market_state_snapshot_local.py`, signal builder | LIVE — includes `ret_session` (ENH-01). **TD-101 RESOLVED Session 26 (commit `3cb84e2`):** `get_session_open_spot()` was returning oldest 500 rows of unbounded `market_spot_snapshots` query (OI-18 class anti-pattern); inside-loop today-date filter discarded all 500; `ret_session` was NULL on every row 2026-04-17 → 2026-05-10 (3+ weeks ~5,000 signals). Fix: bounded query with `gte("ts", today_start_utc_iso)` + limit=20; threshold 03:35 UTC preserved per ENH-01/V18G regression history. **Live impact:** ENH-55 momentum opposition gate was silent no-op for 24 days; surfaced retrospective evidence falsifying Exp 20 hypothesis (see Assumption Register §D.9). |
| `momentum_snapshots_v2` | `compute_momentum_features_v2_local.py` (manual) | shadow comparison | ACTIVE — manual / shadow only |
| `weighted_constituent_breadth_snapshots` | `build_wcb_snapshot_local.py` | analytics, breadth diagnostic | LIVE |
| `market_state_snapshots` | `build_market_state_snapshot_local.py` | `build_trade_signal_local.py`, analytics | LIVE WITH DEFECT — C-01 open (duplicate rows) |

### B.3 Signals (live decision layer)

| Table | Written by | Read by | Status |
|---|---|---|---|
| `signal_snapshots` | `build_trade_signal_local.py` | outcome engine, analytics, shadow comparison, regret log builder, `merdian_signal_dashboard.py` | LIVE — primary decision record. ICT columns added 2026-04-11 (`patch_signal_ict.py`). `po3_session_bias` added Session 13. **Session 26 changes:** ENH-88 BULL_FVG cluster gate SHIPPED (commit `8407169`) — `raw.enh88_decision` field set to `"ALLOW"` or `"BLOCK"` for every BULL_FVG BUY_CE signal based on 90-min BULL_OB lookback in same table. ENH-55 momentum opposition + alignment bonus DISABLED by env flag (commit `5b94c78`) — default OFF; `cautions` and `reasons` lists no longer carry `ENH-55: Momentum opposition` or `ENH-55: Momentum aligned` entries unless `MERDIAN_ENH55_ENABLED=1`. ENH-53 breadth modifier remains active (different evidence base). |
| `signal_regret_log` | `build_signal_regret_log_v1.py` | analytics, ADR-007 evidence base | ACTIVE — 614 rows V18A baseline. Per ADR-007, the V15.1-spec'd role as threshold-change gate is retired; ongoing diagnostic role continues. |
| `shadow_signal_snapshots_v3` | `build_shadow_signal_v3_local.py` (manual) | shadow comparison | ACTIVE — manual only |

### B.4 ICT layer

| Table | Written by | Read by | Status |
|---|---|---|---|
| `ict_htf_zones` | `build_ict_htf_zones.py`, `build_ict_htf_zones_historical.py` | `detect_ict_patterns.py`, dashboard, Pine overlay | LIVE — ENH-37. **Superseded S76 — the Read-by column above is short by one, and the omitted reader is the signal path.** `build_trade_signal_local.py` is a third live consumer; its read is dead (§S76.A). The table also carries **15 forked `ACTIVE` duplicate groups** with `valid_to = NULL`, unexpirable, rendered by the Pine overlay and by nothing else (TD-S76-NEW-5). **`source_bar_date` semantics differ by timeframe (codified Session 25 from TD-078 closure):** W = week-start Monday date; D = bar's calendar date; 1H = hour bucket date. When debugging "missing zone row" claims on this table, check the timeframe-aware convention before concluding the row is absent. **ADR-005 zone validity model applied Session 26 (TD-079 fix, commit `0731e67`):** D/W OB/FVG `valid_to=NULL` (price-breach only canonical); 1H OB/FVG `valid_to=trade_date+7days` tactical fallback; PDH/PDL date-expire unchanged. `expire_old_zones()` filter widened from `["W","D"]` → `["W","D","H"]`. Backfill revived 18 SENSEX W BEAR_OB/BEAR_FVG zones above 78k from EXPIRED → ACTIVE valid_to=NULL. Pine 36 → 62 zones (49 HTF + 13 intraday). |
| `ict_zones` | `detect_ict_patterns.py` (intraday zone build) | dashboard, signal builder | **Superseded S76 — not LIVE: frozen since 2026-06-02** (§S69). Status distribution measured 2026-09-10, **no NULLs** — NIFTY `ACTIVE` 2 / `BROKEN` 124 / `EXPIRED` 107; SENSEX `ACTIVE` 4 / `BROKEN` 134 / `EXPIRED` 121. §S76.C. Formerly: LIVE — ENH-37. Note: separate schema from `ict_htf_zones` (TD-047). |
| `hist_pattern_signals` | `detect_ict_patterns.py`, `build_hist_pattern_signals_5m.py` (backfill) | analytics, dashboards, win-rate computations | ACTIVE — 6,318 rows |
| `hist_spot_bars_5m` | `build_spot_bars_mtf.py` | ICT detector, HTF zone builder, experiment scripts | ACTIVE — 41,248 rows full year |
| `hist_spot_bars_15m` | `build_spot_bars_mtf.py` | HTF zone builder | ACTIVE — 14,072 rows full year |
| `hist_atm_option_bars_5m` | `build_atm_option_bars_mtf.py` | analytics, premium-outcome computation | ACTIVE — 27,082 rows full year |
| `hist_atm_option_bars_15m` | `build_atm_option_bars_mtf.py` | analytics | ACTIVE — 9,601 rows |
| `po3_session_state` | `detect_po3_session_bias.py` | signal builder (ENH-76, ENH-77 gates) | ACTIVE — Session 13 (ENH-75) |

### B.5 Breadth

| Table | Written by | Read by | Status |
|---|---|---|---|
| `market_breadth_intraday` | `ingest_breadth_from_ticks.py` | `build_market_state_snapshot_local.py`, signal builder | LIVE — writes resumed 2026-04-19 (C-08 closure) |
| `breadth_intraday_history` | `ingest_breadth_from_ticks.py` | analytics, validity layer (ADR-001) | LIVE — every cycle including zero-coverage |
| `latest_market_breadth_intraday` | view (auto-reflects newest row) | analytics, dashboard | LIVE — view |
| `breadth_indicators_daily` | `build_breadth_indicators_daily_local.py` (NOT `ingest_equity_eod` — corrected S67) | upsert on_conflict=universe_id,ticker,trade_date; DMAs computed from ~120d of `equity_eod` closes; invoked by `run_equity_eod_until_done.py` as DAILY_REBUILD_SCRIPT | ACTIVE (S67 — cron'd via `40 10` AWS EOD chain; unfrozen 06-04→07-06 after the S67 loop-fix) |
| `breadth_ingest_state` | `ingest_equity_eod_local.py` | cursor-advance logic | ACTIVE — tracks EOD cursor per trade_date |
| `breadth_universe_members` | manual / config | breadth ingester filter | ACTIVE — `is_active=true` is universe filter |

### B.6 Equity / EOD

| Table | Written by | Read by | Status |
|---|---|---|---|
| `equity_eod` | `ingest_equity_eod_local.py` | breadth indicators daily, analytics | MOSTLY CURRENT — 2026-03-24 coverage 39.71% (C-02 open) |
| `equity_intraday_last` | `ingest_breadth_from_ticks.py` | breadth dashboards, validity layer (ADR-001 reference) | LIVE with 4 guards |

### B.7 Calendar / config

| Table | Written by | Read by | Status |
|---|---|---|---|
| `trading_calendar` | manual / config | every cycle as hard gate; `trading_calendar.py` lookup | AUTHORITATIVE — missing row = system treats day as non-trading |

### B.10 Operational instrumentation (Session 26)

| Table | Written by | Read by | Status |
|---|---|---|---|
| `dhan_token_probe_log` | `pull_token_from_supabase.py` (post-write probes); ad-hoc operator scripts | `v_dhan_token_probe_today` view; Mon morning verification triplet (P0b S27) | LIVE — Session 26 (TD-080 instrumentation, commit `718ef39`). 12 columns: id, ts_utc, ts_ist, host, script, phase ('pre_write'/'post_write_ltp'/'post_write_optionchain'/'asymmetry_verdict'), endpoint, http_status, latency_ms, token_len, token_prefix, verdict ('OK'/'PARTIAL'/'FAIL'), error_excerpt, notes. Sunday 2026-05-10 smoke test PASS at 20:28 IST: token len=280, both Dhan probes 200 OK, verdict=OK. Mon 2026-05-12 first cron-driven probe is the diagnostic input for TD-080 root-cause investigation. |
| `v_dhan_token_probe_today` | (view, auto-reflects newest rows) | Mon morning verification triplet (P0b S27); operator console for triage | LIVE — Session 26 view. Filter: today's UTC date. ORDER BY ts_utc DESC. Used directly as `SELECT * FROM v_dhan_token_probe_today ORDER BY ts_ist DESC LIMIT 10` for triage. |

---

### B.8 Manual / shadow only

| Table | Written by | Read by | Status |
|---|---|---|---|
| `smdm_snapshots` | `compute_smdm_local.py` (manual) | shadow analytics | ACTIVE — manual. `pattern` field: SQUEEZE / STOP_HUNT |
| `options_flow_snapshots` | `compute_options_flow_local.py` (manual) | shadow analytics | ACTIVE — manual only |

### B.9 Not built / deprecated

| Table | Status | Note |
|---|---|---|
| `capital_tracker` | NOT BUILT | OI-09 / required before ENH-38 (Kelly capital scaling) |
| `gex_strike_snapshots` | NOT BUILT | ENH-80 PROPOSED — build after ENH-75 |
| `option_execution_price_history` | DEPRECATED | No new rows. Formal DROP pending after outcome engine migration. |

---

## §A.S26 — Production scripts touched in Session 26

> Lightweight callout per Doc Protocol v4 §1 (System Map update trigger: production scripts changed). Rows in §A.1–§A.5 above are the canonical source for path, reads, writes, called-by, status. This section captures S26-specific change descriptions in one place for the session-history view.

| Script | S26 change | Commit |
|---|---|---|
| `pull_token_from_supabase.py` (AWS) | Extended 50 → 355 lines: atomic .env write with readback verify, post-write probes of Dhan `/v2/marketfeed/ltp` + `/v2/optionchain/expirylist`, audit logging to new `dhan_token_probe_log` table, asymmetry verdict logic. **Note:** AWS does NOT call Dhan `generateAccessToken` — Local does the refresh at 08:15 IST and PATCHes Supabase; AWS pulls from Supabase at 08:35 IST. The S26 instrumentation lives in the AWS-side puller. Backup `_PRE_S26.py` preserved. | `718ef39` |
| `build_ict_htf_zones.py` (Local) | TD-079 ADR-005 zone validity rewrite via `patch_s26_td079_zone_validity.py` 13 surgical replacements AST-validated: D/W OB/FVG `valid_to=None` (price-breach only canonical), 1H OB/FVG `valid_to=str(trade_date+timedelta(days=7))` (tactical fallback), `expire_old_zones()` filter widened `["W","D"]` → `["W","D","H"]`, PDH/PDL date-expiry unchanged. Live rebuild produced 80 zones; backfill SQL revived 18 SENSEX W BEAR_OB/BEAR_FVG zones above 78k from EXPIRED → ACTIVE valid_to=NULL. Pine output 36 → 62 zones (49 HTF + 13 intraday). | `0731e67` |
| `build_trade_signal_local.py` (Local) | Two patches in same file this session. **ENH-88 deploy** (`patch_s26_enh88_deploy.py`): adds `ENH88_LOOKBACK_MIN: int = 90` + `_has_recent_bull_ob(sb, symbol, current_ts_iso, lookback_min=90)` helper after ENH-75 helper anchor; new ENH-88 gate block before `return out, flags` queries `signal_snapshots` for BULL_OB in last 90min with `trade_allowed=True`; ALLOW or BLOCK with three-site sync (action, trade_allowed, out{}); sets `out["raw"]["enh88_decision"]`. BEAR-side anti-clusters not mirrored (per ENH-90 -16.5pp anti-edge). **ENH-55 disable** (`patch_s26_enh55_disable.py`): adds `ENH55_ENABLED: bool = os.getenv("MERDIAN_ENH55_ENABLED", "0").strip() == "1"` after `SIGNAL_V4_ENABLED`; modifies inner condition `if ret_session is not None and abs(ret_session) > 0.0005:` → `if ENH55_ENABLED and ret_session is not None and abs(ret_session) > 0.0005:`. Disables BOTH opposition block AND alignment bonus (same evidence base, symmetric claims falsified together). ENH-53 breadth modifier untouched. Default OFF; reversible via `.env` `MERDIAN_ENH55_ENABLED=1`. | `8407169` + `5b94c78` |
| `build_momentum_features_local.py` (Local) | TD-101 RESOLVED — `get_session_open_spot()` bounded query fix via `patch_s26_td101_ret_session.py`. Old: `supabase_select("market_spot_snapshots", filters={"symbol": symbol}, order_by="ts", desc=False, limit=500)` returns oldest 500 rows of unbounded table; inside-loop today-date filter discards all 500; returns None silently. New: `today_start_utc_iso` derived from `current_ts.astimezone(timezone.utc)` date; `gte("ts", today_start_utc_iso)` filter; limit=20; defense-in-depth date filter inside loop preserved; threshold 03:35 UTC preserved per ENH-01/V18G regression history (catches both 09:05 IST Local PreOpen now-disabled and 09:08 IST AWS PreOpen current anchor). Backup `_PRE_S26_TD101.py` preserved. Same OI-18 class as S25 TD-097 dashboard fix; the audit Session 25 ran (TD-099) didn't reach this writer-side helper because grep was shape-specific to dashboard URL construction. | `3cb84e2` |

**Tables touched Session 26:**
- New: `dhan_token_probe_log` (TD-080 instrumentation; see §B.10 above), `v_dhan_token_probe_today` (view).
- Data update: `ict_htf_zones` — 18 SENSEX W BEAR_OB/BEAR_FVG zones revived from EXPIRED → ACTIVE valid_to=NULL via TD-079 backfill SQL.
- No DDL changes to existing tables.

**Note on `merdian_start.py`:** Unchanged Session 26. Per CLAUDE.md memory, this file remains LOCAL-ONLY (Windows `creationflags=CREATE_NO_WINDOW` + hardcoded Windows paths). Running on AWS still freezes SSM terminal. No S26 work attempts to modify this constraint.

---

## §C — Pipeline diagrams

### C.1 5-minute options runner (LOCAL, primary)

```
                    08:30 IST start, runs every 5 min until 15:30 IST
                                      │
                                      ▼
              ┌───────────────────────────────────────────────┐
              │  trading_calendar gate (HARD)                 │
              │  ↓ open ↓ closed → exit                       │
              └───────────────────────────────────────────────┘
                                      │
       Step 1  capture_market_spot_snapshot_local.py
                  → market_spot_snapshots (1m cadence)
                  → market_spot_session_markers (PreOpen capture)
                                      │
       Step 2  ingest_option_chain_local.py
                  → option_chain_snapshots (5m rows)
                                      │
       Step 3  compute_gamma_metrics_local.py
                  → gamma_metrics (with gamma_zone)
                                      │
       Step 4  compute_iv_context_local.py    (or morning task pre-cycle)
                  → iv_context_snapshots
                                      │
       Step 5  compute_volatility_metrics_local.py
                  → volatility_snapshots
                                      │
       Step 6  build_momentum_features_local.py
                  → momentum_snapshots
                                      │
       Step 7  build_market_state_snapshot_local.py
                  → market_state_snapshots
                                      │
       Step 8  detect_ict_patterns_runner.py
                  → hist_pattern_signals
                  → ict_zones
                                      │
       Step 9  build_trade_signal_local.py
                  → signal_snapshots (with ICT columns + po3_session_bias)
                                      │
                                      ▼
                  merdian_signal_dashboard.py reads + renders
```

### C.2 1-minute tape (LOCAL — currently DISABLED)

```
   capture_market_spot_snapshot_local.py
            ↓
   market_spot_snapshots (1m cadence)
            ↓
   build_wcb_snapshot_local.py
            ↓
   weighted_constituent_breadth_snapshots
            ↓
   ingest_breadth_from_ticks.py
            ↓
   market_breadth_intraday + breadth_intraday_history + equity_intraday_last

   Note: run_market_tape_1m.py is DISABLED (DhanError 401 every run).
```

### C.3 AWS shadow runner

```
   09:15 IST cron MERDIAN_Shadow_Runner
            ↓
   run_merdian_shadow_runner.py (V18E)
   - Breadth ingest DISABLED on AWS (Guard 3 — single-writer rule)
   - Reads option_chain via Dhan REST
   - Writes shadow rows to dedicated shadow tables (or shadow columns)
   - Runs in nohup; logs to logs/aws_shadow_runner.nohup.log
            ↓
   evaluate_shadow_vs_live.py compares (FUNCTIONAL — returns 0 rows below threshold)
```

### C.4 Pre-market

```
   08:20 IST    Token pull  (refresh_dhan_token.py — AWS cron + Local Task Scheduler)   [08:35 → 08:20 at S100-G]
                → .env writes new DHAN_ACCESS_TOKEN
                → Local Supabase sync
   08:45 IST    build_ict_htf_zones.py (MERDIAN_ICT_HTF_Zones_0845)
                → ict_htf_zones (D, H, 4H zones for the day)
   09:05 IST    compute_iv_context_local.py (MERDIAN_IV_Context_0905)
                → iv_context_snapshots (AM band)
   09:08 IST    capture_market_spot_snapshot_local.py PreOpen capture
                → market_spot_session_markers.open_0915_ts
   09:15 IST    Market open. 5-min cycle begins.
```

### C.5 Post-market

```
   15:30 IST    Last 5-min cycle of the trading day
   15:35 IST    Final dashboard snapshot
   16:00 IST    capture_postmarket_1600.py (AWS only)
                → market_spot_snapshots (16:00 close row)
   16:00 IST    MERDIAN_Spot_MTF_Rollup_1600 (Local Task Scheduler)
                → run_spot_mtf_rollup_once.bat → build_spot_bars_mtf.py
                → hist_spot_bars_5m, hist_spot_bars_15m
   16:10 IST    AWS cron MERDIAN_EOD
                → run_equity_eod_until_done.py
                → equity_eod
                → breadth_indicators_daily (downstream)
```

---

## §D — Orchestration index

### D.1 AWS cron entries (4 confirmed)

Source: `merdian_reference.json` `aws_cron`. Install rule: NEVER use interactive `crontab -e`; always non-interactive temp-file install (snapshot to `logs/aws_crontab_snapshot.txt`).

| Label | Time IST | Script | Notes |
|---|---|---|---|
| `MERDIAN_Token_Refresh` | 09:05 | `refresh_dhan_token.py` | Daily token refresh. **The mint runs on the AWS crontab at `50 2 * * 1-5` = 02:50 UTC = 08:20 IST** (moved from 08:35 at S100-G, `4769565`; see §S106). The separate Supabase *pull* (`pull_token_from_supabase.py`) is unchanged at 03:05 UTC |
| `MERDIAN_PreOpen` | 09:08 | `capture_market_spot_snapshot_local.py` | PreOpen spot capture |
| `MERDIAN_Shadow_Runner` | 09:15 | `run_merdian_shadow_runner.py` | nohup, logs to `aws_shadow_runner.nohup.log` |
| `MERDIAN_Postmarket` | 16:00 | `capture_postmarket_1600.py` | NOT YET PROVEN (A-02 open) |
| `MERDIAN_EOD` | 16:10 | `run_equity_eod_until_done.py` | Cursor-gate logic not ported (A-04 open) |

### D.2 Local Task Scheduler entries

The JSON tracks 4; Session 17 reactivation evidence indicates 13 `MERDIAN_*` tasks exist in production. The reference is partial. Known:

| Task | Cadence | Action | Status |
|---|---|---|---|
| `MERDIAN_Market_Tape_1M` | 1-min | run_market_tape_1m.py | DISABLED 2026-04-07 |
| `MERDIAN_Intraday_Supervisor_Start` | Mon-Fri 08:00 + AtLogon | start_supervisor_clean.ps1 | ACTIVE |
| `MERDIAN_Live_Dashboard` | AtLogon | merdian_live_dashboard.py | ACTIVE — PYTHONIOENCODING=utf-8 |
| `MERDIAN_Spot_MTF_Rollup_1600` | Mon-Fri 16:00 IST | run_spot_mtf_rollup_once.bat → build_spot_bars_mtf.py | ACTIVE — Session 9 closure of TD-019/023, ENH-71 instrumented |
| `MERDIAN_ICT_HTF_Zones_0845` | Mon-Fri 08:45 IST | build_ict_htf_zones.py (with `--timeframe H` added Session 13) | ACTIVE — Session 11 extension closure of TD-017 |
| `MERDIAN_IV_Context_0905` | Mon-Fri 09:05 IST | compute_iv_context_local.py | ACTIVE |
| (~7 more) | (TBD) | — | **Gap — see §G.1** |

### D.3 Supervisor responsibilities

`gamma_engine_supervisor.py` (V17E clean exit):
- Restarts crashed runners (`run_option_snapshot_intraday_runner.py`, etc.)
- Emits heartbeat to telemetry
- Does NOT reload code on the fly — restart-only (V15.1 architectural principle)
- Single-instance enforcement: TD-063 candidate per Session 17

`start_supervisor_clean.ps1` (V18E):
- Kills any existing `gamma_engine_supervisor.py` process
- Starts a fresh one
- Wired to `MERDIAN_Intraday_Supervisor_Start` task (08:00 + AtLogon)

---

## §E — Monitoring & runtime artifacts

### E.1 Health-check thresholds

Source: V15.1 §9.2.4. These thresholds are still load-bearing in `gamma_engine_health_check.py` (status not separately re-confirmed in current sessions — worth a one-line code grep to verify).

| Constant | Value | Meaning |
|---|---|---|
| `MAX_CYCLE_AGE_SECONDS` | 420 | Latest cycle older than 7 minutes triggers DEGRADED |
| `MAX_STAGE_LAG_SECONDS` | 180 | Stage-to-stage gap older than 3 minutes triggers DEGRADED |
| `MAX_SYMBOL_TS_GAP` | 180 | Per-symbol timestamp gap older than 3 minutes triggers DEGRADED |

### E.2 Telemetry files

Located under `runtime/telemetry/` per V15.1 §9.2.5. The five canonical files:

| File | Cadence | Purpose |
|---|---|---|
| `latest_health_snapshot.json` | Every cycle | Most recent health snapshot, single object overwritten |
| `health_snapshots.jsonl` | Every cycle, append | Per-cycle health snapshot log |
| `health_events.jsonl` | On state change, append | DEGRADED/RECOVERED transitions |
| `alerts.jsonl` | On alert fire, append | Per-alert record (deduped via `alert_state.json`) |
| `alert_state.json` | On alert state change | Active alerts and last-fired timestamps |

### E.3 Heartbeat field schema

Per V15.1 §9.2.3 — emitted by supervisor and runners:

```json
{
  "component": "<runner | supervisor | dashboard>",
  "timestamp": "<UTC ISO 8601>",
  "pid": <int>,
  "base_status": "<OK | DEGRADED | DOWN>",
  "notes": "<freeform>"
}
```

`gamma_engine_telemetry_logger.py` writes these. M-07 tracked: supervisor write failure observed; not yet fully resolved.

---

## §F — Core abstractions

The `core/` module is the abstraction layer every other script depends on. Function signatures captured here so future sessions don't have to grep.

### F.1 `core/config.py` (per V15.1 §9.1)

```python
def get_env(key: str, default: str = None) -> str:
    """Read environment variable; raise if required and missing."""

def load_dotenv(path: str = ".env") -> None:
    """Load .env into os.environ. Idempotent."""

def get_supabase_url() -> str: ...
def get_supabase_key() -> str: ...
def get_dhan_client_id() -> str: ...
def get_dhan_access_token() -> str: ...
def get_kite_api_key() -> str: ...
def get_kite_access_token() -> str: ...
```

### F.2 `core/supabase_client.py` (per V15.1 §9.1)

```python
def select(table: str, where: dict = None, limit: int = None,
           order_by: str = None, columns: list = None) -> list[dict]:
    """Read from a Supabase table with where-filter, ordering, projection."""

def select_all(table: str, where: dict = None, batch_size: int = 1000) -> list[dict]:
    """Paginated read until exhaustion. Use for full-table scans."""

def insert(table: str, rows: list[dict] | dict) -> dict:
    """Insert one or many rows."""

def upsert(table: str, rows: list[dict] | dict, on_conflict: str = None) -> dict:
    """Upsert with conflict resolution."""

def rpc(function: str, params: dict = None) -> any:
    """Call a Postgres function via RPC."""
```

### F.3 `core/dhan_client.py` (per V15.1 §9.1)

```python
def get_option_chain(security_id: str, segment: str, expiry: str) -> dict:
    """Full option chain for security_id, segment, expiry."""

def get_ltp(security_ids: list[str], segment: str) -> dict:
    """Last traded prices for a list of security IDs."""

def get_historical_candles(security_id: str, segment: str,
                            from_date: str, to_date: str,
                            interval: str = "1m") -> list[dict]:
    """OHLCV candles between dates."""

def get_expiry_list(security_id: str, segment: str) -> list[str]:
    """All available expiries for an underlying."""
```

`core/kite_client.py` (newer, V18G addition for Zerodha — function signatures pending capture in a follow-up session).

### F.4 `merdian_utils.py` (utility layer)

Stable abstractions used by multiple builders:
- Paginated reads (v2 — handles Supabase pagination correctly)
- NIFTY Thursday → Wednesday weekly expiry handling
- Market session detection (PRE_MARKET / MARKET_OPEN / MARKET_CLOSED)
- IST↔UTC conversions

---

## §G — Known gaps in this map

Things this Map does not yet cover comprehensively. Fill in subsequent sessions.

### G.1 Task Scheduler completeness (HIGH priority gap)

`merdian_reference.json` lists 4 Task Scheduler entries; Session 17 reactivation evidence (13 `MERDIAN_*` tasks were disabled and re-enabled) indicates the production reality is ~13 tasks. The other ~9 are not in the JSON. A one-session audit:
```powershell
Get-ScheduledTask -TaskName "MERDIAN_*" | Select TaskName, State, Triggers
```
will produce the canonical list. Update §D.2 with the result.

### G.2 Kite client function signatures (MEDIUM priority gap)

§F.3 captures Dhan client signatures from V15.1. The newer `core/kite_client.py` (added V18G for Zerodha NIFTY full-chain WebSocket) is not captured. Worth a quick read of the file to populate F.3 sub-section.

### G.3 13-block appendix block schemas (LOW priority gap)

V18 master appendices (V18A–H) use a 13-block structure. The schema of each block (B1 file changes, B2 table changes, etc.) is well-known to current Claude but undocumented in markdown form. If the Master `.docx` archive becomes hard to read, this Map could absorb a B1–B13 schema reference table in a §H section.

### G.4 Signal_snapshots column-by-column reference

`signal_snapshots` is the primary decision record. Its column inventory (especially after ICT additions and `po3_session_bias`) is split across V18F appendix + V18G appendix + V19 §8. A consolidated column reference would belong here as B.3 sub-table.

---

## Update log

| Date | Session | Event |
|---|---|---|
| 2026-05-09 | Session 23 | Created. Sourced from `merdian_reference.json` (72 files, 36 tables, 4 cron, 4 task entries) + V18/V19 master appendices for cycle pipelines + V15.1 §9.1/9.2 for core abstractions and monitoring schemas. Four known gaps flagged in §G for follow-up sessions. |
| 2026-05-09 | Session 24 | Added §A.X (Replay layer scripts) and §B.X (Replay tables) per ADR-008. 11 new replay scripts in `C:\GammaEnginePython\replay\` + 10 new `*_replay` Supabase tables. Zero-touch constraint preserved (live scripts physically untouched). |
| 2026-05-10 | Session 26 | **§B.4 ict_htf_zones + signal_snapshots + momentum_snapshots rows annotated** with S26 changes (TD-079 zone validity rewrite, ENH-88 + ENH-55 disable, TD-101 ret_session writer fix). **New §B.10 Operational instrumentation section** for `dhan_token_probe_log` table + `v_dhan_token_probe_today` view (TD-080 instrumentation, S26 commit `718ef39`). **New §A.S26 callout block** lists 4 production scripts touched Session 26 (`pull_token_from_supabase.py` AWS, `build_ict_htf_zones.py` Local, `build_trade_signal_local.py` Local two patches, `build_momentum_features_local.py` Local) with commit hashes + change descriptions. No §A row removals (all underlying scripts remain canonical at same paths). Pipeline diagrams §C unchanged (no orchestration / schedule changes Session 26). |
| 2026-05-10 | Session 25 | §B.4 ict_htf_zones row annotated with timeframe-aware `source_bar_date` semantics (codified from TD-078 closure): W = week-start Monday, D = bar's calendar date, 1H = hour bucket date. Implicit convention in `build_ict_htf_zones.py` made explicit so future debugging of "missing row" claims doesn't waste time. No script index or pipeline diagram changes (S25 was code-light per non-AWS-touch constraint of Phase α Q3 sequencing). MERDIAN_PreOpen Local 09:05 IST task DISABLED via PowerShell (durable); no §A row removal because the underlying script `capture_spot_1m.py` retains capability — only the scheduled invocation was removed. Note for future: Topology §7.2 task inventory next pass should mark `MERDIAN_PreOpen` State=Disabled. |
| 2026-05-24 | Session 35 | **HOCS canonical cataloguing + ENH-106 v8 dual-source reader + ADR-012 v9 SL writer.** **§B.1 expanded** — new row for `historical_option_chain_snapshots` (HOCS) catalogues it as post-2026-04-01 chain-history canonical (~2.67 GB / 2.67M rows / 41 trading days as of S35); writer identified as `ingest_option_chain_local.py` (despite name misleading — also writes the live `option_chain_snapshots`); reader identified as `build_ict_primitives.py` ENH-106 v8 `_prefetch_hocs_for_tuple` on post-Apr-2026 retests per `CHAIN_TIER_BOUNDARY_UTC = 2026-04-01`; strike-coverage structural limit codified (TD-S35-NEW-1 S2); cross-refs to ADR-013/ENH-109/TD-S35-NEW-1/2/3 + Deployment Topology §1.6. **§A.1 `ingest_option_chain_local.py` row updated** — Writes column expanded to clarify dual-write to both `option_chain_snapshots` (live cadence) AND `historical_option_chain_snapshots` (HOCS — point-in-time 5m historical archive); name described as misleading. **New §A.S35 section** — 3 production scripts touched: `build_ict_primitives.py` (4 patches applied via `patch_s35_*.py` — v8 dual-source / v8.1 calendar union / v8.2 RPC / v9 SL writer, 4 backups preserved, AST validated, smoke + single-cell n=5 validation PASS), `ingest_option_chain_local.py` (cataloguing only — no patch; name misleading codification), `fill_2026_04_16_breeze_v3.py` (NEW on MERIDIAN AWS — one-shot Breeze surgical fill of 2026-04-16 HOCS gap writing 107,630 rows in 4-5min; v3 hardening UUID `run_id` + real-rows-only success log + SENSEX `stock_code='BSESEN'` per TD-S35-NEW-3; md5 `5eae3849776ec2a6061ed2100ecb0e13`; nano multi-line paste file transfer codified). S35 stale-doc updates table: TD-S34-NEW-4 CLOSED-MECHANICAL (81% post-Apr-2026 retest recovery), ADR-012 IMPLEMENTED (via writer v9). **New §B.S35 section** — 7 schema / data / RPC / index changes: `ict_primitive_outcomes` ADD COLUMN `option_pnl_source TEXT` (chain data tier audit tag) + 5 ADR-012 SL columns (`sl_level`/`sl_buffer_pct`/`sl_triggered_ts`/`sl_exit_prem`/`pnl_with_sl_pct`); writer INSERT-only behavior codified (TD-S35-NEW-4 S3); TRUNCATE + full re-backfill 19,571 outcomes in 2,107s; HOCS Breeze surgical fill 107,630 rows; new RPC `public.get_hocs_distinct_expiries(text)` STABLE function (EXPLAIN ANALYZE 325ms Index Only Scan); new covering index `idx_hocs_symbol_expiry ON (symbol, expiry_date)` ~40 MB (built via direct DB connection with `SET statement_timeout=0` bypassing PostgREST 8s limit). S35 architectural notes section codifies: HOCS as post-2026-04-01 canonical, key columns (`symbol` text not `instrument_id` uuid; `ltp` not `close`; true-UTC `bar_ts` not vendor's IST-mislabeled), `run_id` NOT NULL backfill discipline (silent-lie failure mode without explicit UUID generation), pre-Apr-2026 vendor uncatalogued (TD-S35-NEW-2 S1 — bus-factor-of-one institutional knowledge at risk; catalogue at S36). No pipeline diagram changes §C (no orchestration / schedule changes Session 35 — Breeze invocation was one-shot manual; ENH-109 graduation would add a new MERIDIAN AWS cron and trigger §C/§D updates at that time). |
| 2026-05-25 | Session 36 | **TD-S30-CANDIDATE-1 closed-misdiagnosis + ENH-99 SHIPPED (capture-layer resilience).** **New §A.S36 section** — 4 production scripts touched: `gamma_engine_retry_utils.py` (PATCHED via `patch_s36_enh99_v3.py` regex-anchor — new `retry_predicate` kwarg + `[RETRY_BURN_DOWN]` telemetry, backwards-compatible), `ingest_option_chain_local.py` (PATCHED via `patch_s36_enh99_v2.py` — 2 Dhan retry sites bumped to attempts=6/delay=15.0 with `retry_predicate=is_dhan_429`; ~96s budget vs ~60s Dhan quota window), `orphan_run_janitor.py` (NEW Local — env-aware raw HTTP per house convention, int4 duration clamp at `2^31-1`, per-row error tolerant; smoke-fire 22/24 + 2 REPL stragglers = 24 orphans closed), `backfill_gamma_metrics_to_main.py` (CALLED — March-epoch overwrite-recompute 2850 cycles, no patch). **S36 stale-doc updates table:** TD-S30-CANDIDATE-1 CLOSED-MISDIAGNOSIS (writer never regressed, residual was historical raw-rupees window from pre-S27); TD-080 CLOSED via ENH-99 SHIPPED (Components 1+2+3, Mode B DROPPED as upstream-resolved S29). **New §B.S36 section** — 2 tables touched: `gamma_metrics` (2850 cycles overwrite recompute + ~4300 row DELETE on Apr-early-May raw-rupees window + 1 outlier DELETE; post-cleanup single-unit Cr globally) + `script_execution_log` (24 orphan RUNNING rows PATCHed to DATA_ERROR with ORPHAN_RECOVERED notes prefix). **S36 architectural notes section** codifies: int4 `duration_ms` clamp pattern (TD-S36-NEW-4); `chk_exit_reason_valid` closed-set constraint excludes ORPHANED literal; `MERDIAN_Dhan_Token_Refresh` not instrumented to `script_execution_log` (TD-S36-NEW-2); `dhan_token_probe_log` forward-only from 2026-05-10 (TD-S36-NEW-3). New Task Scheduler task `MERDIAN_Orphan_Janitor` (weekly Mon-Fri 09:14 IST, Hidden + IgnoreNew + 5min limit) catalogued separately in Deployment Topology §7.2; task count 19 → 20. No pipeline diagram changes §C (no orchestration / schedule changes affecting the 5-min runner). |
| 2026-05-29 | Session 40 | **TD-S37-01 CLOSED via view-tau patch + Marketview v4 atomic-card redesign + AWS deploy pipeline established + v_max_pain_by_strike view created + update_parameter RPC bug DISCOVERED+FIXED same-session.** **New §B.4 view: `v_max_pain_by_strike`** — long-format-aware DDL deployed to Supabase via `https://supabase.com/dashboard/project/kilmcowcikwdhvdxwofi/sql/new` SQL editor; pivots `option_chain_snapshots` long-format (one row per strike+option_type with single `oi` column) to wide format via `MAX(CASE WHEN option_type='CE' THEN oi END)` aggregation; computes per-candidate-strike total writer pain via `Σ GREATEST(strike-K, 0) × ce_oi + Σ GREATEST(K-strike, 0) × pe_oi`; identifies max-pain strike per symbol via `ROW_NUMBER() OVER (PARTITION BY symbol ORDER BY total_pain ASC)`; classifies sides as `'PE_SIDE'` / `'CE_SIDE'` / `'MAX_PAIN'`; granted SELECT to anon (consumed by Marketview Max Pain card). Verified post-deploy: NIFTY max_pain=23,900 (235 candidate strikes), SENSEX max_pain=76,000 (188 candidate strikes) — both align with spot levels (NIFTY 23,906 / SENSEX 75,933 at S40 close) per typical near-expiry max-pain magnetization. **`merdian_parameters` schema fix:** `ALTER TABLE public.merdian_parameters ALTER COLUMN valid_to DROP DEFAULT;` applied via Supabase SQL editor — removes `DEFAULT now()` clause that Lovable auto-scaffold added; under PostgreSQL transaction-time semantics `now()` returns identical timestamps across all calls within one transaction, causing `update_parameter()` RPC to violate strict `chk_valid_from_to (valid_to > valid_from)` CHECK constraint on every INSERT; remediated and verified via 0.30→0.25→0.30 round-trip with clean temporal chain (3 active rows with proper temporal sequence post-fix). Codified as TD-S40-NEW-2 DISCOVERED-CLOSED-SAME-SESSION + D.22.1 (Lovable temporal-immutable column DEFAULT audit pattern). **New §A.S40 section** — 1 production script + 4 new artifacts: `build_ict_htf_zones.py` ENH-81 views (`v_gex_strike_pin_zone` + `v_gex_strike_accel_zone`) PATCHED via `patch_s40_enh83_view_tau_rewrite.py` — replaces hardcoded `tau_used = 0.30` with runtime `get_parameter_num('pin.tau.'||symbol)` lookup per ADR-016 contract; both DDLs re-applied via Supabase SQL editor; smoke-fire verified `tau_used = 0.30` post-rewrite for NIFTY + SENSEX (closes TD-S37-01 hardcoded τ in ENH-81 views from S37 P0 carry-forward). Cosmetic fix S40: initial patch script had cp1252-unsafe Unicode chars (`→`/`—`) in print() statements crashing under PowerShell `Tee-Object`; replaced with ASCII; 0 cp1252-unsafe print() statements remain (TD-S40-NEW-1 S4 RESOLVED same-session). **New AWS clone path `/home/ssm-user/meridian-connect`** established as Marketview build source — fresh `git clone https://github.com/balannavin-cyber1/meridian-connect.git` on AWS EC2 `i-0878c118835386ec2`; future deploys 3-line: `cd ~/meridian-connect && git pull && npm install && npm run build && sudo rsync -av --delete dist/ /var/www/marketview/ && sudo systemctl reload nginx`; uses `npm install` not `npm ci` because Lovable doesn't commit `package-lock.json`. Verified deploy at S40: HTTP 200 at `http://13.63.27.85/marketview`; v4 atomic-card layout rendering live Supabase data with degraded-empty-state handling for writer-side gaps (`gamma_metrics.vix` NULL → "VIX not exposed"; `market_breadth_intraday.wcb` column absent → "data unavailable"; `gamma_metrics.pin_risk_score` absent → "no pin-risk data"). **Marketview v4 atomic-card layout codified as design pattern** (D.22.2) — replaces single Hero rollup with single-metric cards; Narrative modal triggered from header link carries the prose summary. **Stacked by-strike charts** (D.22.3) — Positioning + Max Pain stacked full-width (not side-by-side) for shared-strike-axis cross-read (max γ 24,050 vs max pain 23,900 at 100pt gap visible as vertical alignment). New artifacts staged: `marketview_v4_mockup.html` + `marketview_v4_render.png` (4-iteration mockup arc v1→v4), `lovable_build_prompt_marketview_v4.md` (515-line comprehensive build spec with embedded SQL DDLs for v_max_pain_by_strike + per-card Supabase wiring + 7-phase incremental pasting option), `lovable_correction_prompt.md` (column-mapping correction prompt — Lovable column-name guesses corrected post-build: `net_dealer_gamma_cr` → `net_gex`, regime value-normalization `LONG_GAMMA → POSITIVE_γ`, `atm_straddle_premium` → `straddle_atm`, derive max-γ from `gex_strike_snapshots` aggregation, `pin_probability` derived as `100 - expansion_probability`, IV skew uses `option_chain_snapshots.iv` with long-format pivot). **No pipeline diagram changes §C** (S40 was view-tau patch + frontend redesign + AWS deploy pipeline + Supabase view creation; no orchestration / schedule changes affecting the 5-min runner). **TD-S40-NEW-3 filed S2:** TradingView Pine overlay extension for PIN + Accel zones — `generate_pine_overlay.py` (505 lines, currently ICT-only); ~30-40 min to extend with `box.new()` blocks reading from `v_gex_strike_pin_zone` + `v_gex_strike_accel_zone`; deferred S42+. |

---

| 2026-06-12 / 2026-06-16 | Session 53–54 | **Crontab / orchestration recovery + ingest cadence change + first-full-day audit.** S53: dropped `SHELL=/bin/bash` directive root-caused the total capture/compute blackout (cron defaulted to dash; every `source .env` chain died silently) — SHELL line restored; 4 run_ingest.sh lines reconstructed (unquoted `bash run_ingest.sh NIFTY/SENSEX FULL` form); 2 futures cron lines commented (SyntaxError 246/253 — futures DARK); volatility writer insert→upsert(on_conflict=symbol,ts) commit cd98a87. S54: ingest 04–09 UTC minute field `30,35,40,45,50,55`→`*/5` (NEW-4 — closes :00–:29 hole; doubles Dhan calls 6→12/hr 04–09). Audit of first full post-fix day (2026-06-15): capture CLEAN (spot 370/370; option_chain 68 distinct-min/symbol dense `*/5`); 84 PIPELINE COMPLETE / 0 FAILED; upsert held. **One new bug isolated:** SENSEX compute (volatility_snapshots + gamma_metrics + market_state_snapshots, identical counts) silently under-writes ~½ of cycles — NIFTY 44 / SENSEX 23 distinct-ts/day despite 68 chain-ts/hr captured each; mechanism is in the compute write path / orchestrator per-symbol loop, not data; surviving SENSEX rows carry correct ts (rules out ts-merge collapse). TD-S54-NEW-1 (S1), code trace pending. Cross-refs: tech_debt.md TD-S53/S54-NEW-*; merdian_reference.json v34; MERDIAN_Deployment_Topology.md S53–54 row. |

| 2026-07-04 | Session 64 | **ENH-116 Ambient Environment Intelligence BUILT + DEPLOYED end-to-end + Marketview v5 six-page terminal + public TLS/Google-auth domain.** New Supabase surfaces: `market_environment_snapshots` (nightly four-lens verdict store — L1 gamma-persistence / L2 price-vs-breadth / L3 participant tilt [ADR-018 D2 recency-guarded] / L4 macro NULL; reconcile v2 verdict; `regime_conditional_note` Phase-B receipt; `session_prior` relate-line), `expiry_outcomes` (65-row retroactive seed 29 NIFTY / 36 SENSEX, forward-accruing, seed all `ambient_regime=RANGE`), view `v_expiry_base_rates` (grouped (ambient_regime, lens_alignment, expiry_type) → pinned/broke rates + N + dominant break, N-floored). New engine writers: `compile_market_environment_local.py` (post-market compiler), `relate_ambient_to_open_local.py` (pre-market reconciler, idempotent), `backfill_expiry_outcomes.py` (seed), `accrue_expiry_outcomes.py` (forward labeler) — all three loop scripts `ExecutionLog`-instrumented to `script_execution_log` / `v_script_execution_health_30m`. ENH-116 crons on MERIDIAN AWS: compile `0 16`, accrue `15 16`, relate `55 3` (Mon–Fri). Carry-in commits: ENH-07A rate-floor `21b08d9`; ICT HTF zones regen `62cd2de` (81 zones). Marketview v5 (meridian-connect) restructured into a left-rail six-page terminal (Home / Positioning / Max Pain / Breadth / Structure / Expiry Memory) + ops sections, global NIFTY/SENSEX toggle, 60s ticker, max-pain ±20, Net Dealer γ intraday. TD-S62-NEW-2 RESOLVED (SENSEX 2026-01-19 concentration 375/375, 0 null). Engine HEAD `61ab702` AWS-synced. No new ADR; no new TD. Cross-refs: Deployment Topology §S64 (crons + domain/TLS/oauth2-proxy). |

| 2026-07-04→07 | Session 65 | **OAuth credential rotation APPLIED + breadth/`equity_eod` thread resolved + carries teed up.** Google OAuth `client_secret` (leaked in the S64 nginx-config dump) rotated by creating a NEW client → changes BOTH `client_id`+`client_secret`; `/etc/oauth2-proxy.cfg` updated on `i-0878c118835386ec2`, `oauth2-proxy` `active (running)` PID 710516 @ 2026-07-04 08:05:42 UTC (old-client delete + non-allow-list denial test pending; ENH-117 security fold). Breadth/`equity_eod`: 07-03/07-06 absence = **Dhan-side EOD publish-lag, NOT a bug** — `compute_date_window()` confirmed correct (T−1 lookback, 220-day; on 07-07 the window includes 07-03/07-06; no lower-bound pin/no cursor exclusion); self-heals on the next EOD run; universe achievable ceiling grounded ~**1,159 active** (not 1,385), `COMPLETE_EOD_THRESHOLD_PCT=95` clears against the active universe; DMA fresh to 07-02 rebuilt clean at 100% active. **TD-S65-NEW-1** filed (`check_eod_coverage_freshness.py` mis-tuned → `/1` false-OK; guard-correctness, display-not-gate). Staged: 5 Lovable prompt docs reproduced+homed `docs/lovable_prompts/` (the S64 “3” count corrected to 5) + `sql/2026-07-03_enh116_console_anon_grants.sql`; intraday-drift banner prompt ready (deploy pending). 0 confirmed commits; 0 new ADR; 0 TDs closed. See `merdian_reference.json` v44 S65 change_log. |

*MERIDIAN System Map — established Session 23, 2026-05-09. Last updated Session 67, 2026-07-10 (§S67 — breadth/DMA freeze RESOLVED; the S66 "unidentified/decoupled builder" finding CORRECTED [writer IS `build_breadth_indicators_daily_local.py`, invoked by `run_equity_eod_until_done.py`; true cause = Local retired ~Jun 7 per ADR-006 leaving the canonical `40 10` AWS EOD cron self-aborting on a builder rc=1 loop-break at L182]; fix = builder rc non-fatal, verified DMAs rebuilt 06-04→07-06 @ 1,355/97.83%; three defects hardened [read-at-use token, recency floor, denominator = 1,385 active not 1,159 window-peak, true ceiling 97.83%]; commit `f5b9afd`; L204 writer attribution corrected). Previous Session 65, 2026-07-04→07 (S65 — OAuth credential rotation APPLIED [new Google client; oauth2-proxy active(running); old-client delete + denial test pending] + breadth/`equity_eod` thread resolved [07-03/07-06 = Dhan EOD publish-lag, NOT a bug; `compute_date_window` T−1/220 proven correct; universe ceiling ~1,159 active — NOTE corrected S67 to 1,385 active/97.83% ceiling] + TD-S65-NEW-1 filed [`check_eod_coverage_freshness.py` mis-tuned] + 5 Lovable prompt docs reproduced/homed + intraday-drift banner prompt-ready). Previous Session 64, 2026-07-04 (§S64 — ENH-116 Ambient Environment Intelligence built + deployed end-to-end [tables `market_environment_snapshots` + `expiry_outcomes` + view `v_expiry_base_rates`; four writers; three AWS crons] + Marketview v5 six-page terminal + public TLS/Google-auth domain marketview.meridianalpha.in). Previous Session 63, 2026-07-02 (§S63 — SENSEX `compute_flip_level` fix deployed `dc63bb3` + ENH-115 P1 FII/DII participant-positioning writer/backfill/cash/cron LIVE + ENH-07 A Phase-2 commits documented). Previous Session 54, 2026-06-16 (S53–S54 crontab/orchestration recovery + ingest `*/5` + first-full-day audit isolating SENSEX compute under-write TD-S54-NEW-1); previous Session 40, 2026-05-29 (TD-S37-01 closed via view-tau patch + Marketview v4 atomic-card redesign + AWS deploy pipeline established + `v_max_pain_by_strike` view created + `update_parameter` RPC `chk_valid_from_to` bug DISCOVERED+FIXED same-session via `valid_to DROP DEFAULT`). Previous: Session 36, 2026-05-25 (TD-S30-CANDIDATE-1 closed-misdiagnosis + ENH-99 SHIPPED capture-layer resilience). Updated inline per Doc Protocol v4 Rule 1 + Rule 9.1. Source authority: `merdian_reference.json` for canonical file paths and statuses; this Map for human-readable architectural narrative and pipeline ordering.*

---

## §A.X — Replay layer (`C:\GammaEnginePython\replay\`) — added Session 24, 2026-05-09

Built per ADR-008 zero-touch constraint. This is a sibling tree to the live scripts; NOT a fork or set of monkey-patches. Live scripts physically untouched. All replay scripts at `C:\GammaEnginePython\replay\`. Operator-invoked only — no Task Scheduler entries.

| Script | Purpose | Reads | Writes | Called by |
|---|---|---|---|---|
| `replay_clock.py` | UTC/IST constants, `parse_replay_ts()`, `replay_today_ist()`, `to_iso_utc()`, `assert_outside_market_hours()` (08:00-16:30 IST weekday block); 12/12 self-tests | — | — | All replay scripts (import only) |
| `replay_execution_log.py` | Mirror of `core/execution_log.py` with table → `script_execution_log_replay`, host=`replay`, atexit hook preserved | `script_execution_log_replay` (PATCH for set_symbol) | `script_execution_log_replay` (INSERT/PATCH) | All replay scripts |
| `replay_chain_reconstructor.py` | Reconstruct `option_chain_snapshots_replay` + `market_spot_snapshots_replay` for a date from hist_*; computes IV via inverse Black-Scholes Newton-Raphson; with TD-087 5h30m subtract on read for option bars + TD-094 OI lift from live `option_chain_snapshots` per ±150s match window | `hist_spot_bars_1m`, `hist_option_bars_1m`, `instruments`, live `option_chain_snapshots` (OI lift only) | `option_chain_snapshots_replay`, `market_spot_snapshots_replay` | `replay_runner_for_date.py` (Phase 4 orchestrator); manual CLI invocation |
| `replay_compute_gamma_metrics.py` | Mirror of `compute_gamma_metrics_local.py` | `option_chain_snapshots_replay` (filter by run_id) | `gamma_metrics_replay` | Orchestrator; manual `--replay-ts --run-id --symbol` |
| `replay_compute_volatility_metrics.py` | Mirror of `compute_volatility_metrics_local.py`; replaces `fetch_india_vix()` with `india_vix_daily` historical close | `option_chain_snapshots_replay`, live `india_vix_daily` (history), `volatility_snapshots_replay` (prior cycles) | `volatility_snapshots_replay` | Orchestrator; manual `--replay-ts --run-id --symbol` |
| `replay_build_momentum_features.py` | Mirror of `build_momentum_features_local.py`; cycle_ts from `--replay-ts` | `market_spot_snapshots_replay`, `gamma_metrics_replay`, `momentum_snapshots_replay` (prior session_vwap), live `market_breadth_intraday` (filtered by replay_date) | `momentum_snapshots_replay` | Orchestrator; manual `--replay-ts --symbol` |
| `replay_build_market_state_snapshot.py` | Mirror of `build_market_state_snapshot_local.py`; consolidator | `gamma_metrics_replay`, `volatility_snapshots_replay`, `momentum_snapshots_replay` (`ts <= replay_ts` semantics), live `market_breadth_intraday`, live `weighted_constituent_breadth_snapshots` | `market_state_snapshots_replay` | Orchestrator; manual `--replay-ts --symbol` |
| `replay_detect_ict_patterns_runner.py` | Mirror of `detect_ict_patterns_runner.py`; `bar_ts < replay_ts` strict; skips hourly 1H zone rebuild (already in live ict_htf_zones for replay_date) | `hist_spot_bars_1m` (filtered `bar_ts < replay_ts`), live `ict_htf_zones` (filtered by replay_date), `ict_zones_replay`, `market_state_snapshots_replay` (atm_iv lookup), `option_chain_snapshots_replay` (expiry lookup), live `capital_tracker` (current state, accepted) | `ict_zones_replay` (new patterns + breach updates + Kelly lots) | Orchestrator; manual `--replay-ts --symbol` |
| `replay_compute_options_flow.py` | Mirror of `compute_options_flow_local.py`; CLI changed to `--replay-ts --symbol --run-id` per orchestrator pattern | `option_chain_snapshots_replay` (filter by run_id) | `options_flow_snapshots_replay` | Orchestrator; manual `--replay-ts --run-id --symbol` |
| `replay_build_trade_signal.py` | Mirror of `build_trade_signal_local.py`; ALL gates preserved exactly (ENH-53/55/76/77/78, DTE, VIX-elevated, power-hour using `replay_ts.astimezone(IST).hour`, LONG_GAMMA, NO_FLIP, signal_v4); ICT enrichment from `ict_zones_replay`; PO3 from live `po3_session_state`; ENH-06 capital from live `capital_tracker` | `market_state_snapshots_replay`, `options_flow_snapshots_replay`, `ict_zones_replay`, live `po3_session_state` (filtered by replay_date), live `capital_tracker` | `signal_snapshots_replay` | Orchestrator; manual `--replay-ts --symbol` |
| `replay_runner_for_date.py` | Phase 4 orchestrator. File lock at `replay/runtime/replay.lock`; OOH guard at entry; TRUNCATE 9 `_replay` tables (preserves `script_execution_log_replay` audit); reconstruct chain + spot via `replay_chain_reconstructor.reconstruct()`; for each of 76 boundaries iterate scripts in V19 §5.2 order PER BOUNDARY (gamma → volatility → momentum → market_state → ICT → options_flow → signal); subprocess.run per script; per-script success-rate matrix at end. CLI: `replay_date YYYY-MM-DD [--first-n-boundaries N] [--skip-truncate] [--skip-reconstruct]` | All `_replay` tables (TRUNCATE), reads via subprocess'd replay scripts | All `_replay` tables (writes via subprocess'd replay scripts) | Operator manual; never on cron/scheduler |

**Status as of S24 close:** Phase 4b validated full-day on 2026-05-07 — 1056/1064 invocations (99.2%) succeeded in 5009s. ENH-95 candidate filed for in-process orchestrator optimization (~85 min → 10-15 min estimated, deferred until first what-if experiment campaign demonstrates need). Replay is operator-invoked only; no scheduled runs.

**Migration file:** `C:\GammaEnginePython\replay\migrations\001_create_replay_tables.sql` — applied 2026-05-09.

---

## §B.X — Replay tables (`*_replay` mirrors) — added Session 24, 2026-05-09

Created Session 24, 2026-05-09 via SQL migration `replay/migrations/001_create_replay_tables.sql`. All 10 tables created with `CREATE TABLE LIKE <live_table> INCLUDING ALL` — schema parity with live, separate row spaces. No views, no triggers. TRUNCATEd at start of every full-day replay orchestrator run except `script_execution_log_replay` which accumulates as audit.

| Table | Mirrors | Purpose |
|---|---|---|
| `option_chain_snapshots_replay` | `option_chain_snapshots` | Reconstructed chain rows (OHLC + IV via Black-Scholes + OI lifted from live per TD-094) |
| `market_spot_snapshots_replay` | `market_spot_snapshots` | Reconstructed spot rows from `hist_spot_bars_1m` at 5-min boundaries |
| `gamma_metrics_replay` | `gamma_metrics` | Replay gamma compute output (regime, gamma_zone, flip_level, net_gex, straddle_atm) |
| `volatility_snapshots_replay` | `volatility_snapshots` | Replay volatility compute output; VIX sourced from `india_vix_daily` historical close (replaces live `fetch_india_vix()` network call) |
| `momentum_snapshots_replay` | `momentum_snapshots` | Replay momentum features (ret_5m/15m/30m/60m/session, vwap_slope, atm_straddle_change, momentum_regime). 5-min vs 1-min spot granularity vs live is a documented divergence per ADR-008. |
| `market_state_snapshots_replay` | `market_state_snapshots` | Replay 6-component JSONB state (gamma_features + breadth_features + volatility_features + momentum_features + wcb_features + spot/expiry context) |
| `ict_zones_replay` | `ict_zones` | Replay ICT pattern detection output (intraday zones with breach status + Kelly tier lots). Requires orchestrator boundary sequence to reproduce live behavior — single-boundary ad-hoc invocations under-detect because patterns whose anchor bar is outside 30-bar lookback are missed. |
| `signal_snapshots_replay` | `signal_snapshots` | Replay signal-builder output — apex of pipeline; this is the what-if comparison target. Per ADR-008 §"What 'what-if experiment' means", baseline replay snapshot is preserved (CTAS or CSV) before modified-code re-run, then SQL-diffed. |
| `options_flow_snapshots_replay` | `options_flow_snapshots` | Replay options flow — PCR, skew_regime, flow_regime, ce/pe vol_oi ratios per ATM±5 window |
| `script_execution_log_replay` | `script_execution_log` | Replay audit trail; host='replay' on every row; preserved across runs (NOT truncated by orchestrator) so audit history of every experiment is retained automatically. Same ENH-72 write-contract semantics as live ExecutionLog. |

**Permitted live reads from replay code (immutable historical reference per ADR-008):** `instruments`, `hist_spot_bars_1m`, `hist_option_bars_1m`, `india_vix_daily`, `option_chain_snapshots` (for OI lift only), `market_breadth_intraday`, `weighted_constituent_breadth_snapshots`, `ict_htf_zones`, `po3_session_state`, `capital_tracker`. **Live writes from replay code: PROHIBITED architecturally** (replay scripts only address `*_replay` table names; constraint is structural, not a runtime check).

---

## §A.S29 — Production scripts touched in Session 29

> Per Doc Protocol v4 §1 (System Map update trigger). S29 had two halves: (1) firefighting on 2026-05-14 (operational + 2 production code patches + 1 new orchestrator + multiple Task Scheduler config updates), (2) backfill/dashboard build work 2026-05-14→2026-05-16 (vol_analytics backfill, Phase 0b tests, gamma_metrics backfill, market view dashboard).

### S29 firefighting changes (2026-05-14)

| Change | File | Detail |
|---|---|---|
| **NEW orchestrator** | `run_ict_htf_zones_daily.py` | Python orchestrator replacing pre-S29 `.bat` for `MERDIAN_ICT_HTF_Zones_0845`. Calls `build_ict_htf_zones.py --timeframe both`, `--timeframe H`, `generate_pine_overlay.py` via subprocess; rc-fold via `max(rc_wd, rc_h, rc_pine)`; banner format preserved bit-identical. `sys.executable` ensures pythonw propagation. Registered in §A.4. |
| **Code patch (TD-NEW-I)** | `merdian_daily_audit.py` | Threshold reductions: `spot_bars_per_symbol_min: 370 → 365`, `market_spot_snapshots_per_symbol: 370 → 365`. Resolves spurious FAIL on 98% coverage days. Patch via `patch_s29_td_new_i_j_v2.py`; backup `merdian_daily_audit_PRE_S29_TD_NEW_I_J_V2.py`. |
| **Code patch (TD-NEW-J = TD-083)** | `capture_spot_1m_v2.py` | Docstring L36 + call-site L346: `'OUTSIDE_MARKET_HOURS'` → `'OFF_HOURS'` (matches `chk_exit_reason_valid` closed-set constraint). Eliminates daily false-alarm CRASH rows from pre/post-market firings. Backup `capture_spot_1m_v2_PRE_S29_TD_NEW_I_J_V2.py`. |
| **Task Scheduler config** | 9 tasks re-registered to pythonw + 18 tasks settings-hardened | See Topology §7.2 for the full 19-task state table. TD-061 + TD-063 RESOLVED. Backups under `backups\scheduler\20260514_184211\` + `\20260514_190443\`. |
| **Migration tooling (one-off)** | `migrate_to_pythonw.ps1` | 272-line PowerShell to bulk re-register tasks. v2 (after v1 regex captured shell redirection metacharacters). Filed in §A.9 as one-off; archive after S29 close commit. |

### S29 build changes (2026-05-14 → 2026-05-16)

| Change | File | Detail |
|---|---|---|
| **NEW backfill** | `backfill_volatility_snapshots.py` | Full-year `volatility_snapshots` backfill from `hist_atm_option_bars_5m` + `hist_spot_bars_5m` with inverse-BS IV solve. Stage 1 of Phase 0b prep. 19,520 rows written. |
| **NEW backfill** | `backfill_vol_analytics.py` | Stage 2: `vol_analytics` regime classification from backfilled `volatility_snapshots`. 24,758 rows written. Regime mix: LOW 38.1%, COMPRESSED 32.7%, FAIR 15.1%, HIGH 14.1%. |
| **NEW analysis** | `phase0b_rr_conditional_wr.py` | Phase 0b P7 test — joins `hist_pattern_signals` × `vol_analytics` × `hist_atm_option_bars_5m`. Verdict: **FAIL** on ADR-002 v2 P7 4-way regime gate. χ²=1.56, p≈0.30 across regimes. |
| **NEW analysis** | `phase0b_compressed_veto.py` | Salvage test — COMPRESSED-veto binary. Verdict: **FAIL on power** (right direction, variance dominates). Bootstrap CI [-3.36, +17.69]pp includes zero. |
| **NEW analysis** | `phase0b_p5_pinned_proxy.py` | Proxy P5 PINNED test. Initial run constrained by gamma_metrics sparsity (N=3 attributed); pending re-run on backfilled gamma_metrics cohort. |
| **NEW backfill** | `backfill_gamma_metrics_to_main.py` | Full-year `gamma_metrics` backfill from `hist_option_bars_1m` + `hist_spot_bars_1m`. Reimplements live writer math (TD-NEW-2 Parts A+B + TD-NEW-3 explicit citations to commit `241f943`). Unblocked by new DB index `ix_hist_option_bars_1m_bar_ts_strike` (created S29). |
| **NEW dashboard** | `market_view.html` | VRDNation-replica IV view — Plus Jakarta Sans + JetBrains Mono, Chart.js, DTE pill selector 0-6, IV badge, trading insights. |
| **NEW data builder** | `build_straddle_premium_data.py` | Generates `market_view_data.json` for the dashboard. |

### S29 stale-doc updates

| Item | Before | After |
|---|---|---|
| TD-094 ("`hist_option_bars_1m.oi` is 0 — S22 backfill broken via Kite limitation") | Active stale | **REOPENED FOR RESTATEMENT** — vendor data replaced S22's broken Kite backfill; OI populated 99.9% (verified S29 query: avg ~1M, max 66M across 12 months). TD-094 reclassified at S29 close as "stale documentation, vendor data healthy". Unblocks all gamma-context Phase 0b dimensions (P1 LONG_GAMMA, P3 flip_distance, P5 PINNED, ENH-80 per-strike GEX). |

---

## §B.S29 — Tables touched in Session 29

| Change | Table | Detail |
|---|---|---|
| **CRITICAL_RULE update** | `market_ticks` | Retention cron migrated jobid 45 → jobid 46 (`*/30 * * * 1-5`, 1-hour horizon). See §B.1 entry. |
| **Backfill writes** | `volatility_snapshots` | +19,520 rows S29 backfill (Apr 2025 → Mar 2026) |
| **Backfill writes** | `vol_analytics` | +24,758 rows S29 backfill |
| **Backfill writes** | `gamma_metrics` | Full-year backfill in progress at S29 close; ~29,437 pre-existing + new from full-year run |
| **New DB index** | `hist_option_bars_1m` | `CREATE INDEX ix_hist_option_bars_1m_bar_ts_strike ON hist_option_bars_1m (bar_ts, strike, option_type)` — created via direct DB connection with `SET statement_timeout=0` (PostgREST 8s timeout doesn't apply). Unblocks per-cycle indexed lookups for gamma backfill. |

---

## §A.S35 — Production scripts touched in Session 35

| Change | Script | Detail |
|---|---|---|
| **PATCHED** | `build_ict_primitives.py` (Local) | Four S35 patches applied via `patch_s35_*.py`: (1) `patch_s35_enh106_v8_dual_source.py` — adds `CHAIN_TIER_BOUNDARY_UTC = 2026-04-01`, `_source_tier()` + `_prefetch_hocs_for_tuple()` helpers, rewrites `_prefetch_chain_for_primitives` to route per-tuple by anchor timestamp; (2) `patch_s35_enh106_v8p1_expiry_calendar_union.py` — `_load_expiry_calendar` UNIONs vendor `hist_option_bars_1m.expiry_date` + HOCS expiries via new RPC; (3) `patch_s35_enh106_v8p2_hocs_expiries_rpc.py` — swaps PostgREST DISTINCT pagination for direct RPC call `get_hocs_distinct_expiries(text)`; (4) `patch_s35_adr012_v9_sl_writer.py` — adds `SL_BUFFER_PCT_DEFAULT = 0.005` constant, 5 `OutcomeRow` SL fields (`sl_level`, `sl_buffer_pct`, `sl_triggered_ts`, `sl_exit_prem`, `pnl_with_sl_pct`), SL evaluation block in `compute_retest_atm_pnl` walking aggregated 5m bars from `first_retest_ts + 5min` through 15:25 IST EOD, upsert plumbing for 5 new columns. 4 backups preserved: `build_ict_primitives_PRE_S35.py`, `_PRE_S35_v8p1.py`, `_PRE_S35_v8p2.py`, `_PRE_S35_v9.py`. AST validated pre+post each patch. Smoke test PASS after v9. Single-cell n=5 validation on 2026-05-14 NIFTY M5 cohort confirms BEAR SL exits 13-14pp better than held-to-EOD. |
| **CALLED** | `ingest_option_chain_local.py` (Local + AWS) | Existing script — no patch; S35 cataloguing only. Name is misleading: writes both `option_chain_snapshots` (live cadence — ATM±N strikes per cycle) AND `historical_option_chain_snapshots` (HOCS — point-in-time 5m historical archive that is the post-2026-04-01 chain-history canonical). Strike-coverage structural limit (TD-S35-NEW-1 S2): retests with large spot drift can miss held-strike at retest moment. Recovery requires writer widening or ADR-013 Breeze canonical adoption. |
| **NEW backfill** | `fill_2026_04_16_breeze_v3.py` (MERIDIAN AWS) | One-shot surgical backfill of 2026-04-16 chain coverage gap in HOCS using ICICI Direct Breeze API from MERIDIAN AWS (SEBI static-IP whitelist required Elastic IP `13.63.27.85`). 107,630 rows written (NIFTY 61,899 + SENSEX 45,731) `source='breeze_backfill_s35'` in 4-5min wallclock. v3 hardening: UUID `run_id` per invocation (HOCS NOT NULL); real-rows-only success log (v1/v2 silently lied via accumulator state); symbol-scoped pre-flight; SENSEX `stock_code='BSESEN'` empirically discovered via 6-variant probe per TD-S35-NEW-3. md5 `5eae3849776ec2a6061ed2100ecb0e13`. File transfer to MERIDIAN AWS used nano multi-line paste (base64 single-line exceeded SSM terminal buffer ~4KB). |

### S35 stale-doc updates

| Item | Before | After |
|---|---|---|
| TD-S34-NEW-4 (post-2026-04-01 chain coverage gap in `hist_option_bars_1m`) | Filed S34 OPEN — vendor stopped delivering | **CLOSED-MECHANICAL S35** — diagnosed as two-tier architecture: pre-Apr-2026 vendor `hist_option_bars_1m` + post-Apr-2026 MERDIAN-ingest `historical_option_chain_snapshots` (HOCS). ENH-106 v8 dual-source reader routes per-tuple by 2026-04-01 UTC boundary; 81% post-Apr-2026 retest recovery on zone-primitive denominator after v8 + Breeze 2026-04-16 surgical fill. Structural residual 75 attributed to TD-S35-NEW-1 HOCS strike-coverage limit. |
| ADR-012 (spot-anchored SL doctrine) | ACCEPTED S34 (n=7 foundation) — writer-extension pending | **IMPLEMENTED S35** via writer v9 patch (`patch_s35_adr012_v9_sl_writer.py`); 5 schema columns added; SL evaluation in `compute_retest_atm_pnl`; full validation cohort gated on S36 TRUNCATE + full recompute. |

---

## §B.S35 — Tables, RPCs, and indexes touched in Session 35

| Change | Object | Detail |
|---|---|---|
| **Schema add** | `ict_primitive_outcomes` | `ADD COLUMN option_pnl_source TEXT` — chain data tier audit tag for ENH-106 v8 dual-source reader. Values: `'merdian_hist_5m'` (HOCS-sourced post-Apr-2026), `'hist_option_bars_1m'` (vendor-sourced pre-Apr-2026), or NULL (no option PnL computed). DDL: `20260524_enh106_v8_option_pnl_source.sql`. |
| **Schema add** | `ict_primitive_outcomes` | 5 ADR-012 SL columns: `sl_level NUMERIC`, `sl_buffer_pct NUMERIC`, `sl_triggered_ts TIMESTAMPTZ`, `sl_exit_prem NUMERIC`, `pnl_with_sl_pct NUMERIC`. BULL: trigger close < zone_low × (1 − X); BEAR: trigger close > zone_high × (1 + X); X = `SL_BUFFER_PCT_DEFAULT = 0.005` per ADR-012 §3. Level primitives (PDH/PDL/PWH/etc.) skip SL by design (no zone bounds — NULL); `pnl_with_sl_pct` falls back to `option_pnl_eod` on no-trigger. DDL: `20260524_adr012_v9_sl_columns.sql`. |
| **Writer behavior** | `ict_primitive_outcomes` | TD-S35-NEW-4 S3 codification: `build_ict_primitives.py upsert_outcomes` is INSERT-only — schema column adds do NOT backfill existing rows. New columns populate only on freshly-inserted rows; existing rows show NULL until explicitly DELETE'd or full-table TRUNCATE'd before recompute. |
| **Data writes** | `ict_primitive_outcomes` | TRUNCATE + full re-backfill 19,571 rows (NIFTY 8,925 + SENSEX 10,646) in 2,107s wallclock. All `option_pnl_source` populated (no NULLs on chain-tier-eligible retests); ADR-012 SL columns populated on zone-primitive retests, NULL on level primitives by design. |
| **Data writes** | `historical_option_chain_snapshots` (HOCS) | 107,630 INSERT rows from S35 Breeze 2026-04-16 surgical fill (NIFTY 61,899 + SENSEX 45,731) with `source='breeze_backfill_s35'`. Pre-existing rows untouched. Coverage post-fill: 41 trading days (2026-03-16 → 2026-05-22) including 2026-04-16 single-day outage previously empty. |
| **New RPC function** | `public.get_hocs_distinct_expiries(_symbol text)` | `STABLE` function returning `TABLE(expiry_date date)`. Created to replace ENH-106 v8.1's PostgREST DISTINCT pagination over 2.67M HOCS rows (wrong query shape — pagination finding 10 distinct values across 2.67M is O(N) when DB-side DISTINCT can be O(log N) via covering index). EXPLAIN ANALYZE 325ms / Index Only Scan after v8.2 index build. DDL: `20260524_enh106_v8p2_hocs_distinct_expiries_rpc.sql`. |
| **New DB index** | `historical_option_chain_snapshots` | `CREATE INDEX idx_hocs_symbol_expiry ON historical_option_chain_snapshots (symbol, expiry_date)` covering index, ~40 MB. Built via direct DB connection with `SET statement_timeout=0` (PostgREST 8s timeout doesn't apply on 2.67M-row table). Enables Index Only Scan for `get_hocs_distinct_expiries` RPC. DDL: `20260524_enh106_v8p2_hocs_expiry_index.sql`. |

### S35 architectural notes

- **HOCS is the post-2026-04-01 chain-history canonical**, not `hist_option_bars_1m` (which stopped at 2026-03-31). ENH-106 v8 dual-source reader routes per-tuple by `CHAIN_TIER_BOUNDARY_UTC = 2026-04-01 UTC` — choice was made because (a) vendor delivery to `hist_option_bars_1m` stopped exactly at that boundary, and (b) MERDIAN-ingest started building HOCS in earnest from 2026-03-16, providing 2-week overlap window for any future cross-source audit.
- **HOCS key columns:** `symbol` (TEXT, not `instrument_id` uuid), `bar_ts` (TIMESTAMPTZ, true UTC not the IST-mislabeled-as-UTC vendor convention from `hist_option_bars_1m` Bug B3), `expiry_date` (DATE), `strike` (NUMERIC), `option_type` (TEXT `'CALL'`/`'PUT'`), `ltp` (NUMERIC — not `close`), `run_id` (UUID NOT NULL).
- **`run_id` NOT NULL backfill discipline:** backfill scripts that don't set `run_id` lie silently because supabase-py wraps INSERT failures in try/except but doesn't roll back local accumulator state — codified in `fill_2026_04_16_breeze_v3.py` v3 hardening (generates UUID per invocation; real-rows-only success log).
- **Pre-Apr-2026 vendor `hist_option_bars_1m` is uncatalogued in this Map's writer column (TD-S35-NEW-2 S1):** the vendor identity + contract terms + refresh cadence + `stock_code` mappings are not documented anywhere; bus-factor-of-one institutional knowledge at risk. Catalogue at S36.

---



---

---

## §A.S36 — Production scripts touched in Session 36

> Per Doc Protocol v4 §1. S36 was capture-layer resilience: 1 misdiagnosis closure (TD-S30-CANDIDATE-1 — historical data unit-mix repair on `gamma_metrics`, no live writer regression) + 1 TD closure via ENH-99 SHIPPED (Dhan 429 retry predicate + orphan janitor + telemetry). No orchestration / schedule changes; one new Task Scheduler task (`MERDIAN_Orphan_Janitor`) — see Deployment Topology §7.2.

| Change type | Script | Description |
|---|---|---|
| **PATCHED** | `gamma_engine_retry_utils.py` (Local) | `patch_s36_enh99_v3.py` — regex-anchor replacement of entire `retry_call` function (947 matched chars; v1+v2 had failed on first-400-char literal anchor due to deeper-body mismatch). New kwarg `retry_predicate: Callable[[Exception], bool] | None = None` added to signature + per-attempt predicate evaluation (when predicate present, only retry on predicate True; non-predicate exceptions raise immediately, do not consume retry budget) + `[RETRY_BURN_DOWN]` stderr telemetry tag on final failure (carries script identity + last exception class + attempt count). Backup `gamma_engine_retry_utils_PRE_S36.py`; AST validated pre+post; +996 bytes net. Backwards-compatible — all existing call sites without `retry_predicate` kwarg continue exception-blind behavior unchanged. |
| **PATCHED** | `ingest_option_chain_local.py` (Local) | `patch_s36_enh99_v2.py` — INGEST block applied live. 2 Dhan retry sites at lines 316 + 346 bumped from `attempts=3, delay_seconds=5.0, backoff_multiplier=1.5` to `attempts=6, delay_seconds=15.0, backoff_multiplier=1.5, retry_predicate=is_dhan_429`. ~24s → ~96s retry budget; window of safety vs ~60s Dhan quota window. Local `is_dhan_429(exc)` predicate defined in module (checks `getattr(exc, 'status', None) == 429` OR string-match on `'too many requests'` / `'805'` in exception repr — error_code 805 is Dhan's "Too many requests"). Supabase INSERT retry site at line 417 intentionally NOT touched (different exception class, no quota semantics, no benefit from 429-gated retry). Backup `ingest_option_chain_local_PRE_S36.py`; +504 bytes net; AST validated. |
| **NEW** | `orphan_run_janitor.py` (Local) | Standalone reaper of orphan RUNNING rows in `script_execution_log`. v3 deployed to `C:\GammaEnginePython\` after v1/v2 iteration: v1 used `supabase-py create_client` + `SUPABASE_URL`/`SUPABASE_KEY` env names → KeyError (house convention is `SUPABASE_SERVICE_ROLE_KEY` + raw HTTP via `requests`, see `ingest_option_chain_local.py`); v2 switched to raw HTTP but included `Prefer: return=representation` header → PostgREST 400 on PATCH (D.18.3 — header interacts with RLS on PATCH path); v3 dropped Prefer header + added per-row error tolerance + body printing + int4 duration clamp (D.18.4 — `age_ms = min(int((now - started_at).total_seconds() * 1000), 2_147_483_647)` because `script_execution_log.duration_ms` is int4 and orphan ages > ~24 days overflow `2^31 - 1`). Closes any RUNNING row aged > 5 min by PATCHing `exit_reason='DATA_ERROR'` + `notes='ORPHAN_RECOVERED: age_min=N'` prefix + `finished_at=now()` + `duration_ms=<clamped>`. Daily audit greps `notes LIKE 'ORPHAN_RECOVERED%'` for visibility. CHECK constraint `chk_exit_reason_valid` excludes 'ORPHANED' literal — `DATA_ERROR` with prefixed notes is the operational pattern. Smoke-fire test 2026-05-25 17:26:26 closed 22/24 orphans + 2 stragglers via REPL after int4 clamp fix. |
| **CALLED** | `backfill_gamma_metrics_to_main.py` (Local) | TD-S30-CANDIDATE-1 March epoch recovery invocation: `python backfill_gamma_metrics_to_main.py --start 2026-03-02 --end 2026-05-04 --mode overwrite --symbol both` — 2,850 cycles written; March epoch fully recovered to Cr units (overwrote pre-S27 raw-rupees rows from the live writer's pre-/1e7-patch window). April-early-May ~4,300 rows could not recompute (chain coverage residual under TD-S35-NEW-1 sparse `hist_option_bars_1m`) — these were DELETEd via `DELETE FROM gamma_metrics WHERE ts >= '2026-03-02' AND ts < '2026-05-12' AND ABS(net_gex) > 1e8`. No patch to the script itself; existing S29-era logic at HEAD commit (confirmed via `findstr /N /C:"1e7" backfill_gamma_metrics_to_main.py`). Cataloguing-only entry for S36 traceability. |

### S36 stale-doc updates

| Document item | Prior state | New state |
|---|---|---|
| TD-S30-CANDIDATE-1 ("live `gamma_metrics.net_gex` Cr unit regression" — carried 7 sessions S29 → S35) | OPEN — assumed live writer regression | **CLOSED-MISDIAGNOSIS S36** — direct read of writer function body in first turn confirmed `/1e7` Cr conversion intact at S27 commit `241f943`. Residual was historical data unit-mix from pre-S27 raw-rupees window, not live regression. Three-epoch SQL confirmed (pre-2026-03 Cr / 2026-03-02→2026-05-04 raw-rupees / post-2026-05-11 Cr). March recovered via overwrite-recompute; Apr-early-May ~4,300 rows DELETE'd as confirmed gaps. Foundational diagnosis-ordering lesson codified §D.18.1. |
| TD-080 ("Dhan 429 retry layer + circuit breaker" — ENH-99 reserved S29, carried 5 sessions S29 → S35) | PROPOSED — spec carried as ENH-99 reservation | **CLOSED via ENH-99 SHIPPED S36** — three failure modes diagnosed against `script_execution_log` (Mode A 429 quota / Mode B 401 token / Mode C orphan RUNNING). Mode B DROPPED as solved upstream S29 (zero post-S29 401s in 11 instrumented days). Components 1+2+3 shipped: retry predicate `is_dhan_429` + orphan janitor + telemetry. Component 4 audit thresholds deferred. |

## §B.S36 — Tables touched in Session 36

| Change type | Table | Description |
|---|---|---|
| **Data writes (overwrite + delete)** | `gamma_metrics` | TD-S30-CANDIDATE-1 cleanup: 2,850 cycles overwritten on March epoch (via `backfill_gamma_metrics_to_main.py --mode overwrite`); ~4,300 rows DELETEd via `DELETE FROM gamma_metrics WHERE ts >= '2026-03-02' AND ts < '2026-05-12' AND ABS(net_gex) > 1e8` (April-early-May raw-rupees window with no chain data available for recompute under TD-S35-NEW-1); 1 outlier 2026-05-19 09:55:14 NIFTY -4.7B from a single cycle DELETEd. Post-cleanup: every remaining row magnitude is consistent with Cr units (no raw-rupee outliers above `1e8` threshold survive). Residual Apr-early-May row gap filed as TD-S36-NEW-1 S3 (architecturally bounded by ADR-013 Breeze fallback when n≥3 backfills accumulated). |
| **Data updates** | `script_execution_log` | 24 orphan RUNNING rows aged 0.7-25 days closed via `orphan_run_janitor.py` v3 smoke-fire + 2 REPL stragglers (after int4 duration clamp fix). PATCH set `exit_reason='DATA_ERROR'` + `notes='ORPHAN_RECOVERED: age_min=N'` prefix + `finished_at=now()` + `duration_ms=<min(actual_age_ms, 2147483647)>`. Affected scripts: `compute_gamma_metrics_local` (largest cluster), `capture_spot_1m_v2`, `detect_ict_patterns_runner`, `build_trade_signal_local`, `ingest_option_chain_local`, `backfill_gamma_metrics_to_main`, `build_market_state_snapshot_local`, `compute_options_flow_local`. Final state: 0 RUNNING > 5 min. CHECK constraint `chk_exit_reason_valid` excludes 'ORPHANED' literal — operational pattern uses `DATA_ERROR` with notes prefix instead. |

### S36 architectural notes

- **`script_execution_log.duration_ms` is int4** — orphan-recovery durations exceeding `2^31 - 1 = 2,147,483,647 ms` (~24.85 days) overflow on PG INSERT/UPDATE. Operational pattern: clamp at write time via `min(int(age_ms), 2_147_483_647)`. Schema-level fix (migrate to int8) filed as TD-S36-NEW-4 S3 — non-urgent given clamp pattern works.
- **`script_execution_log.exit_reason` CHECK constraint `chk_exit_reason_valid`** allows only `SUCCESS, HOLIDAY_GATE, OFF_HOURS, TOKEN_EXPIRED, DATA_ERROR, SKIPPED_NO_INPUT, DEPENDENCY_MISSING, CRASH, TIMEOUT, RUNNING, DRY_RUN`. The 'ORPHANED' literal is NOT in the closed set. Janitor uses `exit_reason='DATA_ERROR'` + `notes='ORPHAN_RECOVERED: age_min=N'` prefix; daily audit greps `notes LIKE 'ORPHAN_RECOVERED%'` for visibility. Avoid proposing 'ORPHANED' constraint extension — the existing closed set is treated as architectural at S36.
- **`MERDIAN_Dhan_Token_Refresh` Task Scheduler task is not instrumented to `script_execution_log` (TD-S36-NEW-2 S3):** the script runs daily and writes to `dhan_token_probe_log` (S29-era instrumentation per TD-080 Mode B fix), but does not emit `script_execution_log` rows on start/exit. Means token-refresh failures are invisible to the daily audit pipeline that scans `script_execution_log`. Filed S3 — quick-win when next touching the token path.
- **`dhan_token_probe_log` first probe row is 2026-05-10 20:28 (TD-S36-NEW-3 S4):** pre-2026-05-10 token incidents (including the 2026-05-07 Mode B storm referenced in D.18.2) are invisible to the probe log. Documentation-only gap; the S29 instrumentation is forward-only by design — pre-S29 history is reconstructable only via `script_execution_log.exit_reason='TOKEN_EXPIRED'` rows.


---


## S55 update log (2026-06-17 — carry-forward execution sweep)

- **Orchestrator run_merdian_shadow_runner_aws.py — per-symbol run_id (commit 1889604).** `fetch_latest_run_id` (one run_id/cycle) → `fetch_latest_run_ids` ({NIFTY,SENSEX}); gamma + volatility now run ONCE PER SYMBOL with that symbol's run_id (labels carry the symbol). Closes the SENSEX compute under-write (TD-S54-NEW-1) at the code layer — each cycle previously computed only whichever symbol's ingest landed last in created_at order. gamma read path verified clean.
- **compute_volatility_metrics_local.py read-path repointed (commit e6fba1b).** Two reads (L351 fetch_recent_volatility_rows, L454 fetch_last_valid_vix_snapshot) + provenance label (L671) were querying the dead table `compute_volatility_metrics` (S48 fixed the write/TARGET_TABLE, left the reads); repointed to production `volatility_snapshots` (reads stay on prod per TD-NEW-12). Closes TD-S55-NEW-1. Pre-fix rows carry blank intraday-change context (forward-only correctness).
- **seed_trading_calendar.py — NEW script.** Rule-engine-driven (get_session_config_for_date), next-N-days, full-schema idempotent upsert on trade_date into `trading_calendar`; cron 02:30 UTC daily. Reads from trading_calendar.py (the rule engine) + trading_calendar.json (holidays). Retires the daily manual calendar insert (TD-S54-NEW-4 seeder half).
- **stage2_db_contract.py V18A-03 tightened (commit c2910e8).** check_trading_calendar_today now selects open_time and gates PASS on open_time present (FAIL points at the seeder) — aligns preflight with the capture gate's open_time IS NOT NULL (TD-S54-NEW-4 preflight half).
- **capture_postmarket_1600.py — non-blank exit reason (commit 5b92433).** Wrapper now emits exit code + stderr + stdout tail (TD-S54-NEW-3). Real failure was the futures SyntaxError cascading the prerequisite gate.
- **capture_index_futures_snapshot_local.py — Windows-path fix (commit 66f8252).** Three sites: L50 DEBUG_DIR repointed to script-dir + mkdir; L246/L253 relative_to f-strings dropped. Parses + runs on AWS now; futures still DARK because dhan_scripmaster is stale (no June index futures) and reload_dhan_scripmaster_from_csv.py is not yet AWS-ported. Cron stays commented (TD-S53-NEW-6).
- **Schema: `script_execution_log.duration_ms` migrated int4 → bigint (TD-S36-NEW-4 CLOSED).** SUPERSEDES the int4-overflow clamp note in the gotchas list above — the `min(int(age_ms), 2_147_483_647)` write-time clamp is no longer required (clamp is harmless if left in place).
- **Reference baseline correction:** option_chain FULL rows/fire are NIFTY 460 (230 strikes × 2) and SENSEX 372 (186 strikes × 2), stable all session — retire the stale 534/606 figures.
- **Breadth chain (TD-S48-NEW-1) re-diagnosed (OPEN):** ws_feed_zerodha.py (MALPHA) → market_ticks → ingest_breadth_from_ticks.py (AWS) → breadth_intraday_history → market_breadth_intraday. ws_feed_zerodha.py ABSENT from MALPHA; feed dark since 06-11; one closing read next session (what ingest_breadth_from_ticks SELECTs as its tick source) + restore under systemd.

---


## S56 + S57 update log (2026-06-18 / 2026-06-19)

### S56 (2026-06-18 — reconstructed at S57)
- **Futures resolver exact-match fix.** `capture_index_futures_snapshot_local.py` NIFTY → NIFTYNXT50 `DISPLAY_NAME ilike.*NIFTY*` substring bug fixed to exact `UNDERLYING_SYMBOL = eq.{symbol}` + `INSTRUMENT = eq.FUTIDX` (commit `8eae351`); 3 garbage `index_futures_snapshots` rows deleted (NIFTYNXT50, BANKNIFTY, SENSEX50, 2026-03-27 era).
- **Scripmaster reloader ported to AWS.** NEW `reload_dhan_scripmaster.py` (commit `132eddc`) — staging table `dhan_scripmaster_staging` + transactional swap RPC `swap_dhan_scripmaster()` (TRUNCATE-in-plpgsql to bypass the safe-update guard); 234,882 rows; FUTIDX resolves through Aug 2026. Replaces the non-atomic Local Windows-CSV `reload_dhan_scripmaster_from_csv.py`. Closes the S55 NEW-6 contract-resolution tail; futures cron `*/5 04-09 UTC` re-enabled both symbols.
- **New table:** `dhan_scripmaster_staging` (written by reload_dhan_scripmaster.py; swapped into dhan_scripmaster via the RPC).
- **Breadth-feed supervision built (surfaced post-S57 from git log).** S56 also authored + git-tracked the supervision scaffolding for rebuild-safety: wsfeed preflight (commit `afe8112` — tolerate `.env` special chars, drop `set -u` around `source`) + wsfeed alert script + **5 `systemd` units under `deploy/systemd/`** (commits `30cca59` + `b627914`). BUILT + committed but NOT enabled on MALPHA — S57 found the feed still unsupervised in an AWS `screen`; cutover/enable = ADR-018 D1 (TD-S57-NEW-1).

### S57 (2026-06-19)
- **Data audit 06-19 CLEAN:** chain 83/83 distinct ts both symbols from 03:00; all six derived tables exact 82/82 1:1 NIFTY:SENSEX (TD-S54-NEW-1 closed on DATA); futures 144 fires/symbol, basis 0.017–0.299%.
- **Breadth chain host correction (SUPERSEDES the S55 note above):** `ws_feed_zerodha.py` was NOT absent from MALPHA — it was running on **AWS** (not MALPHA) since 06-11 in a detached `screen`, holding an expired Zerodha token, 403-looping, writing zero-coverage rows. That hollow-write is why market_ticks read empty yet breadth "worked" through 06-11. Remediated live (token refresh MALPHA + PID 259620 kill -9 + clean restart, 2213 instruments). **Canonical home is MALPHA under `systemd`** per ADR-018 D1.
- **ADR-018 ACCEPTED** — breadth-feed supervision (D1 systemd-on-MALPHA + WCB cron fix; D2 mandatory recency-floor reader guard) + signal-subsystem disposition (D3 SMDM retired evidence-based vs ENH-30; D4 ENH-SDM AWS orchestrator-integrated per ADR-006).
- **SMDM RETIRED** — `compute_smdm_local.py` + `smdm_snapshots` retired (ADR-018 D3); STOP_HUNT/SQUEEZE flags + gamma-squeeze scalar dropped; manipulation-footprint + flow-velocity carried into ENH-SDM.
- **New table (PLANNED):** `structural_divergence_snapshots` (written by `compute_structural_divergence_local.py`, ENH-SDM, AWS orchestrator-integrated; consumers must apply ADR-018 D2 recency-floor guard).
- **Signal-subsystem orphans (S49 Local-disable):** options_flow_snapshots / iv_context_snapshots / shadow-v3 NOT migrated; disposition (port-to-AWS vs deprecate) open.

---

## §S58 (2026-06-22) — breadth supervision verified + ENH-SDM P1 schema

**New table — `structural_divergence_snapshots`** (+ `_replay` mirror, ADR-008): ENH-SDM observability monitor. Written by `compute_structural_divergence_local.py` (PLANNED P2); reads `gamma_metrics` (latest+prior) + spot. Gamma-centric primitives per CASE-2026-06-02: pin-risk rate, straddle-collapse velocity, gamma-concentration, net_gex/regime-flip + three-wick trigger. Display-not-gate. UNIQUE(symbol,ts), true-UTC. Migration `sql/2026-06-22_enh_sdm_structural_divergence_snapshots.sql`. Created S58 (empty); P2 writer carried to S59.

**Breadth feed — host correction MALPHA→AWS.** `ws_feed_zerodha.py` is supervised on **MERIDIAN AWS** under `systemd` (units `merdian-wsfeed.service` + start/stop timers, `User=ssm-user`, `/home/ssm-user/meridian-engine`), NOT MALPHA (ADR-018 D1 corrected). MALPHA = Zerodha token gateway only. Cutover + Monday-open verification done S58 (single PID, 2213 instruments, zero 403s).

**Recency-floor guard** live in `build_market_state_snapshot_local.py` (the only live latest-row breadth/WCB consumer) — stale breadth/WCB nulled → existing degraded path; `*_stale_floored` raw flags. Verified zero STALE on the Monday open. Closes TD-081.

**Signal orphans (ADR-019):** `shadow_signal_snapshots_v3` / `iv_context_snapshots` RETAINED-PENDING-REHOME; `options_flow_snapshots` RETAINED-DORMANT. None retired.

---

## §S59 (2026-06-24) — breadth-correctness guard + ICT daily-PDL write fix

**`scripts/eod_health_check.py` — REFERENCE FRESHNESS section added** (commit `6b58587`, via `patch_s59_eod_reference_freshness.py` canon-v3, +55 lines, backup `eod_health_check_PRE_S59.py`). New section checks `equity_intraday_last` was refreshed **for the audited `--date`** (anchored to `--date`, not wall-clock) and measures the **`ts`** column, FAIL on a stale baseline. Proven live: `--date 2026-06-22` → FAIL STALE BASELINE (newest ts 2026-05-20); `--date 2026-06-23/24` → OK. This is the reference-table analogue of the ADR-018 D2 recency-floor (which guarded the feed/`market_breadth_intraday`, not the prev-close reference).

**`equity_intraday_last` freshness semantics (codified §D.25).** The table has BOTH `ts` (upsert-updated by `refresh_equity_intraday_last.py` — the real freshness column) and `created_at` (row-birth `DEFAULT now()`, never moves on upsert). All freshness checks read **`ts`**. Columns: `['ticker','ts','last_price','created_at']`, `ticker` is `NSE:`-prefixed (normalize via `norm_sym()` to match bare-`symbol` keys). The breadth prev-close baseline was FROZEN 2026-05-20→2026-06-24 because the `refresh_equity_intraday_last.py` cron was never carried onto the AWS-only host — see Deployment Topology §S59 + tech_debt TD-S59-NEW-1.

**`build_ict_htf_zones.py` — daily PDH/PDL now written unconditionally** (commit `2b40a4b`, `patch_s59_daily_pdl_unconditional.py` canon-v3, backup `build_ict_htf_zones_PRE_S59.py`, **Local** Task-Scheduler job — not AWS). The daily call site no longer passes the freshly-built daily PDH/PDL through `filter_breached_zones()`; `detect_daily_zones` emits exactly one PDH + one PDL per run (single prior day, no loop), so the proximity prune was unnecessary and dropped fresh PDLs on down-close days (the prior-day CLOSE used as `current_spot` sits inside the new PDL band built from the prior-day LOW). **Weekly block left filtered** (`detect_weekly_zones` loops the lookback and emits many PDH/PDL → still needs the nearest-2 prune). Verified `D PDL 23776-23796 => ACTIVE` for 06-24. See tech_debt TD-S59-NEW-3.

**Clarification — `build_ict_htf_zones.py` + `generate_pine_overlay.py` run on LOCAL** (Windows Task Scheduler), not on the AWS orchestrator. Diagnostics read Supabase (shared backend), so host-of-execution is irrelevant for reads; "AWS-only" governs writers/compute.

---

## §S60 (2026-06-26, Muharram holiday) — ENH-SDM P2 writer LIVE + shared holiday gate + trading_calendar fix

**NEW writer `compute_structural_divergence_local.py` (ENH-SDM P2) — LIVE + WRITING.** Display-not-gate observability monitor. Reads `gamma_metrics` (latest + prior + session-open); writes `structural_divergence_snapshots` (UPSERT on `symbol,ts`). Wired into `run_merdian_shadow_runner_aws.py execute_pipeline` after the SENSEX `build_market_state_snapshot` step, before the NIFTY `build_trade_signal` step (commit `8cec587`) — **non-fatal** (`run_compute_step` catches non-zero/timeout/exception → False; `execute_pipeline` tallies `failed_steps`, never aborts on first failure). Nothing downstream routes on it. AS-BUILT primitives/enums ratified in `docs/decisions/ENH-SDM_structural_divergence_monitor_spec.md` (S60). Forward cohort accrues from the next open; signal/modes gated on N (S58) + the TD-S58-NEW-1 Greeks solve. Writer commit `4bd3bf5`.

**NEW `core/trading_calendar_gate.py` (shared holiday gate, TD-S60-NEW-3).** Single source of holiday gating; reads `trading_calendar`; fail-open at every branch; self-sufficient (`load_dotenv` + raw `requests`, bypasses `core.config`). Exposes `is_trading_day_today()` / `is_trading_day(iso)` / `assert_trading_day_or_exit(log=None)`. The orchestrator (`run_merdian_shadow_runner_aws.py`) is cut over to it (commit `38a82ff`, −36/+2 lines); ~28 other entrypoints carry their own inline gates and migrate incrementally. Commit `3b3b8ee` (v2, self-sufficient).

**`trading_calendar.json` corrected at source (TD-S60-NEW-2, commit `bafddc2`).** The V18E rule engine `trading_calendar.py` reads holidays from `trading_calendar.json`; it had only 2 of 15 NSE-2026 equity holidays (one misdated), so the `trading_calendar` table mismarked every holiday `is_open=true` since ~April and the pipeline ran the full compute chain on Muharram. Regenerated to the 15 official NSE-2026 equity holidays (+ Nov-8 Muhurat special session); reseeded via `seed_trading_calendar.py --days 220`; stale `is_open=true` holiday rows flipped to false by explicit UPDATE (the seeder only writes open days). 06-26 reads closed, 06-29 (Mon) reads open. This is the holiday trust-anchor for the whole system — see CLAUDE.md Rule 18.

**`market_spot_session_markers` writer rescheduled (TD-S60-NEW-1).** `build_market_spot_session_markers.py` (Local/AWS marker writer; feeds the Marketview header's `prev_close_spot`) had stalled after 2026-06-04; cron `40 10 * * 1-5` (16:10 IST) added on AWS, markers backfilled 06-05→06-25, None-guard on postmarket-ts deref (`4f676e1`), `get_open_0915` window widened + `get_prev_close_spot` walk-back-7-days (`c9c2ab3`), and a freshness guard added to `scripts/eod_health_check.py` (`5066d81`).

**`structural_divergence_snapshots` — now LIVE + writing** (was P1-schema-deployed-only at S58). Cohort starts clean Monday (the 06-26 holiday-test rows were purged, TD-S60-NEW-4). Cross-refs: tech_debt TD-S60-NEW-1..5; merdian_reference.json v39 S60 change_log; Deployment Topology §S60.

## §S61 (2026-06-27, Saturday market closed) — ENH-02 wired + ENH-07 B basis-velocity context LIVE + historical basis cohort

**ENH-02 options-flow WIRED + reader floored (TD-S61-NEW-1).** `compute_options_flow_local.py` (orphaned at the S49 migration) re-homed into `run_merdian_shadow_runner_aws.py execute_pipeline` at the canonical options_flow slot. `build_trade_signal_local.py::_fetch_options_flow()` had no recency floor and had been applying the ENH-02/04 confidence modifiers (±3/4/5 on `pcr_regime`/`skew_regime`/`flow_regime`) off a ~24-day-stale `options_flow_snapshots` row since S49; ADR-018 D2 floor added (`MERDIAN_FLOW_RECENCY_FLOOR_MIN`, default 15 min). Commits `8ddbc78` + `d16986c`.

**NEW writer `compute_basis_context_local.py` (ENH-07 B) — LIVE + WRITING.** Display-not-gate. Reads ONLY `index_futures_snapshots` (spot+basis atomic per row, no join skew); computes basis velocity over a configurable window and labels `LONG_BUILD/WEAK_LONG/SHORT_BUILD/WEAK_SHORT/NEUTRAL` via spot/velocity deadbands; writes `basis_context_snapshots` (UPSERT `symbol,ts`; DDL `2026-06-26_enh07b_basis_context_snapshots.sql`). Wired into the orchestrator (L244-245, after market_state, before trade_signal). `_fetch_basis_context()` reader (`build_trade_signal_local.py` L516, ADR-018 D2 floor `MERDIAN_BASIS_RECENCY_FLOOR_MIN`) surfaces **display-only** `basis_context_label`/`basis_velocity_pp`/`basis_context_stale` into `signal_snapshots.raw` — NO confidence modifier (context-not-gate per S37). Env `MERDIAN_BASIS_VELOCITY_WINDOW_MIN`=15 / `_SPOT_DEADBAND_PCT`=0.0002 / `_VEL_DEADBAND_PP`=0.005 / `_RECENCY_FLOOR_MIN`=15. Writer commit `141386d` (+336).

**NEW table `basis_context_snapshots` (LIVE).** Columns: `symbol`, `ts`, `context_label`, `basis_velocity_pp`, `spot_delta`, `window_min`. UNIQUE(symbol,ts) + label CHECK + index.

**NEW historical cohort `hist_basis_context` (research/one-shot).** `backfill_basis_context.py` (DDL `2026-06-26_enh07b_hist_basis_context.sql`: `id/ts/symbol/contract_series/expiry_date/basis/basis_pct_now/basis_pct_prev/basis_velocity_pp/window_min/spot_now/spot_delta/context_label/source='hist_backfill'/created_at`; UNIQUE(symbol,ts) + label CHECK + index). Pairs `hist_future_bars_1m`×`hist_spot_bars_1m` per exact minute (zero shift — TD-S61-NEW-2), per-symbol front-month selector (NIFTY `contract_series`=1 expiry-NULL with liquidity preflight; SENSEX `contract_series`=0 expiry-populated). Wrote NIFTY 92,515 (96.0% labelled, avg basis_pct 0.283%) / SENSEX 29,689 (77.1% labelled; `abs(basis_pct_now)<1.0` MANDATORY → SENSEX secondary, NIFTY reference). Coverage NIFTY 2025-04-01→2026-03-30 / SENSEX 2025-05-02→2026-03-30; ~3-month Apr–Jun 2026 hole (no hist futures). Committed `3f1fe4e`.

**`hist_future_bars_1m` + `hist_spot_bars_1m` confirmed IST-clock-as-UTC → zero pairing shift (TD-S61-NEW-2).** The assumed −5h30m futures shift was wrong (14% pairing yield); both tables are mutually-consistent IST-as-UTC → zero shift (~99%). Refines the TD-087 note for the bar-pairing case.

**ENH-07 A reframed; `core/bs_engine.py` built+validated.** The live gamma engine reads vendor (Dhan) Greeks — no live BS solver, no live rate parameter; the risk-free rate is a parameter inside the TD-S58-NEW-1 historical Greeks backfill only. `core/bs_engine.py` validated (S=25218, K=24000, P=18, T=8/365, r=6.5% → IV=21.45%, γ=0.000134). Cross-refs: tech_debt TD-S59-NEW-2 + TD-S61-NEW-1/2/3; merdian_reference.json v40 S61 change_log; Deployment Topology §S61; CLAUDE.md v1.38.

## §S62 (2026-07-01) — historical per-strike Greeks + `gamma_concentration` backfill run to completion + `hist_gamma_metrics` discovery + ENH-116 spec + flip-bug diagnosis

**ENH-07 A CLOSED (no-op, flat r).** Superseded the S61 REFRAMED/open status: (1) empirical — flat r=6.5% BS reconstruction validated vs live `gamma_metrics` (sign 99% / magnitude 0.96× / sign-regime 95%); (2) architectural — the live engine reads vendor Greeks with no rate injection, so there is no live rate parameter. The historical backfill solves at flat r=6.5% (`core/bs_engine.py` substrate).

**NEW sidecar `hist_option_greeks_1m`** — per-strike lean `iv`+`gamma`, solved from vendor `hist_option_bars_1m` (NOT mutated) by `backfill_hist_greeks.py` (vectorized numpy IV bisection; reproduces `signed_gex_vec` verbatim; deep-ITM reject + PE flip + `γ·oi·S²/1e7`). **iv is the master key** — every Greek recomputes from iv+S+K+T+r; concentration is scale-invariant and needs only gamma, so the lean schema costs nothing for the concentration use.

**KEY DISCOVERY — `hist_gamma_metrics` already existed.** A pre-existing full-window (Apr 2025–Mar 2026) both-symbol **1-minute** series (~91,325 NIFTY / 91,136 SENSEX rows; schema: `bar_ts`, `spot`, `net_gex`, `gamma_concentration`, `flip_level`, `flip_distance[_pct]`, `straddle_slope`, `regime`, `gamma_zone`, `expansion_probability`). Validated vs live: **net_gex stored UNSCALED** (×1e7 vs live's /1e7 Cr convention; median ratio ~1.007e7), ~93% sign agreement, **expiry days handled CLEANLY** (real vendor Greeks — does NOT have the 0-DTE flat-vol disease). Clock: hist `bar_ts` is IST-clock-as-UTC at `:59`; live `ts` is real UTC at `:00`; shift = **−5h30m + truncate-to-minute**. **The ONE gap: `gamma_concentration` was 100% empty.** This table IS the historical source of truth; the new-table sidecar recompute was redundant. Concentration was recoverable ONLY by re-deriving per-strike gamma from raw bars (the historical per-strike source `gex_strike_snapshots` starts 2026-05-25, zero overlap with the hist window).

**`gamma_concentration` FILLED full-window both symbols.** `fill_gamma_concentration.py` computes `gamma_concentration = max|gex|/sum|gex|` (verbatim from `compute_gamma_concentration`; Herfindahl dominance ratio, scale-invariant → the 1e7 unit convention is moot for the fill) and idempotently PATCHes ONLY that column, matched on (symbol, bar_ts). `run_fullwindow.py` orchestrated per-month solve+fill (heartbeat, loud-abort+resume, per-day granularity, token-independent). **NIFTY COMPLETE** (12 mo; expiry-day nulls exactly on the expiry Tuesdays; loud-abort on empty 2026-04; Diwali 61-bar 2025-10-21 filled). **SENSEX COMPLETE** — `ALL DONE symbol=SENSEX total 1145.4 min` (~19h) — **bar 2026-01-19** (SSLError mid-solve → TD-S62-NEW-2, one-line resume). Expiry days are LIVE-SOURCED (`SKIPPED_EXPIRY`; 0-DTE flat-vol net_gex is numerically unreconstructible — `diag_1125.py`), not reconstructed. A proven-DIVERGENT `--fast` path was ABANDONED (not loosened).

**`hist_gamma_metrics` is now the canonical historical gamma series** for both symbols, full-window, with net_gex + `gamma_concentration` + flip/regime populated — the substrate for the ENH-116 expiry-memory seed and any future ENH-SDM backward study.

**ENH-116 Ambient Environment Intelligence — SPECCED (PROPOSED, P2).** Four regime lenses (gamma-positioning / breadth-trajectory / cycle-OI-participant / macro) + post-market compiler / pre-market reconciler + three-phase expiry-memory + three-tier View/Console; two proposed schemas `market_environment_snapshots` + `expiry_outcomes`; display-not-gate first year. Spec `docs/decisions/ENH-116-ambient-environment-intelligence.md`.

**TD-S62-NEW — SENSEX `compute_flip_level` bug (StockMojo parity).** In NEGATIVE_γ the near-spot region is a uniform short-γ pit with no near-spot zero-crossing, so the ATM-outward walk falls through to a spurious deep-tail crossing (~71,500) instead of the pit→wall boundary at 77,000 (above spot). Every other reading matches StockMojo exactly; flip is the sole outlier. Fix (near-spot sign-change walk + short-γ display guard) carried to S63.

Cross-refs: tech_debt TD-S58-NEW-1 (RESOLVED) + TD-S62-NEW + TD-S62-NEW-2; Enhancement Register ENH-07 A CLOSED + ENH-116 PROPOSED; merdian_reference.json v41 S62 change_log; Deployment Topology §S62; CLAUDE.md v1.39.

## §S63 (2026-07-02) — SENSEX flip fix DEPLOYED + ENH-115 P1 FII/DII participant positioning LIVE + ENH-07 A Phase-2 commits documented

**TD-S62-NEW flip fix — DEPLOYED (`dc63bb3`).** `compute_gamma_metrics_local.py::compute_flip_level` is now regime-conditional: a near-spot sign-change walk (first cumulative-GEX sign change on each side, nearest spot) plus a short-γ display guard (label the flip ill-defined under NEGATIVE_γ when no clean near-spot crossing exists, rather than emitting a spurious deep-tail level). SENSEX flip resolves near-spot; StockMojo parity confirms.

**ENH-115 P1 FII/DII participant positioning — BUILT + LIVE + BACKFILLED.** New Local+AWS scripts `parse_participant_oi.py` (NSE archive `fao_participant_oi_<DDMMYYYY>.csv` parser), `ingest_participant_positioning.py` (EOD writer — trading-day gate, participant leg upsert under the `core.execution_log.ExecutionLog` contract, non-fatal consolidated FII/DII cash leg), `backfill_participant_oi.py` (≥1yr resumable weekday-filtered backfill). New tables `participant_oi_daily` + `fii_dii_cash_daily` + freshness view `v_participant_oi_latest` (`sql/2026-07-02_enh115_participant_positioning.sql`). Scope: participant-wise OI is **NSE(NSCCL)-only** (no BSE participant equivalent — stub dropped in-code); FII/DII cash is **ONE consolidated NSE+BSE+MSEI** `fiidiiTradeReact` report. Writer live-proven (5 rows 2026-07-01, TOTAL long==short==18,953,033); backfill 270 trading days 2025-05-28→2026-07-01 (0 failures, 17 weekday-holiday MISSes cross-checked vs NSE calendar) — seeds the ENH-116 expiry-memory cohort. Display-not-gate positioning source; feeds ENH-116 Lens 3.

**Backfill calendar-gate discipline (Rule 18 corollary).** The historical backfill does NOT use the DB `trading_calendar` gate — that gate fail-opens on historical dates the (days-220-reseeded) table doesn't cover, inflating the plan to 382 days and running 400 slow sequential lookups. Replaced with a local Mon–Fri weekday filter + NSE archive 404 as holiday ground truth (MISS ≠ FAIL). PostgREST params use list-of-tuples (Python silently drops duplicate dict keys).

**ENH-07 A Phase-2 commits documented.** `894332a → cd7078d → 0f997c7` (all `measure_rate_sensitivity.py`, a read-only rate-sensitivity probe) — the "rate immaterial" finding underpins the S62 ENH-07 A no-op close; Enhancement Register Part-4 + Part-1 reconciled (A CLOSED no-op / B SHIPPED-Measure), reference.json artifact added.

Cross-refs: tech_debt TD-S62-NEW (RESOLVED) + TD-S62-NEW-2 (carried); Enhancement Register ENH-115 P1 BUILT + ENH-07 A/B reconciled; merdian_reference.json v42 S63 change_log; Deployment Topology §S63; CLAUDE.md v1.40.

---

## S66 (2026-07-09) — guard tune, base-rate view cohort-fix, and the equity/breadth write-path decoupling

**`check_eod_coverage_freshness.py` — TUNED + LIVE (`5de5c85`, TD-S65-NEW-1 CLOSED).** Denominator = live active-universe ceiling (peak distinct-ticker count over a trailing window of published EOD dates, self-discovers ≈1,159; no hardcoded 1,385, no numerator-as-denominator); staleness in trading days off the last SETTLED trading day (excludes the current unsettled day); ~3-td Dhan-lag tolerance; fail-loud on unresolvable denominator. **KNOWN GAP (TD-S66-NEW-3):** it reads table-MAX trade_date, not per-ticker coverage %, so it flashes green over a table where 91% of tickers are a month stale.

**`v_expiry_base_rates` — amended live (`4d25733`, `sql/2026-07-09_enh116_base_rates_live_cohort.sql`).** Now `WHERE resolved IS NOT NULL AND source = 'expiry_memory_live'` — the base-rate surface (feeds the compiler's `regime_conditional_note` AND the Marketview expiry-memory panel) is live-cohort-only; the gamma-only 65-row seed (all RANGE/ALIGNED by construction) no longer blends into the four-lens note. View currently returns 1 forward row (ACCUMULATION/WEEKLY, n=1).

**KEY STRUCTURAL FINDING — the equity daily-breadth write path is TWO decoupled chains (do not conflate):**
- `ingest_equity_eod_local.py` — reads Dhan `/v2/charts/historical`, writes **`equity_eod`** (raw per-ticker OHLC candles). Cursored 50/run via `breadth_ingest_state`. Reads `DHAN_API_TOKEN` once at module load (L18 global) — a mid-run token rotation strands the sweep (TD-S66-NEW-1). Frontier stuck at 07-06 despite the API serving 07-08 (TD-S66-NEW-5).
- **`breadth_indicators_daily`** (per-ticker DMA10/20/40 + prev_close + above-flags) is written by a SEPARATE, currently-unidentified builder that has been dead since 06-04 (TD-S66-NEW-4). Re-running the EOD candle sweep does NOT rebuild this table. ~1,211/1,383 tickers stranded at 06-04.
- `build_wcb_snapshot_local.py` — CONSUMER: `fetch_daily_breadth_rows` selects `breadth_indicators_daily` by ticker; `build_daily_map` keeps each ticker's max-`trade_date` row with NO recency floor (TD-S66-NEW-2, serves 34-day-old DMAs as current + false 98.3% coverage); reads `latest_market_breadth_intraday`; writes `weighted_constituent_breadth_snapshots`. Feeds ENH-116 Lens 2.
- The tick-derived A/D breadth chain (`ws_feed_zerodha.py` → `market_ticks` → `ingest_breadth_from_ticks.py` → `market_breadth_intraday`) is a THIRD, independent lineage and was LIVE this session (89% declining on the SENSEX expiry day).

Cross-refs: tech_debt TD-S66-NEW-1..5 + TD-S65-NEW-1 (CLOSED); Enhancement Register ENH-116 S66 note; merdian_reference.json v45 S66 change_log; Deployment Topology §S66; CLAUDE.md v1.43.

## S67 (2026-07-10) — breadth/DMA freeze RESOLVED; the S66 write-path finding CORRECTED

**The S66 "two decoupled chains / separate unidentified builder / frontier-stuck" framing above (§S66) was materially WRONG on three points. Corrected here; the §S66 text is retained per no-crunch as the diagnostic record.**

1. **The DMA writer is `build_breadth_indicators_daily_local.py`, not "unidentified" and not an independent orphan.** It upserts `breadth_indicators_daily` (on_conflict=universe_id,ticker,trade_date), computing each ticker's DMA10/20/40 from ~120 days of `equity_eod` closes. Earlier greps missed it only because the table-name string and the word "upsert" never share a line. It is **invoked by `run_equity_eod_until_done.py`** as `DAILY_REBUILD_SCRIPT` (gated behind `ingest_rc==0`), and it reads `equity_eod` from Supabase with **no Dhan token** (so it was never a token-strand victim). (Corrects L204 + §S66 bullet 2 + TD-S66-NEW-4.)

2. **The freeze was NOT caused by "decoupling."** It IS true that re-running the *candle* ingest alone doesn't rebuild DMAs — but the builder runs in the *same loop* as the ingest. The real cause: **Local was retired at AWS migration (~Jun 7; all 22 MERIDIAN Local scheduled tasks correctly Disabled per ADR-006 — do NOT re-enable).** The canonical `40 10 * * 1-5 run_equity_eod_until_done.py >> logs/eod.log` AWS cron existed all along and the cron daemon fires (sentinel-tested: `cron-alive` landed within the minute) — but every scheduled run **self-aborted at lap 1**: on a cold day the cursored ingest (50 tickers/lap) hadn't filled `equity_eod` to the builder's 95%-of-universe gate, the builder raised `RuntimeError`→rc=1, and `run_equity_eod_until_done.py` **L182 broke the whole loop on that rc**, truncating the sweep before the cursor drained. `logs/eod.log` last-written Jul 7 12:38 (last manual completion). Table sat frozen at 06-04 (the last date that ever cleared 95% before the loop began self-aborting).

3. **`equity_eod.trade_date` exists** (`date` type, confirmed via `information_schema`) — the S66 "hallucinated column" halt was itself the error. And **TD-S66-NEW-5 "frontier stuck" was not a bug**: 07-07 was simply unfilled (climbed 28%→94% as this session's sweep laps + an unattended writer filled it); the 95% gate correctly held DMAs at the last complete date. Dhan 1–3 day EOD publish lag + no-sweep-since-Jun-7.

**Fixes shipped (commit `f5b9afd`, all Canon-v3 with `_PRE_S67` backups):**
- `run_equity_eod_until_done.py` L182-188 — builder rc!=0 now **non-fatal** (log + continue); only ingest failure / cursor==0 end the loop. The builder succeeds idempotently on the lap the day crosses 95%. **Verified: 14-lap sweep cursor 700→0, DMAs rebuilt 06-04→07-06 at 1,355 rows / 97.83%.**
- `build_wcb_snapshot_local.py` `build_daily_map` — 3-trading-day recency floor (`RECENCY_FLOOR_TRADING_DAYS` + `_weekdays_back()`); stale-DMA tickers → `missing_daily` (TD-S66-NEW-2).
- `check_eod_coverage_freshness.py` — denominator = `_active_universe_count()` (live `dhan_scrip_map` = **1,385 active**, NOT the ~1,159 window-peak); window-peak → sanity cross-check; min-coverage 95→92 (true ceiling **97.83%**, ~28 DH-905 dead ids + 2 no-history) (TD-S66-NEW-3). Live run RESULT OK exit 0.
- `ingest_equity_eod_local.py` — token read-at-use (`_current_dhan_token()` re-loads `.env` per fetch, L113); verified live RELIANCE auth 200 (TD-S66-NEW-1).

**Corrected universe figures:** active equity universe = **1,385** (dhan_scrip_map is_active + dhan_security_id not null), NOT ~1,159 (which was the guard's trailing-window peak, ~200 low). True EOD coverage ceiling = **97.83%**, structural (DH-905 dead tail), not a shortfall.

**Corrected write-path model (supersedes §S66's "two decoupled chains"):** `run_equity_eod_until_done.py` is the EOD **chain runner** — it loops ingest (`ingest_equity_eod_local.py` → `equity_eod`) → build (`build_breadth_indicators_daily_local.py` → `breadth_indicators_daily`) → coverage (`coverage_check.py`), cursored, until the universe is drained. The builder gates on 95% of `equity_eod` per date; the consumer `build_wcb_snapshot_local.py` reads `breadth_indicators_daily` for Lens-2. All three now run daily under the `40 10` AWS cron (which the S67 loop-fix made able to complete). The tick-derived A/D breadth chain (§S66 bullet 3) remains a separate, independent lineage — that part of §S66 stands.

TD-S66-NEW-1/2/3/4 CLOSED, NEW-5 reframed. No new ADR (bug-fixes/hardening — Rule 10 excludes bug fixes; breadth root-cause is a scheduler gap, operational). Cross-refs: tech_debt TD-S66-NEW-1..5 (updated); merdian_reference.json v46 S67 change_log; Deployment Topology §S67; CLAUDE.md v1.44. **Carry to S68:** track the `40 10` cron in a repo file (canonical crontab source); trace the unidentified AWS `equity_eod` writer; credential durability (PAT expiry / SSH deploy key).


---

## §S68 (2026-07-12) — update log

**Schema — `market_environment_snapshots` gains two columns (ENH-116 Objective 1):**

| Column | Type | Purpose | Commit |
|---|---|---|---|
| `front_expiry` | `date` | **Clock-2 cycle-position anchor.** Front expiry as of that settled session. The view derives DTE, cycle-progress AND rollover boundaries from the stored series — the raw date is strictly richer than a derived `dte` scalar. Per-symbol (NIFTY and SENSEX carry different expiries). | `ddd7077` |
| `eod_spot` | `numeric` | **Settled price anchor.** The three-clock panel plots over price; the table previously had no price column, forcing a client-side join + intraday→daily collapse. Value was already in hand at row-assembly. | `403cf4f` |

Table is now **26 columns**. No new grant needed — `GRANT SELECT` is table-level, so the anon/frontend read covers new columns automatically.

**Writers — `compile_market_environment_local.py` (fetch-window correctness fix, `177aa3a`):**

`fetch_gamma_daily` / `fetch_breadth_daily` / `fetch_wcb_daily` were **`gte`-only** — an open-ended forward window `[as_of−30d, ∞)`. Harmless on the nightly `0 16` cron (as_of = today → the newest row IS today's), **silently wrong on any `--as-of` backfill**, where `gamma_daily[-1]` resolved to the latest bar in the *table* rather than the as-of bar — stamping current values onto historical rows. Now bounded: `main()` sets module-level `UNTIL_ISO` (as_of IST end-of-day → UTC) and all three fetchers are wrapped in `_ts_window()`, which appends `("ts", f"lte.{UNTIL_ISO}")`. `fetch_participant_nse()` already bound both ends and was never affected — which is exactly how the bug was diagnosed (it was the only column that varied across a contaminated backfill).

> **General rule (now in CLAUDE.md):** a time-range fetcher must bind BOTH ends. A `gte`-only PostgREST filter is an open-ended window.

**Gate — `core/trading_calendar_gate.py` (ADR-020, `f8e287b`):**

`is_trading_day()` no longer returns `True` on a missing `trading_calendar` row. Missing-row resolution now routes through the **V18E rule engine** `trading_calendar.get_session_config_for_date()` via a new `_resolve_absent_day()` helper (lazy import, exception-wrapped):

| Input | Old behaviour | New behaviour |
|---|---|---|
| Row present | authoritative | **unchanged** — authoritative |
| **No row**, weekend | `True` (allow) ❌ | **`False`** (closed) ✅ |
| **No row**, NSE holiday | `True` (allow) ❌ | **`False`** (closed) ✅ |
| **No row**, Muhurat special session | `True` | **`True`** — a real weekend session is never blocked |
| **No row**, normal weekday | `True` | `True` |
| Rule engine unavailable (json missing / import fails) | n/a | **`True`** — fail-open contract preserved |
| HTTP non-200 / no creds / exception | `True` | `True` — unchanged |

**Why:** the gate and `seed_trading_calendar.py` held opposite contracts for what an absent row means — the seeder omits closed days *because* it reads absence as closed; the gate read absence as open. Every unseeded weekend and every NSE holiday therefore read as a trading day for **~6 live consumers** (`run_merdian_shadow_runner_aws.py`, `ingest_participant_positioning.py`, `accrue_expiry_outcomes.py`, `relate_ambient_to_open_local.py`, `compile_market_environment_local.py`, + `assert_trading_day_or_exit()` callers) since S60. See **ADR-020**.

**Registers — new tracked file:** `docs/registers/aws_crontab.txt` (`d3b02bb`) — the live AWS crontab, captured and committed. Previously the `40 10` EOD chain existed **only** in live `crontab -l`; the documented snapshot convention wrote to untracked `logs/`. Restore = `crontab docs/registers/aws_crontab.txt`. `SHELL=/bin/bash` must remain line 1 (S53 root cause). Required a `.gitignore` negation (`!docs/registers/aws_crontab.txt`) — line 44's `*.txt` was silently swallowing it.

**`equity_eod` writer inventory — CONFIRMED SINGLE (S67 “untraced writer” closed).** Exactly one writer (`ingest_equity_eod_local.py`), invoked by exactly one caller (`run_equity_eod_until_done.py`), scheduled at exactly one slot (`40 10 * * 1-5`). `systemctl list-timers` shows no systemd timer touches it (the three units are `merdian-wsfeed-start/stop` — ADR-018 D1 breadth lineage — plus certbot). The S67 off-slot writes were manual sweeps.

**Frontend — `meridian-connect` `src/components/AmbientTrajectory.tsx` (NEW).** Three stacked lanes (price / Clock-2 cycle / Clock-1 regime) sharing one x-axis with cycle dividers spanning all lanes; per-lane autoscaling; MONTH/CYCLE/WEEK timeframe switcher where each view promotes one clock. Reads `market_environment_snapshots` (settled series) + `gamma_metrics` (live Clock-3). Home is now: verdict → trajectory hero → drill-down.

*System Map updated Session 68, 2026-07-12 (§S68 — `market_environment_snapshots` +`front_expiry` +`eod_spot`; ambient compiler fetch-window bounded at as_of; `core/trading_calendar_gate.py` resolves missing rows via the V18E rule engine per ADR-020; `docs/registers/aws_crontab.txt` tracked; `equity_eod` single-writer confirmed; `AmbientTrajectory.tsx` shipped). Commits `d3b02bb`, `ddd7077`, `f8e287b`, `403cf4f`, `177aa3a`. Cross-refs: ADR-020, ENH-116 (Objective 1 COMPLETE), tech_debt §S68 footer, CLAUDE.md v1.45.*

---

## §S69 (2026-08-12/13) — update log

Incident session. Two source-level fixes shipped; five failures root-caused, three carried. Written at the **S70** doc-close from `docs/session_notes/S69_incident_carryforward.md`.

### Views — `v_gex_strike_pin_zone` / `v_gex_strike_accel_zone` rewritten, scoped to the latest run (ADR-021)

| Field | Value |
|---|---|
| **Migration** | `sql/2026-08-13_s69_gex_pin_accel_latest_run_scope.sql` — applied to Supabase mid-session 2026-08-13, **committed at session close (`4326f25`)** |
| **Original** | ENH-81, 2026-05-25 (S37). `strike_step` → `peak`/`trough` → recursive `walk` over **all** of `gex_strike_snapshots` |
| **Change** | Two leading CTEs: `latest_run` (`SELECT DISTINCT ON (symbol) symbol, ts, run_id … ORDER BY symbol, ts DESC`) and `scoped` (inner join of `gex_strike_snapshots` to `latest_run` on `symbol` + `ts`). Every downstream CTE reads `scoped`. |
| **Index added** | `ix_gex_strike_snap_sym_ts ON gex_strike_snapshots (symbol, ts DESC)` |
| **Working set** | 1,060,000+ rows (250+ sessions) → **~80 strikes per symbol** |
| **Output contract** | **Byte-identical for the latest snapshot** — the only thing the views stop producing is pin/accel for historical snapshots nobody reads |
| **Was** | `57014` statement timeout (>8s PostgREST ceiling) → `fetch_positioning_landscape()` failed → pin/accel silently absent from the Pine overlay |
| **Now** | returns immediately. NIFTY PIN 24,450–24,700 · ACCEL 24,200–24,350 · SENSEX PIN 78,100–78,700 · ACCEL 77,400–77,800 |

**Caveat that must not be rediscovered by surprise:** these views now encode "newest per symbol" invisibly in their output. Historical pin/accel study is no longer possible by selecting a past `ts` out of the live view — it needs a parameterised function or a separate `_hist` view. The `latest_run` CTE keys on `(symbol, ts)`, not a global max, so an asymmetric writer (NIFTY written, SENSEX lagging) still serves each symbol its own newest snapshot rather than blanking the lagging one.

**Debt that survived the rewrite unchanged — TD-S37-01 (still OPEN):** `τ_pin` / `τ_accel` remain **hardcoded `0.3`** inside the recursive walk. The ENH-83 lookup `get_parameter_num('pin.tau.'||symbol)` is *selected into the output* but not *used by the walk*; the closure patch `patch_s39_enh83_view_tau_rewrite.py` has still never run. This migration deliberately did not fold it in — one change per migration.

### `gex_strike_snapshots` — table state

| Field | Value |
|---|---|
| **Row count (2026-08-13)** | **~1.06M** across 250+ sessions (was 44,953 at S39) |
| **Growth** | every 5-minute cycle, both symbols, ~80 strikes each — unbounded, no retention policy |
| **New index** | `ix_gex_strike_snap_sym_ts (symbol, ts DESC)` |
| **Note** | This table plus rolling `market_ticks` is the principal consumer of the 7.6 GB EC2 root volume (TD-S69-NEW-1). Retention is filed as independent debt, **not** as the ADR-021 fix — the historical series is a research asset ADR-015 exists to preserve. |

### `generate_pine_overlay.py` — positioning boxes re-anchored to time (Local)

| Field | Value |
|---|---|
| **Patch** | `patch_s69_pine_positioning_time_anchor.py` — Canon-v3, `_PRE_S69` backup, 4/4 `count==1`, `ast.parse` clean, idempotent. Applied on **Local**; **deliberately NOT committed and not deployed to the box** — committing it would commit the unreconciled Local↔box divergence below. The regenerated `merdian_ict_htf_zones.pine` is likewise held as a Local working copy. |
| **Was** | pin/accel `box.new` / `label.new` used `bar_index - 30` / `bar_index + 50` / `bar_index + 90` — bar-**count** offsets, i.e. N × timeframe-minutes of chart space |
| **Symptom** | on-screen at 15m (~12h of future space); ~50h off the right edge at 1h → boxes and labels rendered off-canvas → the operator's "empty left pane" on the 1h TV pane |
| **Now** | four render lines use `xloc=xloc.bar_time` with millisecond offsets `time - 172800000` / `time + 259200000` / `time + 432000000` (−2d / +3d / +5d), which are timeframe-independent. `extend=extend.right` unchanged. |
| **Verification** | fixture-tested; **live 1h TV pane re-render not yet confirmed by the operator at capture time** |

**Canonical Pine-generation host is now ambiguous and must be resolved (TD-S69-NEW-4).** Local runs the current generator and emits **106–110 zones (honest)**; the box runs an **older** generator and emits **139 zones**, the extra count coming from stale M5 zones merged in — i.e. the box's output *masks* the M5 freeze rather than exposing it. Until Local↔box is reconciled, the two hosts do not produce the same overlay.

### `fetch_intraday_zones` / `fetch_positioning_landscape` — asymmetric hardening

S69 added a recency floor to `fetch_intraday_zones` (drops stale M5 zones — this is what made the Local generator's 106–110 count honest). The **same floor was not added to `fetch_positioning_landscape`**. With the views now fast this is latent, but if the GEX writer ever stalls, the generator will emit stale pin/accel *quickly and silently* instead of failing loud — the exact failure ADR-021's speed fix could otherwise create. Filed **TD-S69-NEW-3**; ADR-018 D2 applies.

### `ict_zones` — frozen, writer healthy

| Field | Value |
|---|---|
| **Newest ACTIVE `trade_date`** | **2026-06-02** (53 trading days stale at capture) |
| **Writer** | `detect_ict_patterns_runner.py`, last modified 2026-05-17 |
| **Scheduler** | Local Windows Task `MERDIAN_ICT_EOD`, Mon–Fri 15:35 IST → `merdian_eod_ict.bat` |
| **Task state** | `State: Ready`, `LastTaskResult: 0`, `LastRunTime: 2026-08-13 17:13` — **runs and succeeds, writes nothing** |
| **Root cause (near-certain)** | `OB_MIN_MOVE_PCT = 0.40%` is empirically unreachable — 30-session maxima NIFTY **0.366%** / SENSEX **0.369%**. Zero order blocks qualify on any run; 06-02 was the last day a move exceeded 0.40%. ADR-016 recalibration, candidate **0.25%**, bound by ADR-009 discipline (SQL to `docs/research/` first — the change invalidates the WR cohort behind every `WR 84%` / `WR 92%` label). |
| **Second, stacked defect** | the 15:35 slot now fires **inside** the CAS auction / extended-derivatives window (ADR-022). Recalibrating the threshold without re-timing the job would have produced confidently wrong zones off auction-contaminated bars. |
| **Orchestration gap** | the detector is an **AWS orphan** — it has only ever run on Local Windows Task Scheduler, is not in the AWS crontab, and has no runner log on EC2 (ADR-019 disposition context). A subsystem that depends on the operator's desktop being powered on at 15:35 is fragile. **TD-S69-NEW-5.** |

### `build_ict_htf_zones.py` — daily detector now sweeps the full 60-session lookback (`a4bdb4c`, S69-C1)

| Field | Value |
|---|---|
| **Commit** | `a4bdb4c` — committed as its own logical change |
| **Was** | `detect_daily_zones()` evaluated **exactly one prior session**. `DAILY_LOOKBACK = 60` was defined at module level and **never referenced anywhere**. The daily OB/FVG layer could therefore never accumulate: the weekly detector (`detect_weekly_zones()`) walks 52 weeks and holds ~19 live zones; the daily held **1**. |
| **Now** | New `detect_daily_zones_history(daily_ohlcv, symbol, target_date, lookback=DAILY_LOOKBACK)` emits **OB/FVG only** across the full 60-session window. Expected zone count moves from ~1 to roughly 45–52 per symbol. |
| **Deliberately excluded — PDH/PDL** | PDH/PDL remain the single-prior-day emission from `detect_daily_zones()`. Looping them across 60 sessions would produce ~120 unfiltered levels per symbol and **silently reverse the S59 single-emission fix** (TD-S59-NEW-3). This exclusion is the load-bearing part of the change. |
| **Detection rule** | **Identical** to `detect_daily_zones()` — same `OB_MIN_MOVE_PCT` body test, same (non-standard-ICT, S2.a) prior-bar-as-OB definition, same `FVG_D_MIN_PCT`, same 3-bar convention, `valid_to=None` per ADR-005/TD-079. **Only the session count changes**, which is what preserves the Exp-15 cohort behind every `WR_BY_PATTERN` label (ADR-009 cohort-translation). |
| **Write path** | Dedup on the upsert conflict key **before** batching, per TD-070 v2 / Postgres `21000`. |
| **Why it matters beyond the count** | This is a **second, independent cause** of thin daily intraday structure, distinct from the M5 detector freeze below. Most of S69 attributed thin structure entirely to M5 staleness; the lookback bug was contributing in parallel. Two causes, one symptom. |
| **Rule 10 ruling** | **NO ADR.** A constant defined and never referenced is a bug, and Doc Protocol v4 Rule 10 excludes bug fixes. Borderline only because the change is signal-affecting — and it is held out of ADR territory precisely by the two bounding decisions above (PDH/PDL excluded, detection rule untouched). |
| **Verification still open** | Confirm on the next build that the daily layer actually accumulates to the expected ~45–52 zones/symbol and that the TD-070 dedup path fires cleanly. **TD-S69-NEW-8.** |

### New tracked file — `docs/runbooks/reading_the_ambient_trajectory_dashboard.md` (`4326f25`)

Operator-facing guide to reading the ENH-116 ambient trajectory panel (the three-clock hero shipped S68). Committed alongside the S69 capture.

### `eod_health_check.py` — coverage gap (TD-S69-NEW-2)

Returned **`[OK]` on 2026-08-12** while pin/accel views, the M5 detector, and the GEX read path were all broken, because it asserts on none of them. Its own disclaimer already says a green DB does not vouch for the Marketview render. Required assertions: freshness on `ict_zones`, freshness on `gex_strike_snapshots`, and **non-empty return** from `v_gex_strike_pin_zone` and `v_gex_strike_accel_zone`. Had these existed, the pin/accel timeout would have alerted weeks before it was found by looking at TradingView.

*System Map updated Session 69, 2026-08-12/13 (§S69 — `v_gex_strike_pin_zone`/`v_gex_strike_accel_zone` scoped to `latest_run` per ADR-021 + index `ix_gex_strike_snap_sym_ts`, committed `4326f25`; `gex_strike_snapshots` at ~1.06M rows with no retention policy; **`build_ict_htf_zones.py` daily detector now sweeps the full 60-session `DAILY_LOOKBACK` via `detect_daily_zones_history()`, `a4bdb4c`** — OB/FVG only, PDH/PDL deliberately excluded; `generate_pine_overlay.py` positioning boxes re-anchored `bar_index`→`xloc.bar_time` on Local and deliberately held uncommitted; Local↔box generator divergence 106–110 vs 139 zones recorded; `ict_zones` frozen at 06-02 with a healthy writer, root cause `OB_MIN_MOVE_PCT` unreachable + a stacked CAS timing defect per ADR-022; `eod_health_check.py` coverage gap; new runbook `docs/runbooks/reading_the_ambient_trajectory_dashboard.md`). Written at the S70 doc-close from the S69 interim capture v2. HEAD `4326f25`, Local == origin == EC2. Previous: Session 68, 2026-07-12 (§S68).*

---

## §S71 — Session 71 script and schedule changes (2026-08-22→29)

### S71.A — Scripts modified

| Script | Change | Commit |
|---|---|---|
| `capture_cas_close.py` | Guard 3 `close != open` → **flat-bar provisional marking** (`raw.flat_bar_provisional`); bar-slot assertion widened to the set `{15:29, 15:34}`; **storage normalised to the canonical `CAS_CLOSE_BAR` slot** whatever known-good slot the vendor returns, with the true slot preserved as `raw.bar_slot_ist`. | `382ac34`, `79a04d4` |
| `backfill_cas_close_from_daily.py` | `capture_ts` derived **per row** from `bar_ist` instead of once per batch (was colliding 14 rows on `(symbol, ts, source_table)` with 23505). | `382ac34` |
| `compute_volatility_metrics_local.py` | `load_vix_history_rows()` — source-selection observability: resolved source, per-candidate probe including swallowed exception type, raw/usable counts, date range, age, 7-day staleness WARN, PostgREST page-cap WARN. **Behaviour unchanged.** | `9f1e41c` |

### S71.B — ADR-022 D1 job-by-job verdicts (the audit, not just the outcome)

| # | Job | Window before | Verdict |
|---|---|---|---|
| 1 | `capture_spot_1m_v2.py` | `*/1 03–09` | **Not extended.** Index frozen 15:15–15:28 and the script's own guard is at 15:15; extension only manufactures `SKIPPED_NO_INPUT`. 15:29 is owned by `capture_cas_close.py`. |
| 2 | `capture_market_spot_snapshot_local.py` | `38 3` | **Not a window job** — single pre-open fire. Separately moved to `41 3` for the 2026-09-07 restructure. |
| 3 | `capture_index_futures_snapshot_local.py` ×2 | `*/5 04–09` | **Extended.** Highest value of the set: futures keep trading while spot is frozen, so basis in 15:15–15:40 was entirely unobserved. |
| 4 | `run_ingest.sh` (intraday ×2) | `*/5 04–09` | **Extended.** Options trade through the auction against a pinned underlying. |
| 5 | `run_ingest.sh` (hour 03 ×2) | `0,5,…55 03` | **Not extended.** Pre-open only. |
| 6 | `build_wcb_snapshot_local.py` | `*/5 03–09` | **Not extended yet.** Chain consumer — inherits #4's semantics; revisit after a week of the new window. |
| 7 | `ingest_breadth_from_ticks.py` | `*/1 03–09` | **Extended** (`0-10 10`). Caveat: Category-I constituents stop continuous trading at 15:15 while others run on, so the breadth basket's composition changes mid-window and the series is not stationary across 15:15. |
| 8 | `run_merdian_shadow_runner_aws.py` | `*/5 03–09` | **Not extended.** Its compute contracts were written against different window semantics. |

A blanket `09` → `10` would have polled to 16:25 IST and collided with the detectors at `10:20`/`10:22` and `capture_cas_close.py` at `10:50`.

**Write-path window marker: proposed, then rejected.** `ingest_option_chain_local.py:223` stores `"raw": option_raw` — the vendor payload verbatim. The CAS window is a pure function of `ts`, which every row already carries. **The 15:15–15:40 discontinuity is a read-path concern**, scoped in derived views on `ts` per the ADR-021 pattern.

### S71.C — Scripts with NO scheduled invoker (third instance this session)

| Script | State | Consequence observed |
|---|---|---|
| `generate_pine_overlay.py` | No cron entry since the S70 migration dropped the third line of `merdian_eod_ict.bat`. | EC2 artefact stale at 2026-08-18 / 104 zones while Local regenerated 106 with same-morning positioning. TD-S71-NEW-7. |
| `reload_dhan_scripmaster.py` / `_from_csv.py` | Neither in any crontab; reloaded by hand. | `dhan_scripmaster` expired at the 2026-08-27 roll → **four symbol-sessions of `index_futures_snapshots` lost**. TD-S71-NEW-14. Cron added `30 01 1,15 * *`. |
| `capture_premarket_0908.py` | Orphan wrapper; cron calls its target directly. | Filename encodes an instant retired 2026-09-07. TD-S71-NEW-8. |

**All three produced a plausible empty or stale result rather than an error.** Standing reconciliation required: every production script at repo root against the crontab.

### S71.D — `index_futures_snapshots` data loss, per symbol

| Session | NIFTY | SENSEX | Total |
|---|---|---|---|
| 2026-08-24 | 151 | 151 | 302 |
| 2026-08-25 | 151 | 151 | 302 |
| 2026-08-26 | **0** | 151 | 151 |
| 2026-08-27 | **0** | 151 | 151 |
| 2026-08-28 | **0** | **0** | **0** |

Each symbol dropped out the session after **its own** contract expired (NIFTY 2026-08-25, SENSEX 2026-08-27). **Permanent loss: NIFTY 08-26/27/28 and SENSEX 08-28** — the script captures a live LTP with no historical equivalent, `hist_future_bars_1m` has nothing since 08-25, and the August `SECURITY_ID`s were replaced by the reload swap. `basis_context_snapshots` and every ENH-07 derivative carry a NIFTY gap across those three sessions.

`eod_health_check.py` reported `[ OK ] 151 rows` on 08-26 and 08-27 — PRIMARY INGESTION counts total rows and checks a first→last range, which one symbol alone satisfies. TD-S71-NEW-15.

**Also noted:** `capture_index_futures_snapshot_local.py` **ignores its symbol argument** — invoked with `NIFTY` it resolves and writes both. The paired crontab lines duplicate every call; the pair should collapse to one.

---

## §S70 (2026-08-22) — update log

Doc-close of S69 plus an ingestion-integrity sweep. Three new scripts, one patched, one register-grade correction.

### NEW — `capture_cas_close.py` (`75de1bb`)

| Field | Value |
|---|---|
| **Purpose** | Capture the CAS settled close, which `capture_spot_1m_v2.py` structurally cannot reach. ADR-022 D2. |
| **Schedule** | AWS crontab `50 10 * * 1-5` UTC = **16:20 IST** |
| **Reads** | Dhan `/v2/charts/intraday`, wide window **15:25–15:35 IST**. Wide on purpose: single-minute requests inside the auction return an empty array. Takes the **last** bar. |
| **Writes** | `hist_spot_bars_1m` (upsert on `instrument_id,bar_ts`) + `market_spot_snapshots` |
| **Guards** | (1) holiday gate; (2) **bar-timestamp assertion** — the bar must be stamped 15:29 or it refuses, rather than writing a bar of unknown provenance; (3) settled-vs-frozen — **over-fitted, see TD-S70-NEW-2**. |
| **Flags** | `--date YYYY-MM-DD` backfill · `--dry-run` |

**The empirical basis, probed on two sessions (08-20 and 08-21, both symbols):**

```
15:06-15:14   real varying OHLC, volume 1.2-3.0M        <- continuous trading
15:15-15:28   O=H=L=C frozen, volume = the 15:14 bar's  <- index frozen, constituents in auction
15:29         open = frozen value, close = SETTLED      <- the settled close lands here
```

08-20 NIFTY `24211.60 → 24231.85`; 08-21 NIFTY `24234.75 → 24252.00`, SENSEX `77522.47 → 77540.83`.

**Why the index freezes rather than auctions:** CAS applies to Category-I *stocks*. NIFTY and SENSEX are not auctioned — they are **computed** from constituents. While those constituents are in the auction the index has no continuous input and repeats its last value; when the equilibrium prices publish, the index recomputes.

### NEW — `backfill_cas_close_from_daily.py` (`bfd7113`)

| Field | Value |
|---|---|
| **Purpose** | Reconcile CAS closes against Dhan's **daily** endpoint, the authority. Backfill and weekly recon. |
| **Reads** | Dhan `/v2/charts/historical` (daily) + existing 15:29 bars from `hist_spot_bars_1m` |
| **Classification** | **MATCH** (agrees, no write) · **MISSING** (upsert) · **MISMATCH** (**never auto-corrected**) |
| **Why MISMATCH is not corrected** | A disagreement means one of two sources is wrong. Overwriting one with the other destroys the evidence needed to determine which. Reported, left alone, decided deliberately. |
| **Row shape** | O/H/L set equal to close — this row is the **closing print**, not a range bar; the session's real intraday range lives in the 09:15–15:14 bars. |
| **Provenance** | `source_script=backfill_cas_close_from_daily`, `cas_source=daily_endpoint`, `synthesised=true` in `market_spot_snapshots.raw` — a backfilled close stays distinguishable from a live capture permanently. |
| **Usage** | `--from YYYY-MM-DD --to YYYY-MM-DD [--dry-run]` |

**Authority established, not assumed:** all 18 independently-captured intraday 15:29 bars were cross-checked against the daily endpoint — **18/18 exact match, 0 mismatches**. The daily endpoint is authoritative for backfill; it is **not** usable same-day (verified 2026-08-21 18:32 IST, still returning only 08-20), which is why the intraday 15:29 path exists at all.

### PATCHED — `capture_spot_1m_v2.py` (`75de1bb`, `patch_s70_cas_window_guard.py`, `_PRE_S70` backup)

Two edits, 19,273B → 19,876B, `ast.parse` clean, idempotency marker `# S70-CAS-WINDOW-GUARD`.

1. **`MARKET_CLOSE_GUARD` 15:30 → 15:15.** Stops 14 futile API calls and 14 log rows per session.
2. **`NO_DATA` → `SKIPPED_NO_INPUT`.** `NO_DATA` is **not in `chk_exit_reason_valid`**, so the row was rejected and every benign auction-window skip was recorded as **CRASH**. A **TD-083 residual** — S29 fixed the `OUTSIDE_MARKET_HOURS` sibling and missed this one.

**Note the failure was never in the fetch logic.** `is_filler_bar()` requires `volume == 0` **and** flat; the auction plateau carries the 15:14 bar's volume, so it was never classified as filler. The bars simply came back as an empty array.

### `hist_spot_bars_1m` — series corrected 2026-08-03 → 2026-08-21

Every session in that range now ends at `09:59:00` UTC (15:29 IST) on a verified settled close. Bar counts ~721 (both symbols) where they were ~720 truncated at 15:14; 2026-08-17 remains short at 650 (TD-S70-NEW-9) but now closes correctly.

14 sessions were repaired via the daily endpoint after `capture_cas_close.py`'s Guard 3 rejected them (TD-S70-NEW-2): 08-03/04/05 both symbols (last bar at **15:34**, not 15:29 — the exchange window differed in the first CAS week), plus eight flat-but-settled bars.

### `ict_htf_zones` — rebuilt on the corrected series, 166 zones

First correct ICT levels since `ict_zones` froze on 2026-06-02.

| Symbol | Weekly | Daily | ACTIVE |
|---|---|---|---|
| NIFTY | 42 (38 OB/FVG + 4 PDH/PDL) | 40 (38 OB/FVG + 2 PDH/PDL) | 10 |
| SENSEX | 43 (39 OB/FVG + 4 PDH/PDL) | 41 (39 OB/FVG + 2 PDH/PDL) | 10 |

**`DAILY_LOOKBACK` verified (TD-S69-NEW-8 CLOSED):** `D history sweep: 37/38 OB/FVG candidates across 60-session lookback`, PDH/PDL held at 2 per symbol, no `21000`, all four pattern types firing on D.

**Consequence:** 38 daily OB/FVG per symbol clear `OB_MIN_MOVE_PCT = 0.40%`, which independently refutes the "0.40% is empirically unreachable" claim. Withdrawn, TD-S70-NEW-8.

### `india_vix_history` / `india_vix_daily` / `vix_percentile_reference` — the VIX reference chain

| Table | Rows | Newest | Writer |
|---|---|---|---|
| `india_vix_daily` | **0** | — | none |
| `india_vix_history` | 1,782 | **2026-03-11** | **none — loaded once, abandoned** |
| `vix_percentile_reference` | **0** | — | none |

`load_vix_history_rows()` tries all three, swallows exceptions, keeps the longest, and **logs nothing**. Column is `vix_value` (not `vix_close`); `extract_history_vix()` tries eight name variants. Live VIX is correct throughout — `fetch_india_vix()` scrapes NSE `allIndices` per cycle — so only `vix_percentile` and its derived regimes are affected, and `prefer(vix_regime, vix_context_regime)` means the percentile-derived regime is **unreachable on the gating path**. TD-S70-NEW-4 / TD-S70-NEW-5.

### `detect_ict_patterns_runner.py` — now AWS-resident

Migrated off Windows Task Scheduler (see Deployment Topology §S70). Four clean AWS runs 08-19/08-20 both symbols: ~360 bars → ~72 M5 bars, `1H zones: 2 written`, Kelly lots computed. **M5 still writes zero patterns and the cause is now unexplained** — the threshold theory was withdrawn (TD-S70-NEW-8), and the `No new patterns detected` emit site has not been read to determine whether it is dedup-aware.

*System Map updated Session 70, 2026-08-22 (§S70 — `capture_cas_close.py` NEW + `backfill_cas_close_from_daily.py` NEW + `capture_spot_1m_v2.py` CAS window guard and the `NO_DATA` exit-reason correction; `hist_spot_bars_1m` corrected 08-03→08-21 with the settled close verified 18/18 against the daily endpoint; `ict_htf_zones` rebuilt to 166 zones with `DAILY_LOOKBACK` verified and the `OB_MIN_MOVE_PCT`-unreachable claim withdrawn; the VIX reference chain documented as writerless since 2026-03-11; the M5 detector recorded as AWS-resident with its silence unexplained). HEAD `bfd7113`, Local == origin == EC2. Previous: Session 69, 2026-08-12/13 (§S69).*

## §S72 — Session 72 script, view and schedule changes (2026-09-05)

### S72.A — Derived views replaced in production

| View | Change | Verification |
|---|---|---|
| `v_gex_strike_pin_zone` | τ resolved **once** in the `peak` CTE via `COALESCE(get_parameter_num('pin.tau.'||symbol), 0.3)` and carried through the recursive walk as a column; `tau_used` selects the carried column. `latest_run` `DISTINCT ON` replaced with `VALUES ('NIFTY'),('SENSEX') CROSS JOIN LATERAL (… ORDER BY ts DESC LIMIT 1)`. | Symmetric `EXCEPT ALL` vs pre-change snapshot: **zero rows**. τ liveness proven in a rolled-back transaction (0.30 → 24300–24500/5 strikes; 0.50 → 24300–**24400**/**3**). |
| `v_gex_strike_accel_zone` | Same two corrections, trough-walk mirror. The original recursive term aliased its `CASE` as `int4` rather than `direction` — cosmetic only, since a recursive `UNION ALL` names columns from the non-recursive term and matches positionally. Renamed for symmetry. | Symmetric `EXCEPT ALL`: **zero rows**. Latency gain inferred from structural identity, not separately measured. |

**Measured, pin view:** `489.884 ms → 4.153 ms` (117×) · `36,167 → 215` shared-hit buffers (168×) · run-selection rows `1,317,355 → 2`. SQL at `docs/research/s72_gex_view_fix.sql`. ADR-021 Amendment 1.

### S72.B — Scripts modified

| Script | Change | Commit |
|---|---|---|
| `scripts/eod_health_check.py` | Per-symbol parity on PRIMARY INGESTION, **proportional** (10% floor) not flat-gap — SENSEX chains are legitimately wider, so `\|N−S\| ≤ 4` would false-fire on `option_chain_snapshots` daily. Continuity floors recalibrated from a 45-day census plus a per-table **tail** assertion. `resolve_cron_log()` by mtime. New DERIVED-VIEW INTEGRITY section. 16,157 → 29,475 B / 365 → 610 lines. | `b2c7f4c`, `cd0cfda` |
| `ws_feed_zerodha.py` | `fetch_instruments()` — 4 attempts with exponential backoff, atomic disk cache at `cache/zerodha_instruments_{NFO,NSE}.json`, cache **refused beyond 5 days**. **NFO failure no longer aborts the breadth path.** `MIN_UNIVERSE=100` floor exits `3` rather than reporting Feed live. `Composition:` log line. SIGTERM/SIGINT handler; `stop()` calls `stop_retry`/`close`/`stop`. 17,812 → 28,310 B / 477 → 670 lines. | `866face` |
| `generate_pine_overlay.py` | `SPOT_MAX_AGE_MIN = 1080` (wall-clock) → `SPOT_MAX_AGE_TRADING_DAYS = 2` via `_trading_days_between()`, plus `SPOT_MAX_AGE_MIN_INTRADAY = 240` applied **only on the same calendar day**. 32,191 → 35,841 B / 713 → 778 lines. | `2ce2155`, `89fc57d` |

**`89fc57d` is a correction to `2ce2155` caught on the operator's first run.** Keying the intraday bound on a *zero trading-day count* rather than same-calendar-day meant Fri→Sat (Saturday is not counted, so the count is 0) fell through to the wall-clock branch and reproduced the exact weekend false positive the change existed to remove. The boundary was created by the fix, so it could not have been inherited from the original test set.

### S72.C — `gex_strike_snapshots` as measured

| Property | Value |
|---|---|
| Rows (2026-09-05 03:30 UTC) | **1,409,204** — SENSEX 856,031 · NIFTY 553,173 |
| Growth | ~28k/day. ADR-021 cites ~1.06M. **~92k rows appeared on a Saturday** with every capture cron scoped `* * 1-5` — unexplained, TD-S72-NEW-10 |
| Indexes | **Seven.** `idx_gss_symbol_ts` and `ix_gex_strike_snap_sym_ts` are byte-identical; both redundant against `idx_gss_symbol_ts_strike`. TD-S72-NEW-4 |
| Vacuum | `last_autovacuum = null` and **correct** — append-only, 13,506 dead against 1,317,355 live (1%), never crosses the threshold. Bloat theory raised in-session and refuted |

### S72.D — `breadth_intraday_history` semantics (established, closes a wrong claim)

Carries a `coverage_pct` column, and the downstream table already excludes flagged rows. Exact on every day measured: `history_rows − zero_cov = market_breadth_intraday rows`. 07-31 343−41=302 · 08-17 322−25=297 · 08-12 417−26=391 · 09-03 431−41=390. The steady ~41/day on healthy sessions is the pre-open window before ticks start. **A claim that these were synthetic unflagged rows was filed S1 and withdrawn in the same session** (TD-S72-NEW-13, D.30.6). One residual finding holds: all five failed days appear identically here, so this table **cannot** distinguish a preflight failure from a fail-open loader.

### S72.E — Health-check calibration basis

Floors derived from a 45-day census, recorded so the next recalibration knows the basis rather than re-guessing.

| Table | Observed | Floor | Expected tail (UTC) |
|---|---|---|---|
| `market_spot_snapshots` | 723 | 600 | 10:20 |
| `market_breadth_intraday` | 379 pre-CAS / 390 post-2026-08-24 | **350** (was 60) | 09:55 |
| `option_chain_snapshots` | 68,738 | 50,000 | 10:00 |
| `index_futures_snapshots` | 302 | 250 | 10:20 |

Tails are **per table** because CAS moved breadth and chain to ~10:10 while spot and futures already ran to 10:30 (ADR-022). A single global close cannot express that.

---

*System Map updated Session 72, 2026-09-05 (§S72 — both GEX zone views replaced in production with τ carried through the walk and `latest_run` bounded by a lateral, 489.884 ms → 4.153 ms and 36,167 → 215 buffers, equivalence gate zero rows, ADR-021 Amendment 1; `eod_health_check.py` rewritten closing five TDs with floors calibrated from a 45-day census; `ws_feed_zerodha.py` fail-open instrument loader corrected — an NFO timeout had been aborting the **breadth** load, a separate NSE download, producing a 3-instrument session that reported "Feed live"; `generate_pine_overlay.py` spot floor moved to trading days and then corrected again for the Fri→Sat boundary the fix itself created; `gex_strike_snapshots` at 1,409,204 rows with seven indexes of which two are byte-identical; `breadth_intraday_history` `coverage_pct` semantics established, closing a withdrawn S1 claim). HEAD `4d40ff3`, Local == origin == EC2 verified by `git hash-object` — **not** by byte size, which differs by line count under `core.autocrlf=true` (D.30.4). Previous: Session 71, 2026-08-22→29 (§S71).*

## §S73 — Session 73 agent surface, and four findings the health-check fix surfaced (2026-09-06)

### S73.A — A second working tree on EC2

| Item | Detail |
|---|---|
| `~/meridian-cc` | Sibling clone of `meridian-engine`, created S73 for Claude Code. **Referenced by no crontab line and no systemd unit** — verified against all 53 cron lines and all 20 units in `/etc/systemd/system/`. Production (`~/meridian-engine`) becomes read-only-from-git by construction: it only ever `git pull --ff-only`s. |
| Size | 42 MB against production's 411 MB. `size-pack` 12.87 MiB. The gap is ~275 MB of untracked or gitignored material — chiefly `shadow_runner.log` (TD-S73-NEW-1), `logs/`, `cache/`, rotated `cron.log.*`. |
| Namespace | The clone holds **590 `.py` files at root**, including all nine `build_ict_htf_zones*` and all nineteen `build_ict_primitives*` variants. `.gitignore`'s `*_PRE_S*` stops new backups entering; it does not untrack files committed before it. **Guardrail P-3 applies in the clone exactly as in production.** |
| `.claude/settings.json` | **Untracked.** deny 25 / ask 16 / allow 0, verified live in `/permissions`. The only governance artefact outside version control — TD-S73-NEW-7. |

### S73.B — `scripts/eod_health_check.py` verdict model

| Change | Detail |
|---|---|
| New verdict `NA` | `OK, WARN, FAIL, NA = "OK", "WARN", "FAIL", "NOT AUDITABLE"`, `MARK[NA] = "[ -- ]"`, `RANK = [NA, OK, WARN, FAIL]`. NA ranks least-severe **only so `worse()` is total** — it is not a pass. |
| `check_reference_freshness()` | Branches on `newest.date()` against `sess_date` rather than on a row count. `<` → FAIL (genuine staleness). `==` → OK/WARN on row count. `>` → **NA**: the table is an upsert holding one generation and the audited date was overwritten. |
| `main()` aggregation | `nna = results.count(NA)`; `na_note` appended to the FAIL and WARN banners; a new `elif nna:` branch so an NA-only run cannot fall through to *"clean session"*. **Exit code 0** on that path — see the residual below. |
| Removed | `REF_STALE_GRACE_HRS = 30`, dead since the date-anchored rewrite. |
| Verified | Same-day run 2026-09-06: 14/14 predictions held, no verdict changed. Back-dated `--date 2026-08-14`: NA branch fired against a session healthy in every other check, where the prior code returned a false FAIL. Commit `2c26cfe`. |
| **Residual** | `code = 0` on the NA-only path is a judgement, not a derivation. The banner opens `[ OK ]`, so anything grepping `[ OK ]` or testing `$? -eq 0` reads an abstention as a pass. Tolerable while the script is operator-invoked; **if it ever gets a scheduled invoker, this must become `code = 2`** (TD-S73-NEW-6). |

### S73.C — Table properties measured this session

| Table | Property | Consequence |
|---|---|---|
| `equity_intraday_last` | Upsert in place, one generation, ~1,314 rows. Every refresh overwrites every `ts`. | Historical refresh state is **structurally unknowable**. Back-dated audit → NA, not FAIL. Refreshed by cron `35 3 * * 1-5`. |
| `option_chain_snapshots` | `min(ts) = 2026-08-24T03:00:07Z` · `max(ts) = 2026-09-04T10:10:04Z` · 708,902 rows · **~11–12 day retention horizon**. | A back-dated check beyond the horizon reads pruning as an outage. Established by `gamma_metrics` holding 84/83 rows for 2026-08-14 — gamma derives from the chain, so the chain was present and aged out. TD-S73-NEW-3. |
| `historical_option_chain_snapshots` | `min(ts) = 2026-03-16T09:51:09Z` · `max(ts) = 2026-06-03T09:59:00Z`. `count=exact` returns **HTTP 500**, cause unconfirmed. | With the above, **2026-06-03 → 2026-08-24 is in neither table** — ~12 weeks. Only two tables queried, so no loss is claimed. TD-S73-NEW-5, UNVERIFIED. |
| `gex_strike_snapshots` | Symbol coverage check returned NIFTY=553,173 / SENSEX=856,031 on 2026-09-06, matching S72's recorded figures. | The S72 `count=exact` fix (TD-S72-NEW-3) still holds. |

### S73.D — Two repo-root writers no register described

| Path | Detail |
|---|---|
| `~/meridian-engine/shadow_runner.log` | **274,528,648 bytes**, mtime 2026-09-04 09:56 — live. Outside `/etc/logrotate.d/meridian`, which covers only `cron.log` and `logs/*.log`. Its crontab line redirects to `logs/orchestrator.log`, which **is** covered — so the visible channel is a correctly-rotated decoy and the real writer is an internal handler on a hardcoded repo-root path. TD-S73-NEW-1. |
| `~/meridian-engine/C:\GammaEnginePython\heartbeats/` | A directory whose **name is a Windows path string**, on Linux. Created 2026-06-09, holds `MERDIAN_Spot_1M.log` at 4,737,896 bytes, mtime 2026-09-04 09:59. The two cron-scheduled scripts naming that path name it **only in comments** (`capture_spot_1m_v2.py:50-51`, `generate_pine_overlay.py:14`), so the path arrives as a value and the writer is unidentified. TD-S73-NEW-2. |

### S73.E — Scheduling surfaces, re-verified

`crontab -l` = **53 lines**, unchanged since S72 close. `/etc/systemd/system/` = **20 units, 3 timers** (`merdian-wsfeed-start`, `merdian-wsfeed-stop`, `snap.certbot.renew`).

**`scripts/eod_health_check.py` appears in neither.** Fourth instance of the unscheduled-invoker class after the Pine generator, the dropped `.bat` line and `reload_dhan_scripmaster.py`. This amends TD-S72-NEW-7, whose 00:45 UTC premise came from the file's own comment rather than the deployment. Scope of the negative: the `ssm-user` crontab and `/etc/systemd/system/` only — `/etc/cron.d/`, other users' crontabs and `/usr/lib/systemd/system/` were **not** checked. TD-S73-NEW-6.

---

*System Map updated Session 73, 2026-09-06 (§S73 — the `~/meridian-cc` agent working tree and its permission surface; the `NA` verdict added to `eod_health_check.py` and its unresolved exit-code residual; four table properties measured, two of which — `option_chain_snapshots` retention and the 2026-06-03→2026-08-24 chain gap — bound what any historical study can reach; two repo-root writers no register described; and `eod_health_check.py` confirmed to have no scheduled invoker on either surface. The `## Update log` table at line 560 remains frozen at Session 67 and is filed as TD-S73-NEW-10, not fixed here.)*

## §S75 — Session 75: the retention deleter is database-side, and four measured column lists (2026-09-08/09)

Measurement session. **No file, table, runner or orchestration changed.** This section records what was *measured* about existing components, plus one new committed-but-unscheduled script.

### S75.A — `gamma_metrics` and `option_chain_snapshots` are trimmed, and the trimmer is not on any host

`pg_cron jobid 19`, active, `30 12 * * *` (12:30 UTC daily), runs `select public.cleanup_gamma_engine_daily()`. **Name corrected S89 (2026-10-03): the live job is `cleanup_gamma_engine_daily`; this read `..._data`.** From `pg_proc.prosrc`:

| target | predicate | interval | effect |
|---|---|---|---|
| `option_chain_snapshots` | `created_at <` | 90 days | hard delete |
| `option_chain_snapshots` | `created_at` in 14–90 days | — | keeps only rows where `extract(hour…)=10 AND extract(minute…)=0` — one 10:00 UTC snapshot per day |
| `raw_ingest_log` | `ts <` | 14 days | hard delete |
| `gamma_metrics` | `created_at <` | 90 days | hard delete |

**The predicate is `created_at`, not `ts`, and they diverge** — the oldest surviving `gamma_metrics` row has `ts 2026-06-10T10:55` against `created_at 2026-06-11T04:01`. Reasoning about retention from `ts` gives the wrong boundary.

Corroborated without reading the function: `option_chain_snapshots` holds **2** distinct timestamps on days aged 15–16 against **170–173** inside the window, and `raw_ingest_log`'s lower bound sits exactly 14 days back.

**Not trimmed** — named in no deleting job, and each retains rows well past 90 days: `gex_strike_snapshots` (107 d), `historical_option_chain_snapshots` (177 d), `market_spot_snapshots` (206 d), `volatility_snapshots`, `hist_option_bars_1m`, `hist_option_greeks_1m`, `hist_spot_bars_1m`, `hist_gamma_metrics` (526 d each).

### S75.B — the four live column lists

Measured from the live PostgREST OpenAPI definitions, cross-checked against sampled row keys; now recorded in `merdian_reference.json` (v52) as `columns_live_s75`.

| table | columns | note |
|---|---:|---|
| `option_chain_snapshots` | 21 | no prior list recorded |
| `gex_strike_snapshots` | 14 | matches its existing `schema` string exactly |
| `gamma_metrics` | **27** | **corrects a shortfall — 20 were documented** (`columns_confirmed` 17 + `columns_added_s41` 3); the seven absent were `id`, `breadth_regime`, `straddle_velocity`, `otm_oi_velocity`, `spot_vs_range`, `run_type`, `dte` |
| `volatility_snapshots` | 36 | no prior list; **21 are VIX-dependent and hold zero non-null rows across all eleven months 2025-04 → 2026-02**, first non-null `2026-03-09T08:49:45` |

**`gex_strike_snapshots` carries no `iv`, no `straddle_atm`, no `straddle_slope` and no volatility column of any kind.** `gamma_metrics` carries no `iv`; `vix` is its only volatility column.

### S75.C — three writer defects recorded against `compute_gamma_metrics_local.py`

All verified in source, extent measured against `gex_strike_snapshots`. None changes behaviour; all three are filed, not fixed.

- **TD-S75-NEW-1** — `build_gss_rows` (L1113) accumulates `gex_cr` through `signed_gamma_exposure`, which applies the deep-ITM guard, while `oi_call`/`oi_put`/`gamma_call`/`gamma_put` bypass it. Rows with `gex_cr = 0` and gamma populated: June 1,394 NIFTY / 15,720 SENSEX; July 3,082 / 18,688; August 906 / 11,529.
- **TD-S75-NEW-2** — that guard's `5e-5` threshold (L128–130) is a bare literal with **no symbol conditioning**; at ~24,300 vs ~77,000 spot it is ~3.2× stricter on SENSEX.
- **TD-S75-NEW-3** — `base = gamma * oi * (spot ** 2) / 1e7` (L132) carries **no `× 0.01` per-1%-move normalisation**. Pure scalar; sign, ranking, `regime` and zone geometry all unaffected.

### S75.D — `flip_level`'s consumers

Five live readers of `flip_level` / `flip_distance` / `flip_distance_pct` / `gamma_zone`, established from `crontab -l`, the orchestrator child list, `/etc/systemd/system/*` and running processes — **not from filenames**: `compute_gamma_metrics_local.py` (writer), `build_market_state_snapshot_local.py`, `build_trade_signal_local.py`, `accrue_expiry_outcomes.py`, `relate_ambient_to_open_local.py`. A sixth consumer sits outside the repo: the **Marketview** frontend reads `gamma_metrics` directly. 76 of the 81 files mentioning these fields are on none of those surfaces.

**The value gates nothing; its NULL-ness gates everything.** `flip_distance_pct` selects one of three caution strings and `cautions` is never a condition. But `determine_regime` maps a NULL flip to `NO_FLIP`, and `NO_FLIP`/`LONG_GAMMA` each set `trade_allowed = False` — **76.7% of NIFTY and 64.4% of SENSEX cycles**.

### S75.E — one new file, committed and deliberately unscheduled

`docs/research/gamma_metrics_tail_probe.py` — read-only watchdog on the retention rule of S75.A. Appends a dated block to `docs/research/gamma_metrics_tail_<date>.md`. **On no scheduling surface, by design.** Run it when a document's `gamma_metrics` row counts fail to reproduce, or after a Supabase migration.

Detail: `docs/research/data_inventory_2026-09-08.md`, `flip_audit_2026-09-08.md`, `iv_availability_2026-09-08.md`, `build_readiness_2026-09-09.md`, `docs/session_notes/capture_s75.md`.

---

## §S74 — Session 74: the `premarket_ref` window, the coupling audit's schema findings, and three on-disk definitions of one view (2026-09-07)

### S74.A — `get_premarket_ref` re-anchored on the market open, not the auction close (`7bb1779`)

`build_market_spot_session_markers.py`. The function windowed `[09:07:30, 09:08:30]`, then `[09:00, 09:08:59]`. The capture cron moved **09:08 → 09:11 on 2026-08-24**, so **both** windows closed *before* the only candidate row. `premarket_ref` was NULL and `capture_quality` read `MISSING` for **eleven sessions**.

Replaced with a single window **`[09:00:00, 09:14:59]`, last row**.

The anchor choice is the durable part: **the market open is stable; the auction close has reformed twice in six weeks** (CAS from 2026-08-03, the pre-open restructure from 2026-09-07). A window pinned to the auction close is a window that must be re-derived every time the exchange changes its mind. The upper bound is set below ~09:16 so it cannot reach the `dhan_charts_intraday` rows that feed `open_0915`.

| Check | Result |
|---|---|
| Regression gate | 2026-08-21 reproduces exactly — `09:08:03.79091`, NIFTY `24284.05`, SENSEX `77702.18` |
| Backfill | ten sessions 08-24 → 09-04, **20/20 rows**, `premarket_move_pct` populated |
| Live | written by the `40 10` cron at `09:11:03` — NIFTY `23883.15`, SENSEX `76446.05` |

**`close_1530` is the other half of the same field and is NOT fixed** — see S74.C.

### S74.B — Coupling audit: the schema and read-path findings

`docs/audits/coupling_audit_2026-09-07.md`, 739 lines, commits `584f854` + `3997582`. **59 findings — 13 BROKEN, 26 AT-RISK, 20 write-only/no-writer**; ten items verified **NOT** broken; six scope limits stated. Filed as a pointer, **not enumerated** — TD-S74-NEW-1.

The four extracted as individually actionable:

| ID | Table / path | Finding |
|---|---|---|
| **F-19** | `ict_htf_zones` | ADR-005 writes D/W zones with `valid_to = NULL`; `detect_ict_patterns_runner.py:268` filters `.gte("valid_to", trade_date)`. **PostgREST `gte` does not match NULL**, so every daily and weekly zone is invisible to the signal path — only 1H survives. `generate_pine_overlay.py:552-556` reads the same table with **no validity filter**, so the chart renders zones the engine cannot see. **Two consumers of one table disagree about which rows exist.** TD-S74-NEW-2 |
| **F-01** | `market_spot_snapshots` | `capture_index_futures_snapshot_local.py:144-152` computes `basis` from an **unbounded** `order=ts.desc&limit=1`. The spot writer stops at **15:15**; this consumer fires **15:30 / 15:35 / 15:40** and **16:00** — a basis against spot up to **25 minutes stale**. The failure **inverts**: it finds a value and is wrong. TD-S74-NEW-3 |
| **F-04** | `equity_intraday_last` | `build_wcb_snapshot_local.py:94-99` and `ingest_breadth_from_ticks.py:160-162` both read it **unbounded**. The post-S59 freshness guard went into `scripts/eod_health_check.py` and **into neither consumer**. If the 09:05 refresh fails, both silently use the prior session's baseline — the S59 shape verbatim. TD-S74-NEW-4 |
| **F-13** | `market_spot_session_markers` | `close_1530` — see S74.C. TD-S74-NEW-5 |

### S74.C — `close_1530` has three independent causes, and the symmetry with the pre-open bug is false

1. **No producer writes a `ts` in 15:29–15:31** since S70 moved `MARKET_CLOSE_GUARD` to **15:15**.
2. `capture_cas_close.py:366` stamps `ts` with its **run time**, keeping the bar time only in `raw.bar_ts_ist` — so even the row holding the settled close does not present at 15:29.
3. The marker job runs at **16:10**, **ten minutes before** the CAS capture at **16:20**.

**Consequence:** `derive_capture_quality` can never return `COMPLETE`. The field moves `MISSING` → `MISSING_CLOSE_1530` and stops. **A quality scale whose top value is unreachable cannot signal.**

The pre-open row **existed** and its window missed it; this row **does not exist**. Recorded as §D.32.5 — a symmetry of symptoms read as a symmetry of mechanisms. **Blocked on an ADR-022 decision** about what "the close" means post-CAS, applied across every consumer, not just this one.

### S74.D — Three on-disk definitions of the GEX zone views

Three files each define `v_gex_strike_pin_zone` / `v_gex_strike_accel_zone`. **Only `docs/research/s72_gex_view_fix.sql` matches what precondition P1 proved deployed** — the τ-carried walk with the lateral run-selection, ADR-021 Amendment 1.

The other two are earlier definitions left in place. Nothing distinguishes them by name or location, so an operator or agent reaching for "the view definition" has a **2-in-3 chance of reading a stale one** — and the stale ones are the τ-decorative versions D.30.12 refuted. Reconcile to one, or annotate the superseded pair in-file.

### S74.E — `merdian_reference.json` schema drift on `gex_strike_snapshots`

The register records `oi_total_calls` / `oi_total_puts` against live **`oi_call` / `oi_put`**, and **omits `id`, `dte`, `created_at`** entirely. Live columns, verified this session:

`id, run_id, symbol, ts, expiry_date, dte, strike, spot, oi_call, oi_put, gex_cr, created_at, gamma_call, gamma_put`

Corrected at the S74 close. The drift is ADR-015's v1→v2 migration (four columns dropped, two added) landing in the live schema and not in the register — a **write-layer change with no register sweep**, the same class as F-19's sentinel change with no reader sweep.

### S74.F — Data and artefact observations

- **`status.json` at repo root** is a live cron output **in no register**. Its writer `refresh_health_dashboard.py` reports `STALE` against a five-minute-old table, because a naive/aware datetime comparison raises `TypeError` into a **bare `except` returning sentinel `999`**. The dashboard is therefore reporting the exception, not the age.
- **Five weekday marker rows wholly missing:** 07-31, 08-04, 08-07, 08-17, 08-20. Distinct from the eleven `premarket_ref`-NULL sessions — these rows do not exist at all.
- **`rate_sens.out`** at repo root is a dead `nohup` artefact.
- **`gex_strike_snapshots`: 1,412,989 rows across 69 GEX dates, `min(ts) = 2026-05-25`.** The zone-utility study found **67 eligible sessions**, not the **250+** carried in the session brief — the brief's figure was never measured (§D.32.4, and the "250+" refuted separately the same day).

---

*System Map updated Session 74, 2026-09-07 (§S74 — `get_premarket_ref` re-anchored `[09:00:00, 09:14:59]` on the market open rather than the auction close, `7bb1779`, regression-gated on 2026-08-21 and verified live at 09:11:03; the coupling audit's 59 findings recorded as a pointer with F-19 / F-01 / F-04 / F-13 extracted; `close_1530` established as three independent causes rather than the pre-open bug's mirror; three on-disk definitions of the GEX zone views with only `docs/research/s72_gex_view_fix.sql` matching production; `merdian_reference.json`'s `gex_strike_snapshots` column list corrected to live; `status.json` and `rate_sens.out` recorded as repo-root artefacts no register described. The `## Update log` table at line 560 remains frozen at Session 67 — TD-S73-NEW-10, still not fixed here.) Previous: Session 73, 2026-09-06 (§S73).*
---

## §S76 — Session 76: the ICT layer's three tables, and a signal path whose HTF attach has never worked (2026-09-09/10)

Audit session. **No file, table, runner or orchestration changed.** One live
database change outside this section (`pg_cron jobid 19` disabled — Topology §S76.C).
This section records what was *measured* about the ICT layer, and it supersedes four
rows above.

### S76.A — the signal builder selects a column `ict_htf_zones` does not have

`build_trade_signal_local.py:980-985` issues a `select` against `ict_htf_zones` that
names **`ict_tier`**. That column is not on that table. Measured 2026-09-10:

| table | columns | carries `ict_tier` |
|---|---:|---|
| `ict_htf_zones` | 16 | **no** |
| `ict_zones` | 30 | yes |

The select therefore raises **`42703` (undefined column) on every call** — confirmed by
running the exact select, not inferred from the schema — and falls into the handler at
**`:1014`**, which sets `htf_failed=true` and continues. **`htf_failed=true` on 504 of
504 cycles across two days, both symbols.** Not a sampled rate: the denominator is every
cycle in the window.

Three consequences, in order of how long each takes to see:

1. **The HTF zone attach on the live signal path has never returned a row.** Not a
   degraded attach — an empty one, on every cycle, for as long as the two column lists
   have differed.
2. **`htf_failed` is a correct, continuous failure report that nothing reads** — no
   consumer, no alert, no health check. TD-S76-NEW-3's framing survives this
   re-attribution unchanged.
3. **The cause is not F-19.** The signal builder applies `symbol` + `status=ACTIVE` and
   **no validity predicate at all**, so it sits on the *permissive* side of F-19's 2–2
   split and the `valid_to` sentinel has never been what excluded its rows. The exception
   excludes them, one step earlier. See §S76.E — the distinction is the whole of the
   sequencing hazard.

**How the rate was wrong before it was measured.** The register carried *"roughly 40
times a day"*. That figure was read off the thing and written down; no belief about the
cadence was stated first, so nothing could disagree with it, and it stood until somebody
counted. **CLAUDE.md Rule 0 clause 3** — an expected value obtained by running the thing
is not an assertion. TD-S76-NEW-19.

### S76.B — the three ICT tables, and which of them has a live consumer

| table | writer | live consumer | state |
|---|---|---|---|
| `ict_htf_zones` | `build_ict_htf_zones.py` (invoker unresolved, §S76.D) | Pine overlay (no validity predicate); the runner and the daily audit (`gte("valid_to")`, F-19); `build_trade_signal_local.py` (**dead**, §S76.A) | written daily, read four ways, three of which disagree |
| `ict_zones` | `detect_ict_patterns_runner.py` | dashboard; signal builder | **frozen since 2026-06-02** (§S69) |
| `ict_primitives` | `build_ict_primitives.py` | **none** | **inert since 2026-05-22** — the canon layer conforms to ADR-004, was backfilled once, and then stopped (TD-S76-NEW-6) |

The ICT layer's most canon-conformant table is the one with no consumer, and the one the
signal path depends on is the one whose read raises.

### S76.C — `ict_zones` status distribution, and one corollary the audit overstated

Measured 2026-09-10, both symbols, **no NULL statuses**:

| symbol | `ACTIVE` | `BROKEN` | `EXPIRED` | total |
|---|---:|---:|---:|---:|
| NIFTY | 2 | 124 | 107 | 233 |
| SENSEX | 4 | 134 | 121 | 259 |

Two things follow, and they point opposite ways.

- **The session brief's premise that `ACTIVE` is NULL for both symbols is refuted.** There
  are `ACTIVE` rows, and there are no NULLs at all.
- **228 `EXPIRED` rows exist.** The audit's F-17 establishes that the only write site for
  `EXPIRED` on this table is gated behind `now.hour == 9`, which the live schedule
  (10:20 / 10:22 UTC = 15:50 / 15:52 IST) never satisfies. **That gate analysis stands.**
  What does not stand is the corollary a reader takes from its consequence sentence —
  that nothing is ever retired. Something retired 228 rows. **The discriminator has not
  been measured:** whether those rows were expired under an earlier schedule, before the
  06-02 freeze, or by a path outside the non-variant tree. Until `max(updated_at)` on the
  `EXPIRED` population is read, this is a gap in F-17, not a refutation of it.

### S76.D — the HTF zone builder runs, once a day, and nothing schedules it

Carried unresolved from the S76 audit and **not closed here**. `build_ict_htf_zones.py`
is absent from every crontab on the host, the root crontab, `/etc/cron.*`,
`/var/spool/cron/crontabs`, every systemd unit, the AWS orchestrator and `run_ingest.sh`;
its Windows task is Disabled. It nonetheless has **231 runs since 2026-04-28**.

Measured 2026-09-10, and this narrows the search:

- **Once daily, not 2.4×.** The earlier multiple-fires-per-day reading was an artefact of
  counting rows rather than runs.
- **Start times spread 00:18 → 04:00 UTC** across 16 sampled weekdays. A cron entry
  produces a fixed minute; a 3h42m spread does not come from one.
- **It did not run on 2026-09-10** — the only pipeline script absent on an otherwise
  normal day, which is itself a signal about the invoker rather than about the script.

**What settles it:** the read-only watcher `/tmp/catch_builder.sh` (PIDs **2128790**,
**2130111**) is still armed and logs the parent chain to `/tmp/builder_catch.log` at the
next fire. **Nothing has been caught yet** — consistent with the 09-10 absence. Check that
file first next session. Topology §S76.E.

### S76.E — the sequencing lock: fixing §S76.A arms F-19 on the signal path

`build_trade_signal_local.py`'s read is dead, and **the deadness is currently the only
thing screening it**. Drop `ict_tier` from the select — the obvious one-word fix — and the
select succeeds; on its first success it admits **every** `ACTIVE` row, because it applies
no validity predicate. That converts a dead read into a live F-19 instance on the path that
produces trade decisions.

What it admits on that first success:

- **109 `ACTIVE` zones no validity predicate has ever screened** (operator-measured S76;
  not re-derived here — it answers part of the audit's open question 8 at `:514`, where the
  160–164 split by timeframe and `valid_to` nullity was left unmeasured).
- **15 forked duplicate groups** — `ACTIVE`, `valid_to = NULL`, unexpirable — which today
  only the Pine overlay renders (TD-S76-NEW-5).

**TD-S76-NEW-20 and TD-S74-NEW-2 are therefore mutually locked**, and each entry says so.
TD-S74-NEW-2's *"do not fix one side alone — the disagreement is the finding"* now has a
fourth side, and the fourth side is the one that looks like a typo.

*System Map updated Session 76, 2026-09-09/10 (§S76 — the ICT layer measured end to end: `build_trade_signal_local.py`'s `ict_htf_zones` attach raises `42703` on every call because it selects `ict_tier`, a column on the other table, giving `htf_failed=true` on **504 of 504** cycles over two days and an HTF attach that has never returned a row; the *"roughly 40 times a day"* rate corrected and its cause **re-attributed away from F-19**; `ict_zones` status distribution measured with no NULLs and 228 `EXPIRED` rows that F-17's consequence sentence does not account for; `ict_primitives` recorded inert since 2026-05-22 with no live consumer; the zone builder's invoker still unresolved but narrowed to once-daily with a 00:18–04:00 UTC spread and a 09-10 absence; and the sequencing lock that makes the one-word fix to the `42703` the thing that arms F-19 on the signal path. Four rows above superseded in place. **NO CODE CHANGED.**) Previous: Session 75, 2026-09-08/09 (§S75), whose section carries no footer of its own — see TD-S76-NEW-12.*

---

## §S77 — Session 77: the ICT primitive cohort rebuilt clean, and the layer it measures is null (2026-09-11/13)

Code changed (`ict_primitives.py`, `build_ict_primitives.py`) and one irreversible database
operation ran: `DELETE` + full recompute of `ict_primitives` and `ict_primitive_outcomes`,
snapshots taken first. This section records what the rebuild changed and what it settled.
It **supersedes the `ict_primitives` row of §S76.B** on row count and cleanliness, and
**leaves that row's verdict standing**: still no scheduled producer, still no live consumer.

### S77.A — the cohort rebuilt, and nothing yet reads it

ADR-004 Amendment C implemented for the **zone classes** (operator decision D2): `ts_close`
on `Bar`, set in `_reduce_ohlc` as the bucket's last 1m bar **+ 1 min** — the bare stamp
would have left 59 s of lookahead — consumed via a new `_bar_close_ts()` at the three
`Primitive.valid_from` sites.

| table | before | after | window |
|---|---:|---:|---|
| `ict_primitives` | 19,573 | **20,042** | `--start 2025-03-31 --end 2026-06-04` |
| `ict_primitive_outcomes` | 19,571 | **20,042** | 1:1, no gap |

Verified by paired natural-key join against the pre-fix snapshot: **`unchanged = 0` on
2,481 OB/FVG rows**, every shift positive, magnitudes reproducing F-68's independently
derived lookahead at all four timeframes. Cost **3,228 s at 8.3 % CPU** — the job is
~92 % I/O wait, SENSEX chain prefetch alone 1,310 s across 1,818 tuples. That replaces
S35's 2,107 s as the planning number.

The end boundary is deliberate. Past **2026-06-04** the cohort would inherit F-73's
fail-forward expiry, an all-NULL option block, F-72's collateral SL nulls and ADR-022's
mid-auction EOD columns — four known defects written into a cohort built to remove one.

**The §S76.B verdict is unchanged by any of this.** `ict_primitives` still has **no
scheduled producer and no live consumer in either repo**; **S31-C remains unrun**. The
table is now clean, current to 2026-06-04, and read by nothing (TD-S77-NEW-15).

### S77.B — two snapshot tables, and they are an evidence tier

| table | rows | created |
|---|---:|---|
| `ict_primitives_pre_s77` | 19,573 | 2026-09-11, `CREATE TABLE AS SELECT *` |
| `ict_primitive_outcomes_pre_s77` | 19,571 | 2026-09-11, `CREATE TABLE AS SELECT *` |

No constraints, no indexes, no FK — `CREATE TABLE AS SELECT *` carries none. `id` is
preserved as a plain column, which is what makes the paired join back to the rebuilt
cohort possible.

Two properties matter more than the row counts:

1. **They are the only surviving copy of the pre-fix cohort** — every ICT figure MERIDIAN
   has published was drawn from it, and the live tables no longer contain it.
2. **They are the only remaining evidence for TD-S76-NEW-18.** That entry's 2-row gap
   (19,573 vs 19,571) **did not reproduce** in the rebuild, which returned 20,042/20,042.
   So its cause was not deterministic from the inputs, and is now reachable only here
   (TD-S77-NEW-9).

Both tables were in **no register** before S77 (TD-S77-NEW-6). They are evidence, not a
data source: by design every `valid_from` in them is the confirming bar's **open**.

### S77.C — the zone layer is measured null; the event half is not measured at all

Paired clean-vs-contaminated on identical primitives:

| measure | contaminated | clean |
|---|---:|---:|
| H `atm_pnl_30m_pct` | +12.80 % | **+0.76 %** |
| M5 `atm_pnl_30m_pct` | +5.04 % | **−0.42 %** |
| FVG `respected` M5/H/D/W | 43.7 / 63.8 / 77.9 / 92.3 | **34.9 / 23.0 / 43.2 / 46.2** |

The FVG timeframe gradient **inverts**. The horizon sweep decays monotonically negative to
**−7.19 %** at EOD — theta with no directional edge. The distribution is symmetric with no
exploitable tail (H p10 −20.21 / p90 +21.72), and `mean_mfe ≈ |mean_mae|` (H +0.14 /
−0.15; M5 +0.18 / −0.17): price moves as far against these zones as for them.

**The regime split was pre-registered.** Trailing-20-day range, ≥6 % = TREND, success
declared *before* the query as ≥1.3 trend and ≤1.1 range. Returned **1.10 / 1.10 at H** and
**1.01 / 1.03 at M5**, on a split that discriminated cleanly (4.24 % vs 10.24 % window
ranges, balanced n). **The null is regime-invariant.**

**The event half of the table is not measured, and its numbers are artifacts.**
`Event.event_ts` stays at bucket-start by operator decision A, because `detect_order_blocks`
keys `bar_idx` and `fvg_by_ts` on exact equality with it and moving it empties OB detection
silently. **15,681 of 20,042 rows — 78 % — remain anchored at bucket-start.** Events are
*more* contaminated than zones, not less: a displacement is **defined by the bar that
moved**, so its anchor bar *is* the signal, where a zone's confirming bar is incidental.
H `DISPLACEMENT_DOWN` reads **41 wins of 41**; `DISPLACEMENT_UP` 57 of 62 (TD-S77-NEW-1).

### S77.D — `assign_tier` is live, and the disable flag covers one consumer of three

| consumer | site | covered by `MERDIAN_TIER_MULT_DISABLE` |
|---|---|---|
| `ict_size_mult` | — | **yes** |
| `KELLY_FRACTIONS_C[tier]` | `build_trade_signal_local.py:1035` | **no** |
| `tier == "SKIP"` | `detect_ict_patterns.py:528` | **no** |

The flag is **set** — 3,650 of 3,650 `signal_snapshots` rows over 30 days carry the marker —
and it is doing a third of the job that reading its name would suggest. **Capital allocation
still keys off a mined tier**, as does the skip decision.

The thresholds behind that tier were mined as the **argmax of ~40 cells over ~144 trades
with no holdout** (TD-S77-NEW-10), and the BEAR_OB afternoon skip **cites Exp 8 for a figure
Exp 2 produced, over a window neither measured and the code does not gate** — the two
available measurements of that cell differ by a factor of ten (TD-S77-NEW-11).

### S77.E — `merdian_reference.json`'s row counts had skipped a generation

Both `status` fields on `tables.ict_primitives` and `tables.ict_primitive_outcomes` still
read **19,399** — the S31-B Task 4 backfill figure. S76 *measured* 19,573 / 19,571 and that
measurement **never reached the file**, so the field was two generations stale when S77
restamped it to 20,042.

This is a **fresh instance of TD-S76-NEW-17 inside the file that entry is about** — a value
asserted in one document and contradicted in another, with nothing connecting them. It was
not found by audit. It was found because a session had to write a new value into the field
and read the old one on the way past.

---

## §S78 — Session 78: the data inventory register, and the vendor question closed (2026-09-14)

### S78.A — three new artefacts

| Artefact | What it is | Scheduled? | Notes |
|---|---|---|---|
| `scripts/build_data_inventory.py` | Regenerates the data inventory register. No arguments. READ-ONLY — HTTP GET only through a single `_get()` choke point, no RPC, no write. | **No.** Run on demand. | 26,172 requests / 0:52:36 on the S78 run. Refuses to write while §10 (unresolved probes) is non-empty. Carries `S78_RESOLVED_ROWS` at module level, emitted into §11 by `render()`. |
| `docs/registers/MERDIAN_Data_Inventory.md` | The canonical answer to "what data exists, per symbol per trading day". Measured against the live database; nothing taken from `merdian_reference.json`, from any register, or from a table name. | — | 476 table rows. **Use it instead of measuring one table and generalising** — that question had been re-derived from scratch at least a dozen times across 70+ sessions. |
| `docs/registers/CURRENT_history.md` | Append-only archive of `CURRENT.md`'s session blocks, S76 and earlier. | — | **Committed to git; NOT uploaded to project knowledge.** 72 H2 sections moved verbatim. |

### S78.B — measured extent, for reference

| Quantity | NIFTY | SENSEX |
|---|---:|---:|
| trading days measured | 359 | 358 |
| COMPUTABLE NOW (joined) | 302 | 302 |
| COMPUTABLE NOW (same-relation only) | 113 | 115 |
| NOT COMPUTABLE (joined) | 57 | 56 |

The gap between the joined and same-relation verdicts is the point: **roughly 190 days per symbol are computable only via a measured join** — gamma from `hist_option_greeks_1m`, OI from `hist_option_bars_1m`, neither carrying both. The join is licensed by measurement (60 sampled tuples, 60 hits, 0 unresolved, per symbol), never by shared column names.

### S78.C — relation facts recorded this session

| Relation | Fact | Entry |
|---|---|---|
| `historical_option_chain_snapshots` | Three whole sessions from a second producer carry no spot and no greeks: `breeze_backfill_s35` NIFTY 2026-04-16 (61,899 rows), SENSEX 2026-04-16 (45,731), `breeze_backfill_s44` SENSEX 2026-06-03 (21,345). **SENSEX 2026-04-16 has no `oi` either and supports no layer at all.** Counts by offset bisection; `count=exact` returns `57014` here. | TD-S78-NEW-4 |
| `historical_option_chain_snapshots` | `dte` declared and never written — real empty list on every day probed. Extent 2026-03-16 .. 2026-06-03. | TD-S78-NEW-5 |
| `volatility_snapshots` | 47,350 rows; silently switches expiry class — 560 NIFTY MONTHLY timestamps 2026-03-25→04-13, 674 SENSEX 2026-03-20→05-27, inside otherwise-weekly history. Coverage and homogeneity are different properties. | TD-S78-NEW-6 |
| `gex_strike_snapshots` | `ts` lags `created_at` by exactly one 5-minute cycle — the GEX pass reads the previous cycle's chain. Freshness must read `created_at`; provenance reads `ts`. | TD-S78-NEW-8 |
| `hist_option_bars_1m` | Greek columns declared and never written **because the vendor never delivered them** — GFDL's nine-column schema, measured across all 175,304 rows of the delivery file. `hist_option_greeks_1m`'s iv and gamma are MERDIAN-solved. | TD-S35-NEW-2 **CLOSED** |

---

*System Map updated Session 78, 2026-09-14 (§S78 — the data inventory register `MERDIAN_Data_Inventory.md` and its generator `scripts/build_data_inventory.py`, both NEW and both unscheduled; `CURRENT_history.md` NEW and git-only; measured extent 359/358 trading days at 302/302 computable, with the joined-vs-same-relation gap showing ~190 days per symbol reachable only through a measured join; four relation facts recorded — HOCS's three second-producer sessions and its never-written `dte`, `volatility_snapshots`' silent expiry-class switch, and `gex_strike_snapshots.ts` lagging `created_at` by one cycle; and **TD-S35-NEW-2 CLOSED** — the pre-Apr-2026 chain vendor is GFDL and its nine-column delivery never carried IV or greeks, so they were not lost at load. **NO PRODUCTION CODE CHANGED.**) Previous: Session 77, 2026-09-11/13 (§S77).* (§S77 — the ICT primitive cohort rebuilt clean under ADR-004 Amendment C for the zone classes: `ict_primitives` and `ict_primitive_outcomes` **20,042 / 20,042** over `--start 2025-03-31 --end 2026-06-04`, verified by paired natural-key join at `unchanged = 0` on 2,481 OB/FVG rows, at a cost of 3,228 s and ~92 % I/O wait; the `ict_primitives` row of §S76.B superseded on row count and cleanliness and its verdict left standing — **still no scheduled producer, still no live consumer, S31-C still unrun**; two snapshot tables `ict_primitives_pre_s77` / `ict_primitive_outcomes_pre_s77` (19,573 / 19,571) recorded as an evidence tier and as the **only remaining evidence for TD-S76-NEW-18**, whose 2-row gap did not reproduce; the zone layer **measured null** — H `atm_pnl_30m_pct` +12.80 % → +0.76 %, the FVG timeframe gradient inverted, no exploitable tail, `mean_mfe ≈ |mean_mae|`, and a **pre-registered** regime split returning 1.10 / 1.10 so the null is regime-invariant; the **event half unmeasured** at 78 % of rows with `DISPLACEMENT_DOWN` reading 41 of 41; `assign_tier` live on mined thresholds with `MERDIAN_TIER_MULT_DISABLE` covering one consumer of three; and `merdian_reference.json`'s row counts found **two generations stale** — a fresh instance of TD-S76-NEW-17 inside the file that entry is about. **CODE CHANGED; one irreversible database operation, snapshots taken first.**) Previous: Session 76, 2026-09-09/10 (§S76).*

---

## §S79 — Session 79: three parity views over `gex_strike_snapshots`, and a fourth layer measured and declined (2026-09-15/16)

**Nothing was scheduled and no writer changed.** All three artefacts are SQL views over the
existing `gex_strike_snapshots`; there is no cron, no systemd unit, no Python production
change, and no Local↔AWS boundary movement — which is why **Deployment Topology carries no
§S79**. Every consumer is display-only under the S37 *GEX-is-context-not-gate* ruling.

### S79.A — three new views

All three are siblings of the ENH-81 pin/accel views and share their construction: the same
latest-run scoping (**ADR-021** + the S72 FIX 2 bounded `CROSS JOIN LATERAL`), the same
`get_parameter_num` wiring (**ADR-016** / S72 FIX 1), the same recursive skip scan to
enumerate symbols, and the same `(run_id, symbol, expiry_date)` grain.

| View | What it is | Source file | Notes |
|---|---|---|---|
| `v_gex_strike_walls` | **ENH-120 / L10.** Put wall and call wall as **raw-OI argmax** inside a **±band×σ** moneyness window, per symbol, on the latest run — plus a four-valued `corridor_state`. Band via `get_parameter_num('wall.band.<symbol>')`, default **1.5**; the parameter wiring was **proven by probe, not by inspection**. | `sql/2026-09-15_s79_v_gex_strike_walls.sql` | **Gamma-weighted argmax was tested and REJECTED** — `argmax(gamma × oi)` collapses to ATM (put wall **−0.09σ**, call wall **+0.19σ**, both symbols) because gamma is maximal at the money: *it finds the money, not the wall.* The band is a **tail control only** — median width moves **0.48 → 0.58σ** across the entire 1.0 / 1.5 / 2.0 / 3.0 / unbounded sweep, so on a typical run the restriction changes nothing; it removes the occasional stale far-OTM round strike that wins an unbounded argmax. The corridor is **asymmetric**: the call wall sits ~2× further above spot than the put wall sits below (NIFTY **+0.30 / −0.15**, SENSEX **+0.33 / −0.27**), consistent with call-heavy OI. **~30 % of runs sit OUTSIDE the corridor**, and a NULL wall is `UNDEFINED`, **not** `BELOW_FLOOR`. **Known ADR-023 deviation, recorded in the view's own `COMMENT ON VIEW`:** `atm_iv` comes from `volatility_snapshots`, which is single-expiry and silently switches expiry class (**TD-S78-NEW-6**); staleness is **surfaced** (`atm_iv_age_min` / `iv_fresh` / `iv_floor_min_used`) but **NOT enforced to absent** — weaker than ADR-023 D1's *"fails to absent, never to stale"*, and **the degraded path has therefore never executed in production**. **TD-S79-NEW-2.** |
| `v_gex_abs_exposure` | **ENH-121 / L6.** `sum(abs(gex_cr))` per run, beside the existing signed sum. The signed sum says **which way** hedging pushes; the absolute sum says **how much** gamma is on the board at all — and a net near zero on a huge gross book is a different market from a net near zero on an empty one, which the sign cannot distinguish. | `sql/2026-09-15_s79_v_gex_abs_exposure.sql` | Measured 2026-05-25 → present, ~5,650 runs/symbol: `abs_gex` median **7,509,653 NIFTY / 2,520,880 SENSEX** against `net_gex` median **948,535 / 157,115**; contributing strikes **93.9 / 106.9** on average. Parity target: optionsflow.in's named "Total Abs GEX". |
| `v_gex_concentration` | **ENH-122 / L12.** Herfindahl concentration on the gamma book — **three legs, not one**: net, call and put — plus a stored `dte_bucket`. | `sql/2026-09-15_s79_v_gex_concentration.sql` | **`hhi_net` IS `gamma_metrics.gamma_concentration`. It is NOT a second number, and comparing the two is NOT a check** — the file says so in a banner comment, because that comparison is exactly the Rule 0 clause 1 shape ADR-014 §2.5 already fell into. The parity spec (L12) specs the **net leg only**; the call/put split is an **addition justified by measurement, not by copying**. |

### S79.B — the `EXPLAIN` pass (closes TD-S79-NEW-14)

One combined `EXPLAIN (ANALYZE, BUFFERS)` across all three, **operator-run in the Supabase SQL
editor**: `Index Only Scan using ix_gex_strike_snap_sym_ts` on every one, **no base-table
scan**, three loops to enumerate two symbols, all shared-buffer hits, **zero disk reads**, and
`Memoize` engaged unprompted on `run_id`.

| View | execution | planning |
|---|---:|---:|
| `v_gex_strike_walls` | 2.507 ms | 4.588 ms |
| `v_gex_abs_exposure` | 1.077 ms | 2.925 ms |
| `v_gex_concentration` | 1.943 ms | 3.197 ms |

**Planning exceeds execution on all three — these are planning-bound, not scan-bound, which is
the inverse of the ADR-021 §A1.1 failure mode** (a recursive CTE walking an unscoped base table
until it crossed the PostgREST 8 s ceiling). The scoping was inherited by construction rather
than retrofitted after a timeout. **The evidence is transcript-only and uncommitted** — re-run
it; do not go looking for a file.

### S79.C — σ is the distance unit, and it retired a finding

`σ = spot × atm_iv/100 × sqrt(GREATEST(dte,1)/252)`. It grounds ENH-120's band and every level
figure in the S79 L3 entries. **ADR-024 §A4 withdraws T3 on this unit**: the ~2.8× monotone
dispersion of the anchor's offset across DTE was **percent-scale noise** — in σ it is **1.6×
and non-monotone**, and the two symbols agree to **0.001σ** at 1–2 DTE *at spot levels 3.2×
apart*. **Points are not a distance.** Caveat carried rather than buried: `GREATEST(dte,1)`
**overstates** σ on expiry day — **TD-S79-NEW-1**.

### S79.D — L3 measured and NOT built

The flip layer was measured and deliberately not shipped; nothing was built or committed for
it. The findings are complete in the register and are **not restated here** (TD-S73-NEW-8 —
the duplication is the cost): **TD-S79-NEW-15** the flip gate is algebraically degenerate ·
**-16** the repriced flip's σ-distance to spot · **-17** the shipped `flip_level` is three
constructions, not one · **-18** the SENSEX leg does not reproduce, **UNRESOLVED** · **-19**
the join window, and a declared sample that was not the sample delivered · **-20** replay is
pinned to the legacy fallback branch · **-21** a hardcoded relative floor on the SHORT branch.

### S79.E — recorded rather than asserted

**The anon grants are not verifiable from this box.** All three source files carry their
`REVOKE ALL` / `GRANT SELECT … TO anon` pair **commented out**, under a `SECTION 2 — anon
grants (security-first sequence, D.21.1)` header instructing that it be *"run SEPARATELY, after
Section 3 verifies"*. `CURRENT.md` records the grants as applied. **The repo file is therefore
not evidence of the grant**, and the two should not be conflated — re-run the D.21.1 anon-grants
audit if the answer matters.

**No consumer reads any of the three yet.** Neither Marketview nor the Pine overlay was wired
to them this session, so the ADR-023 recency-floor obligation on the *consumer* side is not yet
discharged for these views — TD-S79-NEW-2 covers the producer half only.

---

*System Map updated Session 79, 2026-09-15/16 (§S79 — three SQL views applied to the live database over `gex_strike_snapshots`: `v_gex_strike_walls` (ENH-120, raw-OI walls in a 1.5σ band, gamma-weighted argmax tested and rejected), `v_gex_abs_exposure` (ENH-121, gross beside net) and `v_gex_concentration` (ENH-122, three HHI legs, and `hhi_net` is `gamma_metrics.gamma_concentration` rather than a second number to check against it); all three inherit ADR-021 latest-run scoping and ADR-016 parameter wiring from the ENH-81 siblings, and one combined `EXPLAIN (ANALYZE, BUFFERS)` shows Index Only Scan with **planning exceeding execution on all three** — planning-bound, the inverse of the ADR-021 §A1.1 failure mode — closing TD-S79-NEW-14. **NO writer, cron, systemd unit or Local↔AWS boundary changed**, which is why Deployment Topology carries no §S79. Known deviation recorded: `v_gex_strike_walls` **surfaces but does not enforce** IV staleness, weaker than ADR-023 D1, so its degraded path has never executed — TD-S79-NEW-2. Anon grants are **commented out in all three source files** and recorded as applied only in `CURRENT.md`; the file is not evidence of the grant. L3 was measured and **not built** — TD-S79-NEW-15..21. **CODE CHANGED (SQL only); no Python production change; no irreversible database operation.**) Previous: Session 78, 2026-09-14 (§S78).*

---

## §S80 — Session 80: two max-pain layers, a history table built because a view cannot be read backwards, and the criterion that files both as off-spec (2026-09-19/22)

**Two views, one table and one plpgsql function applied to the live database; two production Python scripts patched.** No cron line, no systemd unit, no token path and no Local↔AWS boundary moved by **this** work — the two patched scripts run exactly where they already ran.

**That is a statement about the build, not about the session.** Later the same morning the **2026-09-22 disk-full access lockout** resized the root volume **8 GiB gp2 → 30 GiB gp3**, widened the logrotate scope, discharged the kernel risk carried since S71, and left the feed needing a manual start. **Deployment Topology therefore carries a full §S80**, and this section is the database half only. An earlier draft of this paragraph asserted the Topology carried no §S80 — true of the work in front of it, false of the session — and was corrected before it was applied.

**Both new views are off-spec and parked.** Max pain appears nowhere in the fourteen Hedgewall parity layers or the ten-row build order. **ADR-025 D5** files them as **L19** under spec §2.5: applied, granted, **unrendered, and not counted toward parity**. They are recorded here because D2 clause 4 binds every production object regardless of parity status, not because they advance the programme.

### S80.A — two new views

Both are siblings of the ENH-81 / ENH-120-122 family and share the construction: latest-run scoping per **ADR-021**, `get_parameter_num` wiring per **ADR-016**, and the `(run_id, symbol, expiry_date)` grain.

| View | What it is | Source file | Notes |
|---|---|---|---|
| `v_gex_max_pain` | **ENH-123.** Total writer pain at each candidate strike over `gex_strike_snapshots`, the argmin, and a `PE_SIDE` / `CE_SIDE` / `MAX_PAIN` side label — scoped `(symbol, run_id, expiry_date)` and emitting `ts`, `dte`, OI coverage and `is_fresh`. | `sql/2026-09-22_s80_v_gex_max_pain.sql` | **A second max-pain view now exists and the S40 `v_max_pain_by_strike` is NOT replaced** — both are live. Four measured differences motivate it: (1) **base and history** — `gex_strike_snapshots` (1.58M rows, no retention policy) against `option_chain_snapshots`, whose S40-view coverage measures **18 distinct days**, not the ~11 previously carried (**TD-S80-NEW-11**); (2) **expiry scoping** — the S40 view groups by `(symbol, strike)` with **no expiry filter**, so a two-expiry snapshot would collapse into a per-strike `max()` mixture. **Latent, not firing** — one expiry per cycle across all 2,923 cycles — but it **arms the moment ingest depth rises** (**TD-S80-NEW-10**); (3) **a clock** — the S40 view emits **no timestamp at all** and takes an unbounded `max(ts)`, so it serves a complete, plausible, stale strike if chain ingest stops. Observed live: at 2026-09-19 11:40 IST it was serving a strike from **2026-09-17 15:40 IST**; (4) a **deterministic tie-break** where the S40 view's bare `row_number()` leaves ties to plan order. **Equivalence gate PASSED and it is a real cross-check, not a tautology** — NIFTY **23,300** / SENSEX **74,400** from both views, different base tables, different pivots, snapshots 20 minutes apart. **Freshness floor proven CAN FIRE** under `BEGIN`/`ROLLBACK`: `stale_floor_min_used` tracked **30 → 20 → 99999** and `is_fresh` flipped **false → true at an unchanged age of 895.6 min**, which closes the **TD-S79-NEW-2** ambiguity *for this view*. The parameter `maxpain.stale_floor_min` is deliberately **left unseeded** — a seeded value equal to the COALESCE fallback of 30 makes a successful read and a NULL read indistinguishable, which is that TD's whole content. |
| `v_gex_pin_maxpain` | **ENH-124.** ENH-123's max pain joined to ENH-81's pin zone and ENH-120's walls **on the same run**, emitting the distance in `gap_points`, `gap_strikes` and **`gap_sigma`**, plus `max_pain_in_pin_band`, `max_pain_in_corridor` and `sigma_overstated_expiry_day`. | `sql/2026-09-22_s80_v_gex_pin_maxpain.sql` | **It emits a distance and never a verdict, deliberately.** The reading a brief asked for — *"when max pain and the pin land on the same strike, that is the strongest picture the screen can show"* — requires a tolerance, and **TD-S79-NEW-21** binds: measure first, then parameterise, because parameterising an unmeasured constant relocates it rather than calibrating it. **No tolerance constant appears in this view and none may be added until the history supports one.** `sigma_overstated_expiry_day` is a **column, not a footnote**, so **TD-S79-NEW-1** travels with the row rather than relying on a reader remembering the entry. |

### S80.B — a new table and a new function, because a scoped view cannot be read backwards

| Object | What it is | Source file |
|---|---|---|
| `gex_pin_maxpain_history` | 16 columns, `UNIQUE (symbol, run_id, expiry_date)`, **11,795 rows** covering 2026-05-25 → 2026-09-18. | `sql/2026-09-22_s80_gex_pin_maxpain_history.sql` |
| `backfill_pin_maxpain_runs(text, timestamptz, timestamptz, integer DEFAULT 20)` | Chunked populator reproducing `v_gex_strike_pin_zone`'s recursive τ walk **exactly** — `gex_cr > 0`, `abs(strike - spot)` tie-break, τ from `get_parameter_num('pin.tau.'||symbol)` falling back to 0.3, and `peak_pin_strike` as the argmax **within the walk rows**, not within the band. | `sql/2026-09-22_s80_backfill_pin_maxpain_runs.sql` |

**Why the table exists at all.** `v_gex_strike_pin_zone` is **latest-run scoped by ADR-021** — its recursive walk crossed the PostgREST 8 s ceiling at 1.06M rows — so the pin band and `peak_pin_strike` **cannot be read historically from the view under any predicate**. This is the caveat §S69 warned would have to be paid eventually: *"historical pin/accel study is no longer possible by selecting a past `ts` out of the live view — it needs a parameterised function or a separate `_hist` view."* S80 paid it with the function plus the table.

**Gate:** reproduced the live view on 2026-09-18 for both symbols with all four of `peak_pin_strike` / `pin_lower` / `pin_upper` / `n_strikes` identical, then backfilled **11,795 / 11,795 runs, zero failures**.

**A superseded sibling was DROPPED, not kept as a spare.** `backfill_pin_maxpain(text, date)` computed before `ON CONFLICT` could discard and timed out. A second callable path into one table is a hazard, not redundancy — **ADR-025 *Consequences*** rules it dropped, and it was.

**Rule 10 is NOT discharged for the table.** Its DDL is committed, which satisfies ADR-025 D2 clause 4; a new table is schema-affecting and still owes its own ADR — **TD-S80-NEW-7**. Committing DDL and ratifying a schema are different obligations.

### S80.C — two production scripts patched

| Script | Change | Notes |
|---|---|---|
| `compute_gamma_metrics_local.py` | `infer_expiry_date()` now **raises** when option rows carry more than one expiry, instead of returning `min()` of a set it assumed was a singleton. Closes **TD-S79-NEW-12**. | The single-expiry invariant previously held only as a **property of the data**, never as a statement in the code. The guard converts silent corruption into a crash — which is why it shipped **before** the ingest change below, and not after. |
| `ingest_option_chain_local.py` | Module-level `EXPIRY_DEPTH = {"NIFTY": 1, "SENSEX": 1}` and `select_expiries()`, plus an **appended** extra-expiry pass before the completion print, guarded by `if _depth > 1:`. | **Stage 0 is inert by construction and was then observed inert.** W1's path is untouched; the stdout `Run ID:` contract and ENH-71's `record_write` stay bound to W1 alone. **Capture depth shipped as a constant, not as the `ingest.n_expiries.{symbol}` parameter ADR-025 ruled** — a parameter read that fails *open* would raise depth silently on a cycle whose consumers assume one expiry, which is exactly what the guard above now crashes on. Reason and the condition for moving it are in **ADR-025 Amendment A §A1**. |

**The spec claim this refutes.** `option_chain_snapshots` holds **one expiry per cycle across all 2,923 cycles ever written** (`min = avg = max = 1`, `cycles_multi_expiry = 0`). `ingest_option_chain_local.py:327` returns the full ladder the vendor sends and **`:365` discards it, uncommented**. The parity spec's *"full expiry ladder per cycle"* was never true — **no regression occurred; the capability never existed.**

**Depth measured on the vendor tier, not assumed.** Day-level `hist_option_bars_1m` holds **21** expiries; S78's per-minute 14 was a subsample. NIFTY: W1 67.8 % · current monthly 18.8 % · W2 5.2 % · **Dec quarterly 3.4 %** · **W3 0.47 %**. SENSEX: W1 **97.25 %** · W2 2.65 % · monthly 0.089 %. **The selection rule matters more than the count** — chronological `[0:4]` yields 92.28 % on NIFTY *and no curve*, four points inside three weeks, because slicing takes W3 and misses the December quarterly.

### S80.D — three new scripts committed

| Script | Purpose | Scheduled? |
|---|---|---|
| `scripts/backfill_pin_maxpain.py` | Drives `backfill_pin_maxpain_runs()` in 20-run chunks with retry. **Byte-identical to the run that produced the 11,795 rows** (`sha256 453f1be8…`). | **No.** One-shot. It **hardcodes the window 2026-05-25 → 2026-09-18**, so re-running it extends nothing — extending the history means editing the window. |
| `scripts/probe_s80_expiry_guards.py` | AST-loads both patched guards and asserts 14 properties of them without importing the modules. | **No.** Run after touching either guard. |
| `scripts/patch_s80_td_s79_new_12_infer_expiry.py`, `scripts/patch_s80_adr025_expiry_depth.py` | The two canon-v3 patch scripts, kept on disk for the evidence trail with their `_PRE_S80` backups. | **No.** Single-use. |

### S80.E — recorded rather than asserted

**Stage 0's inertness is observed, not inferred.** 2026-09-22 08:53 IST: `grep -c "S80 extra expiries"` on `cron.log` = **0**, paired with a row-side count that *can* fail — `max_exp = 1` on both symbols at **3 runs each**, first rows **08:40:06 / 08:40:05 IST**, six `INGEST OPTION CHAIN COMPLETED` lines. **The zero alone would have been worthless**: it reads 0 just as readily on a day the ingest never ran, which is the CANNOT-FIRE shape this house treats as a non-check.

**The −0.4σ gap is a finding, not a feature of the build.** Across 11,795 runs the pin↔max-pain gap holds medians **−0.32 to −0.66σ across both symbols, every DTE and every session hour**, never changing sign — max pain sits systematically **below** peak gamma. Exact strike coincidence runs **1.2–5.4 %** everywhere **except NIFTY at 0 DTE, 13.9 %** (164 / 1,182), while **SENSEX at 0 DTE is NOT elevated (3.4 %)** — so this is *NIFTY expiry day*, not expiry day generically, and grid granularity cannot explain it because the grid does not change with DTE. `max_pain_in_pin_band` is **non-selective** at 20.8–42.1 % and does **not** rank the same cells as exact coincidence (**TD-S80-NEW-3**).

**Whether that coincidence predicts anything is UNANSWERED by design.** It is a conjunction question governed by parity-spec §5 and **ADR-009** — pre-registration, target and success criterion written before the first query. **ENH-97** is the standing warning: chi-sq 1.56, p ≈ 0.30 on 1,968 signals, with a salvage test that failed on power. n = 164 is enough to run it properly and not enough to run it casually.

**No consumer reads either new view.** Neither Marketview nor the Pine overlay was wired this session, so the ADR-023 recency-floor obligation on the *consumer* side is undischarged for them — as it still is for ENH-120/121/122. Under ADR-025 D2 clause 3 that is precisely why **BUILT = 2 of 14** and why the next board move is rendering rather than building.

**The `## Update log` table remains frozen at Session 67** — TD-S73-NEW-10, recorded by S73, S74 and S76 and **not fixed here either**. Repairing it means sourcing six sessions of entries, which is a separate edit.

*System Map updated Session 80, 2026-09-19/22 (§S80 — `v_gex_max_pain` (ENH-123) and `v_gex_pin_maxpain` (ENH-124) applied to the live database, both **off-spec and parked as L19 per ADR-025 D5**, neither counted toward parity; `gex_pin_maxpain_history` + `backfill_pin_maxpain_runs()` built because ADR-021's latest-run scoping makes the pin band unreadable historically from the view — the caveat §S69 recorded, now paid — gated by exact reproduction of the live view on 2026-09-18 and backfilled 11,795/11,795 with zero failures; superseded `backfill_pin_maxpain(text, date)` **dropped** rather than kept as a spare; `compute_gamma_metrics_local.py`'s `infer_expiry_date()` now raises on multi-expiry input, closing TD-S79-NEW-12, shipped **before** the ingest change because it converts silent corruption into a crash; `ingest_option_chain_local.py` gains an appended, `if _depth > 1:`-guarded capture-depth scaffold at **stage 0, depth 1**, observed inert at 08:53 IST the following morning by a paired check rather than by a grep that cannot fail; the spec's *"full expiry ladder per cycle"* refuted at **one expiry across all 2,923 cycles ever written**, with `:327` returning the ladder and `:365` discarding it; and the **−0.4σ** pin↔max-pain constant recorded over 11,795 runs with its one elevated cell isolated to NIFTY 0 DTE. `gex_pin_maxpain_history` **still owes its Rule 10 schema ADR — TD-S80-NEW-7**; committing DDL satisfies ADR-025 D2 clause 4 and not Rule 10. **NO cron, systemd unit, token path or Local↔AWS boundary changed by this work** — but the session did change topology: the **2026-09-22 disk-full access lockout** resized the root volume **8 GiB gp2 → 30 GiB gp3**, widened the logrotate scope, discharged the S71 kernel risk and left the feed needing a manual start, so **Deployment Topology carries a full §S80** and this section is the database half only. The `## Update log` table remains frozen at Session 67 — TD-S73-NEW-10, still not fixed here.) Previous: Session 79, 2026-09-15/16 (§S79).*

---

## §S81 — Session 81: six views touched, a read-only role that reads 57 tables as empty, and a max-pain clock removed rather than deferred (2026-09-22/23)

**Six views new or changed, one new database role, and no schema change to any base table.** No table was created, altered or dropped this session; every object below is a view, a grant, or a policy.

### §S81.1 — The six views

| view | change | ENH | evidence |
|---|---|---|---|
| `v_gex_strike_rank` | **NEW** — L12 ranked leg; strikes ordered by `abs(gex_cr)` within the latest run, signed value carried | **ENH-125** | `EXPLAIN` 11.8 ms exec / 12.2 ms plan, 618 shared hit / 7 read, **no Seq Scan**; 251 scoped → 84 removed by `gex_cr <> 0` → 167 ranked. `sql/2026-09-22_s81_v_gex_strike_rank.sql`, commit `4fcd740` |
| `v_gex_net_gamma_river` | **NEW** — L14; one daily net-gamma value per symbol over 90 days, with `dte` and `session_complete` | **ENH-126** | `EXPLAIN` 54 ms, Seq Scan on `gamma_metrics` (11,280 scanned / 10,170 kept). A seq scan is correct at this size; the predicate exists for when it is not |
| `v_oi_rotation_since_open` | **NEW** — L13 live leg; per-strike OI change from the session anchor, with `is_fresh` | **ENH-127** | `EXPLAIN` **24.7 ms**, index seeks throughout, **no full scan** |
| `v_max_pain_by_strike` | **CHANGED TWICE** — expiry scoping, then a `latest_ts` retrofit | **ENH-128** (registered retroactively) | see §S81.2 |
| `v_gex_strike_walls` | **COMMENT ON VIEW applied** (body unchanged) | ENH-120 | stored length **1449** |
| `v_gex_concentration` | **COMMENT ON VIEW applied** (body unchanged) | ENH-122 | stored length **1951** |

The two comment-only changes are `sql/2026-09-22_s81_comment_on_view_strike_disambiguation.sql`, commit `dc2e6b5`. **A published expectation of 1451 for walls was wrong** — it was taken from the source literal and double-counted the two `''` escapes; **stored = literal − 2**.

**All four S81-authored SQL files ship `COMMENT` and `GRANT` as LIVE statements**, so `sql/` matches the database for those objects. That is not true of the three S79 files, where `COMMENT` is present in `sql/` and absent live while `GRANT` is commented out in `sql/` and present live — **TD-S81-NEW-5**, and the reason this became a rule.

### §S81.2 — `v_max_pain_by_strike`: a clock removed, not deferred

**Before:** whole view **3,396 ms** cold; `latest_ts` alone **3,260 ms** — an Index Only Scan over **all 1,336,714 rows**, 145,354 heap fetches, 14,240 shared read. **Not a seq scan — a full-index scan**, cheaper but still O(table).

**After the S72 FIX 2 recursive symbol skip-scan + `CROSS JOIN LATERAL` probe:** whole view **140.9 ms**; `latest_ts` **0.18 ms**, `Index Cond (symbol = s.symbol)`, rows=1 per symbol, **1,146 shared hit and 0 reads**.

**The projection that made it urgent:** only `latest_ts` scaled with table size, ~136 ms was fixed, so `3260k + 136 = 8000` gives ~3.22M rows — **~28 days** at ~68k rows/day with pg_cron jobid 19 disabled. **A warm cache is much faster, so it would have presented INTERMITTENTLY first** — cold reads failing while warm ones pass, which is harder to diagnose than a clean break.

**The residual is a different quantity.** 140.9 ms is almost entirely the `pain` CTE's within-symbol strike × strike cross product — **O(strikes²) per snapshot, bounded by CHAIN WIDTH and independent of table growth.** Re-measured live 2026-09-23 at **161.5 ms** on a wider chain (110,240 join rows against 94,112), which is that axis behaving as predicted rather than a regression.

**The view now emits 12 columns** — `symbol, candidate_strike, total_pain, max_pain_strike, side, ts, expiry_date, dte, n_strikes, snapshot_age_min, stale_floor_min_used, is_fresh` — measured against the live object. That closes **both** halves of TD-S80-NEW-10, not only the expiry half.

**`sql/v_max_pain_by_strike.sql` had never existed** before this session: absent from disk, `git log --all` empty for the path. From S40 to S81 the object lived in the live database only. Baseline captured verbatim at `cebcc03` **before** either change, so both land as reviewable diffs.

### §S81.3 — `merdian_ro`: a read-only role, and the 57 tables it reads as empty

**New database role `merdian_ro`** — LOGIN, and nothing else. Measured, not assumed: `rolsuper` / `rolcreaterole` / `rolcreatedb` / `rolbypassrls` / `rolreplication` **all false**; **0 of 233** public relations carry INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES or TRIGGER; SELECT on **231**. The two it cannot read are `system_config` and `dhan_auth_tokens`, both returning `permission denied` through the real connection.

**The limitation is the part that matters to a future reader.** `rolbypassrls = false` and this project's RLS policies are written `TO anon`, so **a role matching no policy gets an empty result set, not an error.** **57 tables read as silently empty** — including `signal_snapshots`, `ict_primitives`, `ict_primitive_outcomes`, `script_execution_log`, `merdian_parameters`, `market_breadth_intraday` and `gex_pin_maxpain_history`, i.e. most of what a verification query wants. Operator added `merdian_ro_select` policies to `gamma_metrics` and `gex_strike_snapshots`; the rest stand. **Read a zero from any of them and check TD-S81-NEW-16's list before believing it.**

**`option_chain_snapshots` has RLS off** and reads normally, which is what allowed the S81 diagnoses that depended on it.

### §S81.4 — Privilege state changed across the whole `public` schema

Operator applied, verified in-database: `REVOKE ALL` on `system_config` and `dhan_auth_tokens`; `REVOKE INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER ON ALL TABLES IN SCHEMA public`; and **`ALTER DEFAULT PRIVILEGES`**, which is the clause that closes the mechanism rather than the instances. Post-state: `relations_with_anon_non_select = 0`. **Before**, `anon` held privileges beyond SELECT on **211** relations and ~100 tables had RLS off. Full account in `CASE-2026-09-22-anon-privilege-exposure.md`.

### §S81.5 — `option_chain_snapshots` catalogued properly for the first time

`merdian_reference.json` carried a correct 21-column name list from S75 and **no index list, no types, and a `constraint` field that was factually false**. Now recorded: 21 types, the **six index definitions** (not names), size (**1,393,290 rows / 1,376 MB**, ~68k/day), RLS state, and the depth-2 reader rule. **Two index traps are now written down**: `idx_ocs_symbol_created_at_desc` is on **`created_at`, not `ts`** — valid for the symbol skip-scan only — and `idx_ocs_ts_symbol_expiry` has `symbol` **second**. TD-S81-NEW-18.

*System Map updated Session 81, 2026-09-23 (§S81 — three new views, one changed twice, two comment-only; the `merdian_ro` role and its 57-table blind spot; a schema-wide privilege change; and `option_chain_snapshots` catalogued with indexes and types for the first time). **No base table was created, altered or dropped.** **The `## Update log` table remains frozen at Session 67 — TD-S73-NEW-10, now recorded by S73, S74, S76 and S81 and still not fixed here**, for the same reason: repairing it means sourcing seven sessions of entries and is a separate edit.*

## §S82 — Session 82: a scheduled health check that was never scheduled, a resolver built on the rule engine, and two verification arms that disagreed

**`scripts/eod_health_check.py` is MANUAL-ONLY.** Measured: no crontab line, no
systemd unit, no timer, no invocation in `deploy/` or `bin/`. Its docstring asserts
a schedule **twice** (`:29`, `:127-129`) and that claimed 00:45 UTC runtime is the
**stated justification** for `resolve_cron_log()`'s whole mtime-and-size design. The
logic is correct; its premise is unfounded. ADR-025 D2 clause 2 — a computed verdict
reaching an exit code no consumer reads. Filed **TD-S82-NEW-3**, specced **ENH-129**.

**`core.trading_calendar_gate.previous_trading_day()` (new, `29bc83e`/`25f9d1b`).**
Resolves the previous OPEN trading day from the **V18E rule engine**, not the
database — `trading_calendar.json` is the seeder's own source of truth (Rule 18) and
`_resolve_absent_day` already defers to it. Three consequences: it is **offline by
construction**, so `--resolve-only` issues no query; the path an offline test
exercises **is** the path cron runs; and it works with no credentials. Returns
`(date_iso, provenance)` — `rule-engine` / `fail-open:import` / `fail-open:error` /
`fail-open:exhausted` — and the caller **prints the provenance**, because an
unreported fail-open is the silent lie the contract exists to prevent.

**Special sessions are excluded defensively** (`25f9d1b`). Not because the check
failed, but because it **passed for the wrong reason**: `get_session_config_for_date`
returns on Rule 1 (weekend, `:196-208`) before reaching Rule 3 (special session,
`:230`), so a Sunday Muhurat reads `is_open=False` and was skipped by accident.
Proven both ways against a simulated repaired engine — **WITHOUT** the guard
`previous_trading_day('2026-11-10')` → **2026-11-08**; **WITH** it → **2026-11-06**.
Filed **TD-S82-NEW-4**; the engine itself is **deliberately unfixed** (reordering it
amends ADR-020, so it is not a bug fix under Rule 10).

**The access matrix was measured per relation, not assumed.** `ro_select AND (NOT
relrowsecurity OR ro_policy)`. `gamma_metrics` and `gex_strike_snapshots` are RLS-ON
but carry `merdian_ro_select … USING (true)` and are **fully readable**; a claim that
they were a *partial* blind spot was **withdrawn** on reading the policy text. Three
relations are **silently blind** (`script_execution_log`, `market_breadth_intraday`,
`market_spot_session_markers` — `anon`-only policies) and two are **loudly denied**
(`system_config`, `dhan_auth_tokens` — no SELECT privilege at all). **Silent zero and
loud denial are different failure modes and only the first can be mistaken for data
loss.**

**L9 stage-1 two-armed test on `v_max_pain_by_strike` (TD-S80-NEW-1 stage 1) —
SENSEX PASS, NIFTY no-test.** One statement, so every arm reads one MVCC snapshot.
Precondition (two expiries at the view's own `ts`) held on both symbols. **SENSEX:**
arm (a) 0/0, arm (b) **196/196** — every row differs, and the pre-fix baseline picks
max-pain **71400 against the correct 73800, a 2,400-point error.** First live
demonstration of TD-S80-NEW-10. **NIFTY:** arm (b) **0/0**, so arm (a) passed
vacuously. The mechanism is measured, not guessed: W2 (2026-10-06) holds **230
strikes, all a subset of W1's 268**, **zero** W2-only strikes, and at **zero** shared
strikes does W2 win the baseline's `max()` on either side — W1 peak OI **19,132,360**
against W2's **1,956,955**, 9.8×. The defect is armed on NIFTY and cannot fire while
W1 dominates pointwise. **Stage 1 is HALF-VERIFIED**; the NIFTY arm needs a near-0-DTE
day — **2026-09-29**.

---

## §S83 — Session 83: three parity views on the live chain, one of them independent of a scalar it resembles (2026-09-24/25)

Three views added to the live database, **no production Python changed**. All three are scoped to
the **latest ts per symbol** by the ADR-021 pattern — a recursive skip scan for the symbol list,
then `CROSS JOIN LATERAL (… ORDER BY ts DESC LIMIT 1)` — and **none orders by `created_at`**,
because ingest computes one `snapshot_ts` per cycle and reuses it while `created_at` is a DB-side
default that runs later for the extra-expiry pass (S81, `89bc83e`).

| View | ENH | Relations read **by the view body** | Grain | Cols | Latency |
|---|---|---|---|---|---|
| `v_iv_term_structure` | ENH-130 | `option_chain_snapshots`, `trading_calendar` | (symbol, leg) | 17 | — |
| `v_gex_repriced_flip` | ENH-131 | `option_chain_snapshots`, `index_futures_snapshots` | (symbol) | 18 | 122.9 ms |
| `v_iv_surface` | ENH-132 | `option_chain_snapshots` | (symbol, ts, expiry_date, strike) | 21 | 28.1 ms |

The column says **view body** deliberately. A `FROM`/`JOIN` grep over the three files also returns
`v_iv_term_structure` (from L10) and `pg_depend`/`pg_rewrite` (from L3), and **every one of those
sits inside a commented Section 4 verification block** — L10 `:320`/`:324`, L3 `:398`/`:399` — not
in any view. **No view reads another view, and none reads `gex_strike_snapshots`**: L3 builds its
leg set from `option_chain_snapshots`, the same table it reprices.

**`v_iv_term_structure` (L9)** — one row per listed expiry in the latest cycle, carrying ATM IV,
the spread against the front leg, the forward volatility implied between adjacent legs, and the
term slope. `leg` is a `dense_rank()` over `expiry_date`, so leg 1 is the front and numbering is
gapless. `trading_calendar` is read only for `dte_sessions`, and **returns NULL beyond the seeded
horizon** rather than a short count (ADR-020: an absent row is not a verdict).

**`v_gex_repriced_flip` (L3)** — one row per symbol. It reprices the front-expiry chain with
Black-Scholes gamma from each strike's own IV, sweeps 201 points across ±10 % of spot, and
publishes the sign change nearest spot. It is the only one of the three that reads a second
**market-data** table: `index_futures_snapshots`, for the session-median futures carry used as
`r`, over a window running 09:20 IST through the snapshot ts with **no look-ahead**. (L9 also
reads a second relation, `trading_calendar`, but that is a calendar, not a price series.) **It
neither reads nor writes `gamma_metrics.flip_level`** (ADR-025 B7) — the two are independent
measurements of one idea and may disagree, and per TD-S79-NEW-17 the existing column is not even
one construction.

**`v_iv_surface` (L10)** — a strike × expiry mesh with **no fitting, no interpolation and no
moneyness cut**. `iv` is the OTM side (put below spot, call above); both raw sides and their
difference stay published so the convention is auditable per row. Four of its CTEs are marked
**`AS MATERIALIZED`**, which is load-bearing rather than cosmetic: inlined, its ranking CTE ran
once per output row and the view took **2,715 ms**.

**dte-0 behaviour DIFFERS BY VIEW and must not be generalised.** Verified per file, not assumed:

- **L9 does NOT skip.** `SKIPPED_EXPIRY` appears **0 times** in its file. A dte-0 front leg is kept
  with all its values and carries `front_is_0dte = true`, a **display flag only** — no rows are
  dropped and there is no fallback. The COMMENT records why: term slope on an expiry-day front leg
  is dominated by expiry mechanics and is not comparable to a normal-day reading, which is a
  statement about interpretation rather than a reason to withhold the number.
- **L3 skips outright.** A dte-0 symbol returns `status = 'SKIPPED_EXPIRY'` with `flip` NULL. Per
  S62, expiry-day 0-DTE gamma exposure is numerically unreconstructible, so it is marked and never
  floored.
- **L10 skips partially.** A dte-0 leg carries `leg_status = 'SKIPPED_EXPIRY'` with `iv`,
  `iv_over_atm`, `leg_atm_iv` and `leg_skew_98` withheld, while **`ce_iv` and `pe_iv` are KEPT** so
  the degradation stays inspectable.

**Genuinely shared conventions.** `NULLIF(iv, 0)` in all three — the feed encodes absence as zero,
measured at **0 NULLs against 20–134 zeros per side per leg**. `COMMENT`, `REVOKE` and `GRANT` ship
as **live statements** in `sql/` (TD-S81-NEW-5), and the anon path was verified by `SET ROLE anon`
rather than by object existence.

## §S88 — Session 88: the parity layers carry no history, two of them refuse on the cohort they were built for, and the Marketview header reads a close two sessions old (2026-10-01/02)

**The layers cannot answer a historical question as shipped.** **Eleven of twelve per-cycle parity
views return exactly ONE distinct `ts`** — measured per view, not inferred from the view text
(`scratch/s88_move/part5_depth.out`). Only `v_gex_net_gamma_river` carries history, 30 days. Any
base-rate question must therefore either persist the layer outputs (ENH-133) or parameterise the
shipped bodies (ENH-134); the two are **alternatives, not a sequence**.

**The as-of pattern that works, and its gate.** One added line inside each `latest` CTE lateral —
`AND <alias>.ts <= :'AS_OF'::timestamptz` — diff **1 added / 0 removed** on all six bodies tried,
and **no metric reimplemented**, so there is no hand-written parity claim to defend. The gate is
three computed conditions: parity sha equal at the view's own `ts`, a **control** at a different
AS_OF proving the parameter is not inert, and the returned `ts` compared **by column name**. All
six ADMITTED. **A parity test at the view's own `ts` is not sufficient on its own** — it cannot
detect a `now()`-dependence, so a wall-clock scan is part of the gate (0 hits, and **0 non-builtin
function names**, so none can hide in a UDF).

**§S88.1 — dte-0 behaviour: this session re-measured what §1965-1976 already records.** L3
`v_gex_repriced_flip` refuses wholesale (`:232`); L10 `v_iv_surface` **partially** (`:131`),
keeping `ce_iv`/`pe_iv`; L9 does not refuse at all. The S88 grid confirms all three. **What S88
adds is only the consequence:** on a six-day expiry cohort L3's `flip` and L10's `leg_skew_98` are
NULL on **all 90 cells**, so neither can contribute to an expiry-day question — and L9's 60 NULL
`term_slope` cells are the **single-expiry chain** of the four earlier days, not a skip.

**§S88.2 — `market_spot_snapshots` session shape, measured.** The in-session series ends
**15:15:04**; the **15:25–15:45 window is empty (0 rows)**; the only post-close row is **16:00:04
`dhan_idx_i`**, whose value equals `index_futures_snapshots.spot_price` on its 16:00:06 row for
both symbols. There is **no 15:29 or 15:30 row**, which is the same absence TD-S74-NEW-5 records as
making `close_1530` unobtainable. Consequence: **the earliest settled close available is 16:00**,
which is why TD-S88-NEW-1 cannot be fixed by moving the 16:10 cron earlier.

**§S88.3 — the markers writer is scheduled, and the inventory had omitted it.** `crontab -l` line
24 runs `build_market_spot_session_markers.py` at **16:10 IST Mon–Fri**; a second line shares
`40 10 * * 1-5` for `run_equity_eod_until_done.py`. `merdian_reference.json` `aws_cron` carried
only the second, and that omission was read mid-session as a contradiction with the S60
`change_log` before `crontab -l` settled it (D.44.7). The entry is now added.

**§S88.4 — `open_0915_spot` is the 09:16 bar's close.** Proven by comparison rather than by
matching digits: `spot = ohlc_close` on 4 of 4 of those bars, `spot = ohlc_open` on 0 of 4, and
`ohlc_open <> ohlc_close` on all 4 so the test was not vacuous. `get_open_0915`'s window is
09:15:00–09:18:00 (`c9c2ab3`, S60) and no 09:15 row exists. `gap_open_pct` is therefore computed
off that close. Whether that is intended is **open**.

**§S88.5 — three tables are unreadable by every non-bypass role.** `gex_pin_maxpain_history`,
`participant_oi_daily` and `fii_dii_cash_daily` have RLS on and **ZERO policies**, against
`reltuples` of **10,930 / 1,630 / 33**. TD-S81-NEW-16 assumes policies exist and are `TO anon`, so
its blanket-`merdian_ro` fix would not make these readable by Marketview either. **Latent, not
live** — no `meridian-connect` reader exists for any of the three.

**What the session set out to measure, and did not find.** Across six SENSEX expiry days × fifteen
15-minute buckets, with **90/90 spine cells and 540/540 layer cells** admitted on exact `ts`
equality, **2026-10-01 was not distinguishable from the other five before 12:15** — below the
chance line on scale-free levels (34 vs 36) and five above on within-day changes (38 vs 33).
**2026-08-27 scored highest in both** and its in-session range is **547.15 pts, rank 5 of 17**.
The scoring excludes price levels, which rank by index level rather than behaviour, and excludes
the change in a spot-re-anchored OI window, which compares different strike sets. **Negative
result, recorded as such.**

---

## §S89 — Session 89: five new files for a table that does not exist yet, two views authored against a go/no-go that is still undecided, and a serving layer brought under version control (2026-10-03/04)

**No production Python changed. No DDL applied. Nothing under `~/meridian-engine` was run.**
Everything below is either committed-and-unexercised or committed-and-unapplied, and each row says
which.

### S89.1 — new code, ENH-133 / ADR-030

| File | Role | State |
|---|---|---|
| `core/pin_state.py` | **The pin-state machine's single home.** NO PIN / SHIFTING / STABLE / LOCKED plus `held_for_cycles` carry-forward. Imported by both the writer and the reconciler; **neither re-implements it** | COMMITTED `0d0fb3f`. **Never run against a live table** — `gex_cycle_history` does not exist until 2026-10-05 |
| `write_gex_cycle_history_local.py` | ENH-133 per-cycle writer. One row per `(symbol, expiry_date, ts)` at the 5-min γ cadence, both expiry legs, **write-and-flag** | COMMITTED `0d0fb3f`. **Orchestrator hook is a DIFF, not applied**: `patches/2026-10-03_s89_orchestrator_gex_cycle_history_step.diff` |
| `reconcile_gex_cycle_history_session_local.py` | EOD reconciler — settles the three-state session gate once the day is complete | COMMITTED `0d0fb3f`. **NOT scheduled; no cron line exists** |
| `acceptance_enh133_local.py` | Acceptance suite, spec §5. Coverage is a **ratio against the γ clock's own distinct `ts`**, never a row count (TD-S54-NEW-1 guard) | COMMITTED `0d0fb3f`. **Not yet run** |

**Reading the four together:** the chain is complete and **entirely unexercised**. The first real
information about it arrives on 2026-10-05, and nothing before then should be read as validation.

### S89.2 — new SQL, all AUTHORED-NOT-APPLIED

| File | Object | Applies |
|---|---|---|
| `sql/2026-10-03_s89_gex_cycle_history.sql` | table `gex_cycle_history` | Mon 2026-10-05 ≥ 16:00 IST, **against ADR-030** |
| `sql/2026-10-03_s89_seed_pin_state_params.sql` | 8 `pin_state.*` keys into `merdian_parameters` | with the table. By **dated migration, not a CLI** — the ADR-016 write path does not exist (**TD-S89-NEW-2**) |
| `sql/2026-10-03_s89_v_gex_greeks_l2.sql` | views `v_gex_greeks_l2_strike`, `v_gex_greeks_l2_net` | same window, **badged PROVISIONAL — T1 pending 10-07**, with a **pre-committed DROP** if that arm refuses |

Pre-apply EXPLAIN on the two views, run **inline as queries with no object created**: strike
**210.280 / 186.476 ms**, net **157.714 / 191.610 ms**, `CTE Scan on gate` at **`loops = 1`** in
both plans. Two rejected gate shapes measured **11,040 ms** (Seq Scan) and
**26,424 ms** (490 loops) — both over the PostgREST 8 s ceiling, **the ADR-021 failure reproduced
inside the file's own first draft**.

### S89.3 — the serving layer enters version control

`deploy/nginx/marketview.conf` (live, sha256 `7a4e5ac7…`) and
`deploy/nginx/marketview.PRE_PORT80_20261004_0400` (pre-change, `b68e266c…`) are now tracked, each
verified byte-identical to its host counterpart by `cmp`. **Until S89 the nginx config existed only
on the host** — the same "one `DROP` from unrecoverable" shape ADR-025 D2 clause 4 names for views,
on a file that decides whether the board is reachable at all. Runbook:
`docs/runbooks/runbook_nginx_port80_hardening.md`.

### S89.4 — what did NOT change, stated because the session looks larger than it is

No table, view, function or index exists today that did not exist at S88. No orchestrator step was
added — the hook is a diff. No cron line, no systemd unit. `gamma_metrics`,
`gex_strike_snapshots` and `option_chain_snapshots` are untouched. **The only live change this
session made to a running system was to nginx** (§S89.3), and that removed a surface rather than
adding one.

## §S90 — Session 90 / AM-1: the spine — contracts, a status table, a readable ledger and closed days as rows (2026-10-05→06)

Architecture recorded in **ADR-031**; progress in `docs/research/s90_agentic/agentic_layer_roadmap_S90.md` (§3 tracker). This section maps what now exists; it does not restate the ADR.

| Component | Kind | Writes | Reads | Status |
|---|---|---|---|---|
| `data_contracts` (14 products) / `product_lineage` (12 edges) | tables, RLS + `merdian_ro` policy | SQL editor | contract runner | LIVE |
| `check_contracts_shadow.py` | script, cron `*/5 3-10` | `cycle_health`, one ledger row per run | contracts, the products, `trading_calendar` | **SHADOW** — nothing consumes its output yet |
| `cycle_health` + `v_cycle_health_daily` | table + view | the runner | `merdian_ro` | LIVE (SLO clock from 2026-10-06) |
| `gex_cycle_history` (ADR-030) | table, front leg only (S90-B) | `write_gex_cycle_history_local.py` via the runner; reconciler at 16:25 IST | none yet | LIVE from 2026-10-06 09:15 |
| `script_execution_log` + `kind/run_id/product/status` | the one ledger (ADR-031 D7) | `ExecutionLog` in every writer incl. the runner | `v_run_ledger_daily`, `v_run_trace`, `v_provenance_coverage_daily` | LIVE |
| `get_parameter_num(key, as_of)` | function | — | replay / as-of reads | LIVE; no consumer yet |
| `trading_calendar` closed-day rows | data | `seed_trading_calendar.py` (now writes closed days), belt rows 10-20 / 11-10 | `core/trading_calendar_gate.py`, now also from the chain ingest and spot capture | LIVE |
| `build_wcb_snapshot_local.py` | writer change | WCB from live `market_ticks` LTP over the prior close | — | LIVE, validation 2026-10-06 09:30 |
| `ingest_equity_eod_local.py` / `run_equity_eod_until_done.py` | writer changes | IST dates; one full lap per sweep | — | LIVE |
| `tests/golden/` (6 days) | fixtures, 20 MB in git | — | replay / R1.6 / R2.1 | FROZEN; not yet in the deploy path |

**Lineage now declared, not implied:** a product's status is the worst of its own and its required inputs', so the WCB case (fresh `ts`, stale inputs) reads STALE from the first cycle once a consumer reads `cycle_health`.

## §S95 — Session 95: two views and a board group, no host or schedule change (2026-10-11)

Doc Protocol v5: a table of what changed, no narrative. Detail: ENH-140 (Resolved mirror), ENH-141, ENH-142; `docs/research/s92_parity/rulings_s95.md`.

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `v_dex_repriced_zero` (ENH-141) | view, owner privileges | `option_chain_snapshots`, futures carry (as ENH-131) | Marketview Flows tab (S\* tile, dotted ladder rule); `anon`, `merdian_ro` | LIVE 2026-10-11 |
| `v_oi_since_preopen` (ENH-142) | view, owner privileges | `option_chain_snapshots` | none yet (P7); `anon`, `merdian_ro` | LIVE 2026-10-11 |
| Marketview Flows tab, DEX group | frontend (`meridian-connect` `392256a` → `858cb46`) | `v_dex_standing_book`, `v_dex_repriced_zero` | operator | LIVE; backups `/var/www/marketview.bak-13b1410`, `.bak-392256a` |
| `tests/test_p3a_invariants.py` | offline test, `run_offline.sh` step 12/12 | golden days | out-of-hours suite (rule 23 / S95-A) | LIVE in the suite |
| `v_oi_prev_close_snapshots` | view (S37 scaffold) | — | — | unchanged; **not** the previous-close read path (§D.49.10) |

## §S96 — Session 96: three views live, one view re-pointed, a sidecar authored, no host change (2026-10-12)

Doc Protocol v5: a table of what changed, no narrative. Detail: ENH-143, ENH-144, ENH-145; `docs/research/s92_parity/rulings_s96.md`.

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `v_dex_flow_vs_book` (ENH-143) | view, owner privileges | `v_dex_standing_book`, `v_oi_since_preopen`, `option_chain_snapshots` (guard, badge) | Marketview Flows tab (DEX bricks, badge); `anon`, `merdian_ro` | LIVE 2026-10-11/12 |
| `v_gex_greeks_l2_leg` | view (ENH-98 per-leg base) | as the S89 L7/L8 body | `v_gex_greeks_l2_strike`, `v_delta_drift_flow_vs_book`; `merdian_ro` (no anon) | LIVE 2026-10-12 |
| `v_gex_greeks_l2_strike` | view, body re-pointed | `v_gex_greeks_l2_leg` | unchanged (`v_gex_greeks_l2_net`, board) | LIVE, output bit-for-bit (C5) |
| `v_delta_drift_flow_vs_book` (ENH-144) | view, owner privileges | `v_gex_greeks_l2_leg`, `v_oi_since_preopen` | Marketview Flows tab (Δ tile bricks); `anon`, `merdian_ro` | LIVE 2026-10-12 |
| `p3b_invariant_checks` + `p3b_sweep()` + `pg_cron` `p3b_invariants` (ENH-145) | table, function, schedule | `gex_strike_snapshots`, `option_chain_snapshots`, `gamma_metrics` | none (shadow); `merdian_ro` | **AUTHORED, apply owed** |
| Marketview Flows tab | frontend (`meridian-connect` `858cb46` → `62f5c55` → `c81b700` → `804d684`) | + `v_dex_flow_vs_book`, `v_delta_drift_flow_vs_book` | operator | LIVE; backups `/var/www/marketview.bak-858cb46`, `.bak-62f5c55`, `.bak-c81b700` |

## §S97 — Session 97: a sidecar applied, an index, two alerting paths fixed, no host change (2026-10-12 → 10-23)

Doc Protocol v5: a table of what changed, no narrative. Detail: TD-S97-NEW-1 / -2 / -7 / -20, ENH-145; `docs/research/s92_parity/rulings_s97.md`.

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `p3b_invariant_checks` + `p3b_sweep()` + `pg_cron` `p3b_invariants` (ENH-145) | table, function, schedule `*/5 3-10 * * 1-5` UTC | `gex_strike_snapshots`, `option_chain_snapshots`, `gamma_metrics` | none (shadow); `merdian_ro` | **LIVE 2026-10-12**; writes heartbeat rows on closed days too (calendar-blind) |
| `idx_gss_ts` on `gex_strike_snapshots (ts)`; `ts` statistics target 1000 | index, column statistics | — | the planner (P3b, any day-range reader) | LIVE 2026-10-12 (S97-F / S97-G) |
| `trading_calendar` | 13 closed-day rows 2026-08-24 → 10-04 | — | holiday gates | backfilled (S97-E) |
| `data_contamination_ranges` | rows `SENSEX-CHAIN-OI-VOL0-2026-09-25`, `ORCH-LEDGER-FALSE-SUCCESS-2026-10-21` | — | Rule 13 checks | 3 rows (S97-H, S97-M) |
| S90-H backup tables (two) | dropped | — | — | removed (S97-L) |
| `telegram_utils.py` `send_telegram` | shared sender | — | the orchestrator monitor, the contract check, other `send_alert` callers | `44b8b96`: no `parse_mode`; a non-200 logs status and description |
| `monitor_orchestrator_health.py` | cron monitor (schedule unchanged) | `script_execution_log` | Telegram | `d5167db` in-progress rows skipped; `754ffad` look-back 7 min |
| `validate_compute_contracts.py` | cron check (schedule unchanged) | `market_spot_snapshots`, `option_chain_snapshots` | Telegram | `74b45ce` spot checked 09:15–15:15 IST at 3 min; episodes clear on pass |
| Marketview | frontend (`meridian-connect` `804d684` → `04fcd05`, bundle `index-BrWRk1OP.js`) | + `public/help/manual.json` (static) | operator | LIVE; S97-A wording, `/manual` route; backup `/var/www/marketview.bak-804d684`; `.bak-1deeb87` deleted |

## §S98–S99 — Sessions 98–99: the γ runner waits for its cycle, three closing cycles, one cron line removed (2026-10-23 → 10-24)

Doc Protocol v5: a table of what changed, no narrative. Detail: TD-S97-NEW-4, -8, -9, -10 (`tech_debt.md` S98 + S99
paragraph); `docs/research/s92_parity/rulings_s98.md`, `rulings_s99.md`. Recorded at the S98 + S99 doc-close (Session 100).

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `run_merdian_shadow_runner_aws.py` | cron runner | `option_chain_snapshots` (rows with `ts ≥` the 5-min cycle floor, poll 5 s, ≤ 120 s) | the γ pipeline, `script_execution_log` | `2edd25f`: waits for its own cycle's chain run; none → exit 1 `SKIPPED_NO_INPUT` (S98-E / S98-E.1) |
| crontab line 69 `0,5,10 10 * * 1-5` | **schedule added** (2026-10-23) | — | the runner | γ on the 15:30 / 15:35 / 15:40 IST chain runs; outside the monitor band (180, 595), unchanged (S99-B) |
| `build_wcb_snapshot_local.py` | writer | breadth `ts`, constituent ticks | `weighted_constituent_breadth_snapshots` | `3706435`: stale `ts` (> 10 min), no live tick or 0 priced → no row, exit 0 `SKIPPED_NO_INPUT` (S99-H) |
| crontab line 11 (WCB, no symbol) | **schedule removed** (2026-10-24) | — | — | removed; 69 lines; `docs/registers/aws_crontab.txt` refreshed |
| `weighted_constituent_breadth_snapshots` | table | — | the board | 12 zero rows deleted (S99-I) |
| `data_contamination_ranges` | row `HOLIDAY-FROZEN-CHAIN-2026-10-02` | — | Rule 13 checks | 4 rows (S98-C) |
| `tests/run_offline.sh` | offline suite | — | operator | 15 steps: + 13 contract check (`6b5ca9f`), 14 runner cycle wait (`2edd25f`), 15 WCB no input (`3706435`) |

## §S100 — Session 100: monitoring widened, a pre-open probe, three writers taught to stop, a Rule 13 symbol scope, the board's closing session (2026-10-24 → 10-25)

Doc Protocol v5: a table of what changed, no narrative. Detail: `tech_debt.md` S100 paragraph;
`docs/research/s92_parity/rulings_s100.md`. Recorded at the S100 doc-close.

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `orchestrator_monitor` | monitor | `script_execution_log`, crontab | operator (Telegram) | `3070682`: an unfinished ledger row started > 6 min ago today → CRITICAL (TD-S97-NEW-3); `b29f320`: window = union of every runner line, (180, 610, 5, {1..5}) (S100-C) |
| `preopen_probe.py` | probe, crontab `39 3 * * 1-5` (09:09 IST) | Dhan expiry list / LTP / intraday, Kite `profile()` | operator (Telegram) | `9e24792`: broker access pages on failure; pre-open print information only (S100-E); reason order TOKEN → SUBSCRIPTION → DATA_ERROR (`418a75b`) |
| `merdian-wsfeed-retry.timer` + `bin/wsfeed_retry.sh` | systemd timer, every 5 min Mon–Fri | `merdian-wsfeed` state | — | `9e24792`: starts the feed 03:45–09:55 UTC when not active; alerts at most one per 30 min (S100-F) |
| `refresh_dhan_token.py` | crontab `50 2 * * 1-5` (08:20 IST) | Dhan | every Dhan caller | `4769565`: was 08:35 (S100-G) |
| `ingest_breadth_from_ticks.py` | writer | `market_ticks` | `market_breadth_intraday` | `f213d22`: holiday `HOLIDAY_GATE`, no ticks → no row, exit 0 `SKIPPED_NO_INPUT`, ledger via `core.execution_log` (S100-I; overlap lock deferred) |
| `ingest_option_chain_local.py` | writer | Dhan chain | `option_chain_snapshots` | `f213d22`: a Dhan 5xx retried twice (TD-S81-NEW-11); `418a75b`: 806 / DH-902 → `SUBSCRIPTION_LAPSED` |
| `capture_spot_1m_v2.py`, `capture_cas_close.py` | writers | Dhan | `dhan_charts_intraday`, CAS close | `418a75b`: a plan lapse exits `SUBSCRIPTION_LAPSED` before `TOKEN_EXPIRED` |
| `core/execution_log.py` | ledger helper | — | every writer | `418a75b`: `VALID_EXIT_REASONS` 11 → 12 (`SUBSCRIPTION_LAPSED` → status MISSING); `chk_exit_reason_valid` widened (operator DDL) |
| `build_breadth_indicators_daily_local.py` | writer | `equity_eod`, `dhan_scrip_map` | `breadth_indicators_daily` | `9c5f50c`: fills a complete (≥ 95 %) EOD date a later date overtook, `[S100_BREADTH_GAPFILL]` (R19) |
| `pg_cron` jobs 30, 31, 33–37, 40–44 | schedules | — | retired Edge Functions | **deactivated** (S100-H); functions and `x-cron-secret` not yet deleted |
| `data_contamination_ranges` | table | — | Rule 13 checks | `symbols text[]` + CHECK (S100-J); 4 rows, 1 scoped `{SENSEX}` |
| `merdian_ro` | role | 51 RLS tables | `bin/roq.sh` | `merdian_ro_select` policy on each (S100-K); audit 0 |
| `trading_calendar` | table | — | the gate | R22 repair (missing 01-15, 01-26, 03-03, 05-28; closed-day labels) |
| Marketview (`meridian-connect`) | frontend | Supabase views | operator | `1072593` → `142c3e6` → `2ee83e1` → `3366bf1` → `1aeb000` → **`f964e40`** live (S100-M a, N, P, Q / Q.1, R, S); `27c0e17` (help pack v0.4) on `/staging/` |
| `docs/marketview_manual/`, `build_help_pack.py` | docs / build | the manual | `/manual` | v0.4; `BOARD = "index-BFOk56iL.js"` for `board_bundle` (`08b25a8`) |
| `tests/run_offline.sh` | offline suite | — | operator | 23 steps: + 16 hung run, 17 window union, 18–19 probe / wsfeed retry, 20–21 breadth ticks / chain retry, 22 breadth gap-fill, 23 subscription lapsed |

## §S101 — Session 101: the pure compute packaged as `merdian_compute`, the writers import it, two live views registered (2026-10-25 → 10-28)

Doc Protocol v5: a table of what changed, no narrative. Detail: `tech_debt.md` S101 paragraph;
`docs/research/s92_parity/rulings_s101.md`; `docs/interfaces/retail_compute_contract.md`. Recorded at the S101 doc-close
(run in Session 102).

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `merdian_compute/` — `gamma`, `volatility`, `pin`, `cycle` | package, stdlib only | its arguments only (no environment, client, network or clock) | the three writers below; `retail-meridian`, pinned by SHA | `11f2cbe` (extract), `4ed5671` (`gamma.compute_gamma_core`), `50bef37` (`volatility.derive_atm_iv`), `a0b6115` (`pin.derive_core`, `cycle.held_for_cycles_next`, `cycle.trading_days_between`); moved byte-identical or cut with counted substitutions; deployed `4a1d8e1` 2026-10-26 |
| `compute_gamma_metrics_local.py` | writer | option chain | `gamma_metrics`, `gex_strike_snapshots` | imports its math from `merdian_compute.gamma` (the composed cycle, C2); golden replay 486/486 before = after |
| `compute_volatility_metrics_local.py` | writer | option chain, VIX | `volatility_snapshots` | ATM IV from `merdian_compute.volatility.derive_atm_iv` (C3); the VIX fields stay in the writer |
| `write_gex_cycle_history_local.py`, `core/pin_state.py` | writer, helper | γ views | `gex_cycle_history` | the pin path from `merdian_compute.pin` / `.cycle` (C4); first production run 2026-10-27 |
| `pyproject.toml` | packaging | — | `pip install "git+https://github.com/balannavin-cyber/meridian-engine@<sha>#egg=merdian_compute"` | exposes `merdian_compute` only; `dependencies = []`; `requires-python >= 3.10` |
| `docs/interfaces/retail_compute_contract.md` | interface contract | — | `retail-meridian` | **v2.1** (`e0fb11d`, `02a06ec`): composed calls, ATM IV, pin path, the view closure (§8) with live md5s, not covered (§9), interpreter (§10) |
| `v_gex_strike_pin_zone` | view | γ strike rows, `get_parameter_num` | board Pin | live definition registered: `sql/2026-10-26_s101_v_gex_strike_pin_zone_live_captured.sql` (C6; 3523 / `89c9ac6aef9eb332ddd28f9062d0e21e`) |
| `v_gex_strike_accel_zone` | view | γ strike rows, `get_parameter_num` | board | live definition registered: `sql/2026-10-26_s101_v_gex_strike_accel_zone_live_captured.sql` (C7; 3547 / `87a0691ef33ef5e08cbf315fd6511064`) |
| `scripts/s101_purity_map.py` | analysis script | engine source | operator | the transitive purity map (A1) |
| `tests/run_offline.sh` | offline suite | — | operator | **25 steps**: + 24 `merdian_compute` import purity (`tests/test_merdian_compute_import_purity.py`), 25 the contract against production golden rows (`tests/test_merdian_compute_contract.py`) |

## §S102 — Session 102: Γ sizes stated per 1 % move by seven wrapper views; the board and the legacy pages read them; six engine bundles built, not applied (2026-10-28 → 10-30)

Doc Protocol v5: a table of what changed, no narrative. Detail: `tech_debt.md` S102 paragraph;
`docs/research/s92_parity/rulings_s102.md`; `docs/decisions/ADR-032-gex-stored-unit.md`;
`docs/research/s102/gex_unit_inventory_S102.md`. Recorded at the S102 doc-close (run in Session 103).

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `v_gex_abs_exposure_1pct`, `v_gex_net_gamma_river_1pct`, `v_gex_strike_terrain_1pct`, `v_gex_greeks_l2_net_1pct`, `v_gex_greeks_l2_strike_1pct` | views (`security_invoker = true`, additive) | their unsuffixed source view, every column + `<col>_1pct = <col> × 0.01` | Marketview Board / Home / Lab3D hooks | **LIVE 2026-10-30** (`sql/2026-10-30_s102_gex_per_1pct_views.sql`; T1–T5 PASS; anon + `merdian_ro` SELECT, `authenticated` none). A wrapper depends on its source: a source changes by `CREATE OR REPLACE` (append-only) or with its wrapper dropped and re-created in the same batch |
| `v_gex_strike_snapshots_1pct`, `v_gamma_metrics_1pct` | views, as above | `gex_strike_snapshots.gex_cr`, `gamma_metrics.net_gex` | the board's ladder and Net Γ today; the legacy pages (`src/lib/queries.ts`, round 2) | **LIVE 2026-10-30**; the direct table reads A3 / A4 / A9 / A10 of the inventory moved here, so the board never multiplies |
| `gex_strike_snapshots.gex_cr`, `gamma_metrics.net_gex`, every copy, `merdian_compute.gamma` | stored Γ (unchanged) | — | writers, research, retail contract §8 | **unit = γ·OI·S²/1e7 = ₹ Cr per 100 % move** (ADR-032 context); unchanged until D2 is ruled; `v_dealer_flow_sim.flow_cr` already per 1 %; delta-type columns (`oi·S/1e7`) are true ₹ Cr and not wrapped |
| `v_market_ticks_eq_latest` | view | `market_ticks` (latest EQ tick per ticker, keyset) | `ingest_breadth_from_ticks.py` once `s102r40` lands | applied by the operator 2026-10-28 (1,313 rows in 406.6 ms; anon / `authenticated` no SELECT); **no reader yet on `main`** |
| Marketview (`meridian-connect`) | frontend | the seven `_1pct` views (+ unchanged reads) | operator | `f964e40` → `27c0e17` (manual v0.4) → `8326ed0` (round 1, PR #1) → `3b3b0d4` / `1171975` (round 2) → **`30998f2`** live = staging (manual v0.5; bundle `index-EtZmieBR.js`; S102-C / D / E). A second, un-gated copy exists at the Lovable-hosted URL (TD-S102-NEW-1) |
| `docs/marketview_manual/marketview_user_manual.md`, `build_help_pack.py` | docs / build | — | `/manual` | **v0.5** (`e4872ab6…`, landed at this close = the live pack's source); `BOARD = "index-EtZmieBR.js"`; the live pack's `board_bundle` stamp and screenshots lag (TD-S102-NEW-2, -3) |
| `docs/lovable_prompts/s102/` | round records | — | operator | two prompts, two guards, `s102_manual_v05.sh`, README (chain, reads, findings) |
| `run_ingest.sh`; `ingest_breadth_from_ticks.py`; `refresh_equity_intraday_last.py`; the futures capture; the markers writer | engine code | — | — | **unchanged on `main`** — bundles `s102r48`, `s102r40`, `s102td8`, `s102fut`, `s102argv`, `s102mk` built and tested 2026-10-28 (offline steps 26–29 in the bundles), queued in that order for the S90-J window (`docs/research/s102/S102_close_inputs.md` §2.2) |
| `tests/run_offline.sh` | offline suite | — | operator | **25 steps on `main`** (29 once the bundles land: 26 ingest rc, 27 refresh ledger, 28 futures basis / argv, 29 markers from CAS) |

## §S103 — Session 103: the six S102 bundles live; max-pain views on the skip scan; WCB gated and paged; three board rounds; ADR-032 F0 + S1 (2026-10-30 → 10-31)

Doc Protocol v5: a table of what changed, no narrative. Detail: `tech_debt.md` S103 paragraph;
`docs/research/s92_parity/rulings_s103.md`; `docs/decisions/ADR-032-gex-stored-unit.md` Amendment A;
`docs/research/s103/`. Recorded at the S103 doc-close (run in Session 104).

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `run_ingest.sh`; `ingest_breadth_from_ticks.py`; `refresh_equity_intraday_last.py`; `capture_index_futures_snapshot_local.py`; `build_market_spot_session_markers.py` | engine code | — | cron | **the six S102 bundles applied 2026-10-30** (`f63368a` R48 / R49 → `c36fc3e` R40 keyset read of `v_market_ticks_eq_latest` → `eafc2e4` TD-S77-NEW-8 ledger → `711f78b` TD-S100-NEW-1 futures basis → `99560c5` futures argv → `b2a5ce6` markers from CAS); suite 29/29; first full live session Monday 2026-11-02 |
| `v_gex_max_pain`, `v_gex_pin_maxpain` | views | `gex_strike_snapshots` via the S79 / S72 skip-scan `latest_run` + `LATERAL … LIMIT 1` | the ENH-133 writer, the board | **replaced 2026-10-30 18:5x IST** (S103-F; `sql/2026-10-30_s103_v_gex_max_pain_latest_run_skip_scan.sql`, `613c2cb`): 17,891 ms → 81 ms; registered 3537 / `6eddea31…`, 3026 / `70d32c77…`; contract v2.2 |
| `build_wcb_snapshot_local.py` | engine code | `market_ticks`, `breadth_indicators_daily`, `equity_intraday_last`, `index_constituent_weights` | cron (WCB cycles) | **`82c517d`** (S103-D: no row before the 09:15 IST open, window clamped, first row 09:16; step 15) · **`608917e`** (S103-G: daily fetch bounded 30 d, ordered, paged past `max-rows`; prior close rejected past 5 days) |
| `compute_gamma_metrics_local.py` | engine code | `gamma_metrics` prior row (now selects `raw`, bounded to the IST session) | cron (γ cycles) | **`c11b564`** (S103-N / O; `_ist_session_floor_iso`; `tests/test_gamma_prior_row.py` step 30; suite **30 steps**); `otm_oi_velocity` a number from a session's second cycle; `straddle_velocity` NULL on the first |
| `index_constituent_weights`, `breadth_universe_members`, `dhan_scrip_map`, `equity_intraday_last`, `breadth_indicators_daily`, `equity_eod` | tables | — | WCB, breadth, Kite refresh, wsfeed | **TMPV and LTM renamed** (S103-H, operator SQL, one fail-closed `DO` block; 1 / 1 / 1 / 1 / 80 / 308 rows); no code change |
| `market_ticks` indexes | indexes | — | wsfeed inserts, `v_market_ticks_eq_latest` | **three duplicate pairs dropped 2026-10-31 06:40 IST** (TD-S102-NEW-7): 4 indexes remain, all valid; ≈ 453 MB freed |
| `v_close_print` | view (`security_invoker = true`; anon + `merdian_ro` SELECT) | `market_spot_snapshots` post-15:25 rows, ranked (`close_rank` 1 = `dhan_idx_i` 16:00–16:10 IST, 2 = `dhan_charts_historical` 15:29–15:31) | Marketview `useOpenGap` (round 3) | **LIVE 2026-10-30 21:36 IST** (S103-J; `sql/2026-10-30_s103_v_close_print.sql`; T1–T3 PASS; md5 `92a4eac4…`) |
| Marketview (`meridian-connect`) | frontend | `v_close_print` + unchanged reads | operator | `30998f2` → **`05f556c`** (round 1: Health token `statusFor(age, 1440)`, IV skew `SKIPPED_EXPIRY` + next leg; S103-A / C) → **`2f3c2f0`** (round 2: `freeze` / `resume` button + strip, Space removed; S103-I) → **`6f14a92`** live = staging (round 3: prev close from `v_close_print`; S103-J); bundle `index-BIJiXoC3.js`; rollback `/var/www/marketview.bak-2f3c2f0` |
| Lovable-hosted public copy | public surface | — | — | **unpublished 2026-10-31 06:3x IST** (S103-M; HTTP 404 read 06:35); TD-S102-NEW-1 CLOSED |
| `docs/lovable_prompts/s103/` | round records | — | operator | three prompts, three guards, `mv_promote_s103.sh`, README |
| **ADR-032 F0 / S1** | tag, snapshot, COMMENTs | — | — | tag **`adr032-pre`** on `c11b564` (object `95fec276…`); `sql/snapshots/adr032_pre_defs_2026-10-31.sql` (22 objects, `4e14a1d`); K3 control totals `docs/research/s103/adr032_f0_k1_k3_records_2026-10-31.md`; **eight `ADR-032:` column COMMENTs live 2026-10-31 10:14 IST** (`sql/2026-10-31_s103_adr032_s1_unit_comments.sql`, `8b58e54`; `hist_gamma_metrics.net_gex` "raw scale, ÷1e9") |
| `gex_strike_snapshots.gex_cr`, `gamma_metrics.net_gex`, every copy | stored Γ | — | — | **unchanged**; D2 additive / D3 dated break ruled in form (S103-P / Q), **S2 held until after launch**; stage-by-stage K3 equality required |
| `tests/run_offline.sh` | offline suite | — | operator | **30 steps** (+ 30 `tests/test_gamma_prior_row.py`); no step asserts the Γ unit (S104 sweep) — TD-S103-NEW-4 |
| `docs/research/s104/sweep_engine/`, `sweep_retail/` | read-only sweep records (S104) | — | ADR-032 S2 design | engine box 28 min 50 s, retail box 5 min 54 s; `SHA256SUMS` per folder; `90_report.md` / `95_diff.md` the findings |
| `docs/registers/archive/pk_only_2026-10-31/`, `pk_only_2026-10-31b/` | archives (S104 PK prune) | — | — | 5 + 12 PK-only docs with verified `SHA256SUMS` (`2b69506`, `232a3bc`); audit `docs/research/s104/pk_prune_audit_S104.md` |
| nginx `location ^~ /rest/v1/` (marketview) | reverse proxy | Supabase REST `kilmcowcikwdhvdxwofi.supabase.co`, as `marketview_ro` | Marketview browser | **LIVE 2026-11-03 ≈ 22:00 IST** (S104-C): GET / HEAD only, `rpc` 403, behind the Google session, cookie stripped; backups `.PRE_S104_PHASE2_20261103_1513` / `.PRE_S104_PHASE2B_20261103_1547` |
| `/etc/nginx/snippets/marketview_supabase_auth.conf` | secret file (mode 600) | — | the nginx location above | `marketview_ro` JWT (**expires 2027-11-03**) + anon `apikey`; never committed; TD-S104-NEW-2 |
| `marketview_ro` | DB role | the 48 relations (`public`) | the proxy | created 2026-11-03; `statement_timeout 8s`, connection limit 8; `sql/2026-11-03_s104_marketview_ro_role.sql` (+ `_ROLLBACK`) |
| `anon` role | DB role | — | — | **zero SELECT in `public`** (Phase 1 18:58, final revoke 22:36 IST, 2026-11-03); five SECURITY DEFINER functions service_role only; `sql/2026-11-03_s104_anon_shrink.sql`, `_anon_final_revoke.sql` (+ `_ROLLBACK`s) |
| Marketview bundle | frontend | `/rest/v1/` same origin | operator | **`index-DkX9XNeY.js`** (`6f14a92` built for the proxy; no Supabase URL or key); rollback `/var/www/marketview.bak-pre-proxy-20261103_1623` |
| `postgrest-mv` | systemd unit (unused) | `marketview_ro` via the pooler | — | built and dropped (≈ 1.16 s per request); stop and remove (TD-S104-NEW-6) |
| `gex_strike_snapshots` indexes | indexes | — | `v_gex_max_pain` etc. | **7**: the unused twin `idx_gss_symbol_ts` dropped 2026-11-03; `ix_gex_strike_snap_sym_ts` kept (TD-S103-NEW-6 CLOSED) |
| `v_gex_greeks_l2_strike_1pct` | view (`security_invoker`) | `v_gex_greeks_l2_strike` | Marketview | **24 columns** (`gross_gex_drift_iv_1pct`, `gross_gex_drift_time_1pct` appended; TD-S103-NEW-9 CLOSED); the registered md5 is to be re-read |
| `docs/decisions/CASE-2026-11-03-marketview-anon-key-exposure.md` | CASE record | — | all streams | the anon exposure: measured, four layers, rules (CLAUDE.md 26) |
| `meridian-server` (production box) | EC2 | — | everything | SSM offline 01:41 → 06:25 IST 2026-11-04, restored by reboot; TD-S104-NEW-7 |

## §S106 — Session 106: three Fyers research tables and four live tape tables enter the map; two roles; the one-login helpers; the Dhan mint moves to 08:20 (2026-11-05 → 11-21)

Doc Protocol v5.1: a table of what changed, no narrative. This is the first section filed under v5.1, so it
carries facts from four lanes, each applied from the lane's "Engine intake" via `docs/registers/intake/I001.md`
§6. Detail: `tech_debt.md` S106 paragraph; `docs/registers/STREAMS.md`; `docs/research/s106/`;
`docs/research/s106/rulings_s105_tape_w.md`. Recorded at the S106 doc-close (2026-11-21).

**§B — tables.**

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `fyers_futures_bars_1m` | table (RLS on, operator-only) | — | research; the Board-pin lane | **795,544 rows**, 2025-01-31 → 2026-10-29, 1-minute, **38 monthly contracts**; PK (`underlying`, `expiry_date`, `ts`); **`ts` is true UTC**. Written by the Local Fyers loader. **Research-only** (ruling R3). Temporary `merdian_ro` SELECT + policy `ro_select_merdian` from 2026-11-20, undone at the MR-PIN2 close (ruling R4) |
| `fyers_chain_bars_3m` | table (RLS on, operator-only) | — | research | **3,039,415 rows**, 2026-06-01 → 08-28, 3-minute, nearest expiry, full chain; PK (`underlying`, `expiry_date`, `strike`, `option_type`, `ts`). **Research-only** (R3) |
| `fyers_chain_bars_1m` | table (RLS on, operator-only) | — | research | **exists; row count not read.** Recorded as present, not as measured. **Research-only** (R3) |
| `tape_live_cycle` | table (RLS, today only) | — | `/tape` | written by `services/tape_live` as `tape_w`. **Two unique rules:** `tape_live_cycle_pk` (`symbol`, `trading_day`, `instrument_token`, `ts_ist`) and `tape_live_cycle_grain_uq` (the grain). A token remap satisfies the PK and violates the grain rule — TD-S106-NEW-2 |
| `tape_live_events` | table (RLS, today only) | — | `/tape` | written as `tape_w`. **No primary key**; `tape_live_events_grain_uq` (`NULLS NOT DISTINCT`) is the only unique rule and the writer's conflict target — TD-S106-NEW-1 |
| `tape_live_wall` | table (RLS, today only) | — | `/tape` | written as `tape_w`; conflict target `tape_live_wall_pk` |
| `tape_live_label` | table (RLS, today only) | — | `/tape` | written as `tape_w`, **INSERT only**, `ON CONFLICT DO NOTHING` (no target, no RETURNING); labels are first-wins. `wall` is lowercase `call` / `put` (CHECK) |
| `historical_index_futures_1m` | table | `index_futures_snapshots` (via `archive_market_tape_history.py`) | futures-OI research | **`open_interest` is null on every row** — the source writer stores no OI at all (`raw` has six keys, none of them OI). TD-FOI2-NEW-1 |
| `hist_future_bars_1m` | table | — | futures-OI research; the pin lane | **`expiry_date` NULL on every row.** NIFTY `contract_series` 1/2/3 = 1st/2nd/3rd expiry, the expiring contract staying series 1 through expiry day. **SENSEX rows are UNUSABLE** — series 0 only, duplicate bar timestamps on 101 of 101 sessions (contracts mixed), and missing on 7 of 12 sampled days. TD-FOI1-NEW-3 |

**Roles.**

| Role | Grants | Settings | State |
|---|---|---|---|
| `tape_w` | USAGE on `public`; SELECT/INSERT/UPDATE on `tape_live_cycle`, `tape_live_events`, `tape_live_wall`; INSERT only on `tape_live_label`. No DELETE/TRUNCATE/REFERENCES/TRIGGER/MAINTAIN, no sequences, no functions | `statement_timeout=15s`, `idle_in_transaction_session_timeout=10s`, CONNECTION LIMIT 2, VALID UNTIL 2027-12-10; never granted to `authenticator` | **grants and the 10 RLS policies APPLIED** (read 2026-11-21, AR §D.60.7 — the ruling file still says "NOT APPLIED"). **Owed:** the password step, V2/V3/V5 and the login proof, which block the first live 2b day (STREAMS §3 X3). Ruling: `docs/research/s106/rulings_s105_tape_w.md` |
| `merdian_ro` | read-only; no INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER on any `public` relation | **`default_transaction_read_only = on`** (R-2) | applied; read 2026-11-21. A guard, not a boundary — the role can `SET` it back off; the boundary is the privilege state. Standing expectation recorded in TD-S81-NEW-3 |
| `fyers_loader` | LOGIN; SELECT + INSERT on the three Fyers tables only; policy `loader_rw` | `rolconfig` null | **password exposed in chat and not rotated — TD-FOI1-NEW-1 (S1).** Rotation owed |

**§A — scripts.**

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `dhan_drop.py` | engine code (E1/E3 helper) | the freshly minted Dhan token | called by `refresh_dhan_token.py` | pushes the token to the retail box over ssh and pushes login status. Live `e4ef1b8` (tests T1–T10) |
| `bin/dhan_login.sh` | engine shell (E10) | — | the operator, manually | manual Dhan login; writes a **300 s attempt stamp** at `logs/dhan_login_attempt.stamp` so a second attempt inside the window is refused. Live `e4ef1b8` |

**§D — orchestration.**

| Component | Kind | Schedule | State |
|---|---|---|---|
| `refresh_dhan_token.py` (Dhan mint) | AWS crontab | **`50 2 * * 1-5` = 02:50 UTC = 08:20 IST**, weekdays | moved from 08:35 at S100-G (`4769565`). Every 08:35 statement of the *mint* elsewhere in this register and in the Topology is corrected in this close; the dated 08:35 **measurements** are left as written. "Invalid TOTP" on 2026-11-17, SUCCESS on 2026-11-21 — TD-S106-NEW-7 |
| Dhan login (E9) | AWS crontab | **`50 2 * * *` = 08:20 IST, daily** (all seven days) | installed 2026-11-21 |

**Not changed by this section.** No engine compute, no view, no DDL authored here: every row above is a fact
recorded about an object that already existed, or a helper that shipped in `e4ef1b8`. The Board and Marketview
are untouched by S106 — in particular **nothing changed on the Board** on the strength of the pin findings in
AR §D.60.1 (STREAMS §3 X1).

## §S107 — Session 107: the Board Pin moves to the gross pin; gamma V2 tables are built beside V1 and filled from history; `tape_w` can log in (2026-11-21 → 11-26)

Doc Protocol v5.1: a table of what changed, no narrative. Decision: `docs/decisions/ADR-033-gamma-v2-versioned-isolation.md`.
Detail: ENH-149, ENH-150; `tech_debt.md` S107 paragraph; `docs/registers/intake/I002.md`, `I003.md`;
`docs/research/s107/`. Recorded at the S107 doc-close (2026-11-26).

**§B — tables and views.**

| Component | Kind | Reads | Read by | State |
|---|---|---|---|---|
| `v_gex_strike_rank_gross` | view (revision 3) | `gex_strike_snapshots` | `v_gex_pin_gross`; the pin lane (`merdian_ro`); `p3b2` check V4 by formula | **LIVE 2026-11-23.** Strikes of the latest run within 5 % of spot ranked on gross exposure. ENH-149 |
| `v_gex_pin_gross` | view, owner rights, one row per symbol | `v_gex_strike_rank_gross` | **the Board Pin tile** (`authenticated`, `marketview_ro`) | **LIVE 2026-11-25.** Board roles hold no grant on the gross view underneath, by design. ENH-149 |
| `gex_strike_v2` | table (RLS on) | — | the pin lane (`merdian_ro`); `p3b2_sweep` | **CREATED 2026-11-25.** One row per run, expiry and strike under rule v1.2. 2,679,771 rows, 2026-05-25 → 2026-11-25, all stamped `v2-1.2-gss` (backfilled). **Nothing live writes it.** ENH-150 |
| `gex_run_v2` | table (RLS on) | — | as above | **CREATED 2026-11-25.** One row per run: net, top shares, gross band total, gross HHI, counts. 19,050 rows. ENH-150 |
| `p3b2_invariant_checks` | table (RLS on) | — | `merdian_ro` | **CREATED 2026-11-25.** One row per run and check (V0–V5) plus one per sweep call. 19,050 runs checked by hand; no failure. ENH-150 |
| `gex_cycle_history.pin_leader_strike` | column | — | the Board's "Net peak" line; `/tape` anchor | **Not redefined.** It is the net quantity, shown on the Board as "Net peak" from 2026-11-25 |
| `gex_strike_snapshots`, `gamma_metrics`, every V1 view | — | — | — | **Unchanged.** V1 is frozen and named legacy (ADR-033 D1) |

**§C — functions.**

| Component | Kind | State |
|---|---|---|
| `p3b2_sweep(p_now, p_window, p_min_age)` | plpgsql, SECURITY DEFINER; no EXECUTE for `anon` or `authenticated` | **CREATED 2026-11-25; no job.** Skips runs already checked. A run swept before its V2 rows exist is recorded as a V0 failure and not rechecked, so it must not be scheduled while the writer hook is off |
| `p3b_sweep` v1.2 (job 47) | — | **Unchanged.** Its check I2 is the reason V1 could not be corrected in place (ADR-033 §1) |

**§A — code.**

| Component | Kind | State |
|---|---|---|
| `merdian_compute/gamma_v2.py` | package module, standard library only, not exported, not in the retail contract | on `main` with this close; sha256 `ba611363…4e95`; rule v1.2 |
| `backfill_gamma_v2_from_gss.py` | one-off script (service key; dry run by default; refuses market hours and today) | run 2026-11-25/26 from `~/v2-backfill` on the production box |
| `gamma_v2_writer.py`, `scripts/gamma_v2_writer_hook_patch.py` | writer hook and its patcher | **authored, NOT APPLIED, NOT APPROVED** |
| `merdian_compute/gamma.py`, `compute_gamma_metrics_local.py` | V1 | **not edited** (no diff against `main` for either file in this close) |

**Roles.**

| Role | Change | State |
|---|---|---|
| `tape_w` | password set by `tape_w_password.py` on the box; login proved | **2026-11-24:** `PASS tape_w login ok` (statement timeout 15 s, idle-in-transaction 10 s, connection limit 2, PostgreSQL 17.6); V1–V5 read and passed; E-6 `as_of` comments applied. No grant changed |
| `merdian_ro` | SELECT on `gex_strike_v2`, `gex_run_v2`, `p3b2_invariant_checks`, `v_gex_strike_rank_gross`, `v_gex_pin_gross` | applied with each object |
| `service_role` | SELECT, INSERT, UPDATE on the two V2 tables and USAGE on their sequences, granted explicitly (default privileges in `public` were narrowed in S104); no DELETE | applied 2026-11-25 |

**Board (Marketview, `meridian-connect`).** Live `d7642c2` from 2026-11-25 about 18:08 IST: Pin = gross pin;
"Net peak" line; "legacy, unvalidated" and "experimental" labels; manual v0.6. The build it replaced is kept at
`/var/www/marketview.bak-90cb618`.

**Not changed by this section.** No V1 compute, no V1 view and no cron line changed. The signal path is recorded
as running with no consumer found (AR §D.61.3); nothing about it was changed.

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

## §S109 — Session 109: gamma V2 writes live beside V1; an expiry status on every pin read; an expiry-day wall window built and switched off; India VIX from Dhan; the market's new timings (2026-11-30 → 12-05)

Additive. Nothing above is edited. Rulings `docs/research/s109/rulings_s109.md`; ENH-150 (update), ENH-151, ENH-152.

**§A — code on `main` (merge commits in brackets).**

| Component | Kind | What changed | State |
|---|---|---|---|
| `compute_gamma_metrics_local.py` + `gamma_v2_writer.py` | compute hook | No code change. `MERDIAN_GAMMA_V2=1` set in the engine `.env` on 2026-12-01 06:11 IST | **V2 rows written every cycle from the 08:30 run of 1 Dec**, stamp `v2-1.2` |
| `capture_spot_1m_v2.py` | capture | The close guard is chosen by date: last kept bar 15:14 before 2026-12-07, 15:29 from it (`de9ca68`, PR #11 `3722841`) | deployed 4 Dec 07:21 IST |
| `compute_volatility_metrics_local.py` | compute | Fallback read uses a filter the client passes through; the VIX fetch tries twice, not fifteen times (`f6ab41a`, PR #12 `30b6b71`). VIX source is Dhan first, then the last stored value (`34809e8`, PR #13 `6e6d266`; reverted `dbe0396`, restored `f32463b`) | live; the box's code did not change during the revert and restore |
| `fetch_india_vix_dhan.py` | new module | India VIX from Dhan, exchange `NSE`, segment `I`, security id `21` (read from `dhan_scripmaster` on 4 Dec) | live |
| `check_contracts_shadow.py` | monitor | An intraday product is bounded by timestamp whatever its time column is called (`7c58cbc`, PR #16 `a5ad99d`). Output before and after identical on 4 Dec | live |
| `write_gex_cycle_history_local.py` | writer | `fetch_walls` also selects `window_kind`, `move_status`, `move_to_stop_points`; `build_row` stores them (`14f0d1c`, PR #17 `c5ec3c7`). `WRITER_VERSION` unchanged (`ENH133_V1`) | on the box 5 Dec; read path proved; first write Mon 7 Dec |
| `scripts/patch_s109_*.py` (six) | patch scripts | One per change above, plus the expiry-lane registration (`da049bd`, PR #10 `0d6b64b`) | applied once each |

**§B — tables, functions, views (all applied by the operator; files under `sql/`, prefix `2026-12-04_s109_` or `2026-12-05_s109_`).**

| Component | Kind | State |
|---|---|---|
| `public.expiry_contract_stop` | table, RLS on | **NEW 2026-12-04.** Six rows (two exchanges, three regimes). Readers `merdian_ro`, `service_role`. `service_role` holds full rights from default privileges (TD-S109-NEW-9) |
| `public.expiry_run_status(text, date, timestamptz)` | function | **NEW 2026-12-04.** Returns NULL, `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`. Parameter `expiry.status.enabled` |
| `v_gex_pin_gross`, `v_gex_pin_maxpain`, `v_gex_strike_pin_zone`, `v_pin_board` | views | **CHANGED 2026-12-04:** `expiry_status` appended as the last column. md5 of the pretty definition: `2ab5fc51ac8751995fc5ed5a036bc890` (16 columns), `5db1506ebe62b24e4be4c933e207b962` (31), `4706496f9cf1528358f89c5b7240afbf` (12), `bdfc95ace754f4070a5a737f2fe10f7a` (26; `security_invoker = false`) |
| `public.expiry_quote_usable(numeric, numeric)`, `expiry_walls_for(uuid, numeric, numeric)`, `expiry_window_eval(uuid)` | functions | **NEW 2026-12-05.** `expiry_window_eval` is SECURITY DEFINER, plpgsql, never raises (returns `EVAL_ERROR`). EXECUTE: `postgres`, `service_role`, `merdian_ro`, `marketview_ro` |
| `public.v_expiry_move_to_stop` | view | **NEW 2026-12-05.** Same four roles |
| `v_gex_strike_walls` | view | **CHANGED 2026-12-05:** 25 columns (+ `window_kind`, `move_to_stop_points`, `move_status`), md5 `19c976fc0eeb5a29dca0a3e002cd0c97`. Its only dependant is `v_gex_pin_maxpain`. Before the change the live body read 4,664 characters, md5 `8135c42b4fe3613a676ec7e05af7ee9d` (operator's read, 4 Dec) |
| `v_gex_strike_rank` | view | **CHANGED 2026-12-05:** 21 columns (+ `dist_move_to_stop`), md5 `529d8b8a1c50cd0e220e5bd87fb5c707` |
| `public.gex_cycle_history` | table | **+3 nullable columns 2026-12-05:** `wall_window_kind`, `wall_move_status`, `wall_move_to_stop_points` (40 → 43 columns). When the window is `UNAVAILABLE`, `call_wall_strike` and `put_wall_strike` are NULL and the status says why |
| `data_contracts` | rows | **+12:** eight `tape_live_*` rows (4 Dec; cycle, wall and label intraday on `ts_ist`; events daily) and four V2 rows (5 Dec) |
| parameters | rows | `expiry.status.enabled` exists. **No `wall.move_to_stop.enabled.*` row exists**: the new wall window is off |

**§C — Board (Marketview, `meridian-connect`).** `d7642c2` → `206e6e4` on base `dc92eca` (live 5 Dec about 04:16 IST,
bundle `index-C3ZoLvHe.js`) → `8062101` (live 5 Dec 09:59 IST, bundle `index-Ddc_JnGt.js`). The Board reads
`expiry_status` from `v_pin_board` and the three new columns of `v_gex_strike_walls`. Staging-only test overrides
(`xs`, `xdte0`, `xw`, `xms`) are ignored on live (checked). Backups: `/var/www/marketview.bak-pre-h1a-20261204`,
`/var/www/marketview.bak-pre-h1b-20261205`.

**Not changed by this section.** No V1 arithmetic. No `v_gex2_*` view exists. The `p3b2` checker has no job.

## §S110 — Session 110 (documentation close 2026-12-28): pointer notes, hand-added

Not a re-cut of the map. Each line names an object that changed in S110 and where its record is.

| Object | Change | Record |
|---|---|---|
| `gex_cycle_history` | **Holds the front expiry leg only (ruling S90-B, 2026-10-05).** Its table comment said both expiries until the fix lane's FX-25 corrected it on 2026-12-26. Rows for 2026-10-05 are missing (71 runs) | fix register FX-25; data lane TD-DATA1-NEW-12 |
| `data_contracts` | New column `grid_grace_s`; tape rows on a 09:20 to 15:30 grid with grace 180 s; futures rows grace 120 s; bands OK / DEGRADED / MISSING. In force from `2026-12-28 01:22:33.614429+00` | PRs #160 to #162; access addenda 37, 38 |
| `trading_calendar` / `trading_calendar.json` | 25 Dec 2026 closed (PR #107); ten 2027 holidays (PR #138); the seeder does not close a row that is already open (the fix is owed by the fix lane) | fix register FX-04, FX-05 |
| `futures_oi_1m`, `futures_oi_eod`, `v_futoi_board_minute`, `v_futoi_board_day`; unit `futoi-1m`, timer `futoi-eod.timer` | Live; code on `main` | ENH-153 |
| `expiry_contract_stop`, `expiry_run_status`, the wall-window switch rows | ADR-034 accepted 2026-12-10; switches ruled for 15 and 17 Dec. **Whether each `wall.move_to_stop.enabled.*` row exists was not re-read at this close** | ADR-034; `engine_wall_window_switch_steps_2026-12-12.md` |
| Morning automation | `deploy/cron/morning_readiness.cron`, `services/kite_callback/`, `kite_drop.py`, `morning_readiness.py`, `bin/env_set_hidden.py` | `engine_morning_automation_plan_A_2026-12-09.md`; `engine_kite_first_real_login_record_2026-12-12.md` |
| `merdian_compute/situations/` (14 files), `emit_situations_local.py`, `replay_situations.py` | MERIDIAN TRADE build 1 (SC-3 live emitter, wired off) | `meridian_trade_build1_plan_v0.1_2026-12-12.md` and its status notes |
| `backfill_cycle.py`; reconciler `--recompute` | The standing backfill tool | ENH-156 |
| `tools/fyers_pull/` (4 files) | The Fyers pull scripts, in git after a key check; `fyers_pull_chain.py` retired | PRs #156 to #159 |
| Research runners | 42 top-level `run_*.py`, each with `tests/test_<name>.py`; they read files or the read-only role and write under `runtime/` | `S110_experiment_register_DIGEST.md` |
| Dhan data-API subscription | An external dependency with an expiry date that nothing in the system holds | TD-S110-NEW-10 |
