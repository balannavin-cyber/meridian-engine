# Q1-R access register — addendum 17 (20 Dec 2026)

**Written:** Sun 20 Dec 2026, 06:20 IST (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | SPOT-1 counting stage (experiment register addenda 61, 62) |
| Tables | `public.hist_spot_bars_5m` (index open, high, low, close per five minutes) and `public.data_contamination_ranges`, read-only through `bin/roq.sh` on the production box, run by the operator |
| Days | from the first session held to **26 Nov 2026 (NIFTY)** and **30 Nov 2026 (SENSEX)** |
| Reserved index-days inside that range | **none**. The first NIFTY reserved day is 27 Nov and the first SENSEX reserved day is 1 Dec; SENSEX 27 and 30 Nov are on the free list |
| Guard | the query's upper bound is the window end; rows on or after it are discarded; `refuse_reserved` is called on every session used |
| Operator's condition | 06:00 IST: "Dont use reserve days" |
| What is printed | counts, percentages, dates of sessions used or dropped. No index level is printed |
