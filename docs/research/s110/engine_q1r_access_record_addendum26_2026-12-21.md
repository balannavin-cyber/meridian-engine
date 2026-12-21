<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum26_2026-12-21.md -->

# Q1-R access register — addendum 26 (21 Dec 2026)

**Written:** Mon 21 Dec 2026, 16:30 IST, read from the clock (engine lane, S110), **before** the run below.

| Field | Entry |
|---|---|
| Purpose | READ-2 stage 1: build the table of what was known at every 5-minute moment (register addendum 104) |
| Script | `run_read2_stage1.py`, version `READ2-S1-v1` |
| Index-days read | NIFTY 24 Aug to 26 Nov 2026; SENSEX 24 Aug to 30 Nov 2026 (SENSEX 27 and 30 Nov are free days). **No reserved index-day** |
| How that is enforced | The script refuses a window that passes `run_x1_put_wall.WINDOW_END` (NIFTY 27 Nov, SENSEX 1 Dec) and calls `replay_situations.refuse_reserved` on every day of the window before any query. Every market query carries an upper date bound at the window end. Both refusals are tested with planted faults |
| The one query past the window | `trading_calendar` (closed days only, to 14 days past the window end), to count sessions left to an expiry. It holds no market value |
| Tables | `market_spot_snapshots`, `india_vix_history`, `gex_run_v2`, `gex_strike_v2`, `gex_strike_snapshots` (stored-at times only), `gex_cycle_history`, `option_chain_snapshots` (quotes within 1 % of the index), `expiry_contract_stop`, `gamma_metrics` (VIX), `futures_oi_eod`, `index_futures_snapshots`, `fyers_futures_bars_1m` (if visible to the read-only role), `market_breadth_intraday`, `active_breadth_universe`, `trading_calendar`, `data_contamination_ranges` |
| What leaves the box | The printed coverage report: counts, statuses, ages, and spreads of figures in units. No index level, strike or price. The table itself stays in `runtime/read2/` on the box |
