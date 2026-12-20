# Q1-R access register — addendum 22 (20 Dec 2026)

**Written:** Sun 20 Dec 2026, 20:05 IST, read from the clock (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | PM-1 stage 1, part 2b (experiment register addendum 77) |
| Tables | `option_chain_snapshots` (every strike of the runs named by the moments), `gex_run_v2`, and through the ENTRY-1 reader's loader the tables of addendum 21. Read-only, `bin/roq.sh`, production box, run by the operator |
| Days | 24 Aug 2026 (with the reader's own look-back before it) to **26 Nov 2026 (NIFTY)** and **30 Nov 2026 (SENSEX)** |
| Reserved index-days inside that range | **none**; `refuse_reserved` is called on the window's ends and on every moment's day |
| What is printed | counts of states and answers; credit as a per cent of the spread's width; skew in volatility points; shares of gross gamma. No strike, option price, open interest figure or index level |
