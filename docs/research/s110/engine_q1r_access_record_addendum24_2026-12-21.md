# Q1-R access register — addendum 24 (21 Dec 2026)

**Written:** Mon 21 Dec 2026, 07:51 IST, read from the clock (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | OPEN-1 (experiment register addenda 83, 84) |
| Tables | `market_spot_snapshots`: the index, 09:15 to before 10:00 IST of each day. Read-only, production box, run by the operator |
| Days | 24 Aug 2026 to **26 Nov 2026 (NIFTY)** and **30 Nov 2026 (SENSEX)**; only the baseline's entry days are used |
| Reserved index-days inside that range | **none**; `refuse_reserved` is called on every entry day and the window ends before each index's first reserved day |
| What is printed | counts of candle colours, positions and rupees of recorded results. No index level is printed or stored |
