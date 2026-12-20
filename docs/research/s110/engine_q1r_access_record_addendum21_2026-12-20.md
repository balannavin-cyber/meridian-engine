# Q1-R access register — addendum 21 (20 Dec 2026)

**Written:** Sun 20 Dec 2026, 17:56 IST, read from the clock (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | PM-1 stage 1, part 2a (experiment register addendum 73) |
| Tables | those of the frozen text's section 6, through the ENTRY-1 reader: `gex_run_v2`, `gex_strike_v2`, `gex_strike_snapshots`, `option_chain_snapshots`, `gex_cycle_history`, `gamma_metrics`, `market_spot_snapshots`, `india_vix_history`, `futures_oi_eod`, `index_futures_snapshots`, `market_breadth_intraday`, `trading_calendar`, `data_contamination_ranges`. Read-only, `bin/roq.sh`, production box, run by the operator |
| Days | 24 Aug 2026 (with the reader's own look-back before it) to **26 Nov 2026 (NIFTY)** and **30 Nov 2026 (SENSEX)** |
| Reserved index-days inside that range | **none**; `refuse_reserved` is called on the window's ends and on every moment's day |
| What is printed | counts of states and answers, and the expected move in per cent of the index. No strike, price, open interest or index level |
