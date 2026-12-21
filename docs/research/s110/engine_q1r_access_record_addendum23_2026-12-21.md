# Q1-R access register — addendum 23 (21 Dec 2026)

**Written:** Mon 21 Dec 2026, 06:02 IST, read from the clock (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | Diagnostic for PM-1 stage 1 part 2b: why the SENSEX credit parity check failed on 34 of 70 entries (experiment register addendum 78) |
| Tables | `option_chain_snapshots`, `gex_run_v2`; the two legs of each baseline SENSEX entry, in the five minutes from its entry time. Read-only, production box, run by the operator |
| Days | SENSEX baseline entry days only, 24 Aug to 30 Nov 2026 |
| Reserved index-days inside that range | **none**; `refuse_reserved` is called on every day read |
| What is printed | counts of entries by: runs in the entry's five-minute point, whether the first has a V2 row, repeated legs, and whether the stored baseline quotes equal each run's. No strike, price or level |
