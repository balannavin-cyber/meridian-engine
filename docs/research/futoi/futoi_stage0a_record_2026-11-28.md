<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_stage0a_record_2026-11-28.md -->
# Live futures OI — Stage 0a record (MR-FOI3, Sat 2026-11-28)

Box files (uncommitted, `~/meridian-foi` branch `foi/live-ingest` at `b24ff39`, `docs/research/futoi/stage0/`): `futoi_stage0a_fields_2026-11-28.md`, `futoi_stage0a_farmonth_2026-11-28.md`, `futoi_dhan_quote_probe_fields.py`, `farmonth_column_check.py`, `farmonth_quote_probe.py`, `sample_response_fields.json`, `farmonth_quote_sample.json`, `probe_fields_samples.csv`, `probe_fields_keys.json`. 4 quote requests in total (3 + 1), HTTP 200 on 4 of 4, no stop condition, no DB write, no commit.

## Facts for Stage 1

| # | Fact | Evidence |
|---|---|---|
| 1 | `POST /v2/marketfeed/quote` returns one 17-key block per index future; key set identical on 6 of 6 contracts and every response: 52_week_high, 52_week_low, average_price, buy_quantity, depth, last_price, last_quantity, last_trade_time, lower_circuit_limit, net_change, ohlc, oi, oi_day_high, oi_day_low, sell_quantity, upper_circuit_limit, volume | fields §b, farmonth §3 |
| 2 | `oi` and `volume` are in **index units**: `mod LOT_SIZE = 0` on 6 of 6 contracts (one post-close value each); contracts = units ÷ that contract's lot | fields §c, farmonth §3 |
| 3 | **Lot differs between contracts of one index**: SENSEX Dec 20, Jan 25, Feb 25; NIFTY 65 on all three. Store lot per row | fields §f2, farmonth §2 |
| 4 | `last_trade_time` is a string `DD/MM/YYYY HH:MM:SS`, no timezone. IST is likely (15:39:59 post-close) but NOT VERIFIED → store raw; 0b checks against receive time | fields §d |
| 5 | SENSEX `oi_day_high`/`oi_day_low` = 0 on both legs; do not use | fields §b |
| 6 | Engine calls **no** quote endpoint and no Dhan websocket. Scheduled Dhan marketfeed calls are all `ltp`: futures snapshot and VIX at each 5-min cron mark (second :00 of the firing minute, by cron), 09:09 and 09:11 once. A writer call at second :30 is clear of all of them. Quote-vs-ltp rate-limit sharing NOT VERIFIED | fields §f4 |
| 7 | **`dhan_scripmaster` lacks the far month** (NIFTY FEB 67118, SENSEX FEB 838045 present in Dhan's public CSV and quotable). Loader `reload_dhan_scripmaster.py` runs by cron `30 01 1,15 * *` (07:00 IST on the 1st and 15th) with no row filter; so after each monthly expiry the new far month is missing until the next 1st/15th load. Loader writes no `script_execution_log` row; table has no load timestamp | farmonth §1–2 |
| 8 | Far-month size today: NIFTY FEB 128,440 units (1,976 contracts) ≈ 1.0 % of NIFTY near OI 12,467,325; SENSEX FEB 25 units (1 contract) | farmonth §3, fields §c |
| 9 | Resolver fields kept by the loader's allow-list: all 7 used; `SYMBOL_NAME` dropped (empty column) | farmonth §1 |

## Proposed TD (lane prefix, allocated on approval of FOI3 close inputs)

- **TD-FOI3-NEW-1** — `dhan_scripmaster` reload runs only on the 1st and 15th, so the third monthly future is absent for up to ~15 days after each monthly expiry; the loader writes no `script_execution_log` row and the table has no load timestamp. Engine-owned (cron, loader). Options for the engine: run the reload daily at 07:00 IST (35 MB public file), or the day after each monthly expiry; add ExecutionLog. Interim: the writer writes the contracts that resolve and records `contracts_resolved` per minute.
