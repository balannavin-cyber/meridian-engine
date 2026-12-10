# futoi Stage 0a — field probe, `POST /v2/marketfeed/quote` — 2026-11-28 (Sat)
Lane futoi · `~/meridian-foi` · `foi/live-ingest` · read-only · no DB write, commit, push or branch change.
## a. Requests sent; responses by HTTP status
| req | recv (UTC, ms) | HTTP | body (bytes) | gap to prev (s) |
|---|---|---|---|---|
| 1 | 2026-11-28T11:16:00.432Z | 200 | 3332 | — |
| 2 | 2026-11-28T11:16:10.645Z | 200 | 3332 | 10.213 |
| 3 | 2026-11-28T11:16:20.869Z | 200 | 3332 | 10.224 |

Sent 3 of 3 planned · HTTP 200 on 3 of 3 · HTTP 429/401/403 on 0 of 3 · DH-904 or DH-901 in body on 0 of 3 · `STOPPED.md` not written.
## b, d, e. Keys present, values, raw format, cross-sample identity
Instrument block present for 4 of 4 instruments on 3 of 3 responses. One key set, identical across all 4 instruments and across 3 of 3 responses — 17 keys: `52_week_high, 52_week_low, average_price, buy_quantity, depth, last_price, last_quantity, last_trade_time, lower_circuit_limit, net_change, ohlc, oi, oi_day_high, oi_day_low, sell_quantity, upper_circuit_limit, volume`

| instrument (segment) | `oi` (units) | `volume` (units) | `last_price` (INR) | `last_trade_time` |
|---|---|---|---|---|
| NIFTY r1 58875 (NSE_FNO) | 12467325 | 3216915 | 25699.3 | `27/11/2026 15:39:59` |
| NIFTY r2 54749 (NSE_FNO) | 928265 | 270335 | 25852 | `27/11/2026 15:39:59` |
| SENSEX r1 1145756 (BSE_FNO) | 34480 | 24320 | 83780 | `27/11/2026 15:39:59` |
| SENSEX r2 1172959 (BSE_FNO) | 3275 | 1875 | 84350 | `27/11/2026 15:37:26` |

**b** `oi`, `volume` and `last_trade_time` are each present on 4 of 4 instruments and non-zero (non-empty, for the string) on 3 of 3 responses. `oi_day_high` / `oi_day_low`: key present on 4 of 4; non-zero on 3 of 3 for both NIFTY legs (12591540 / 12455885 and 965965 / 927810 units), and `0` units on 3 of 3 for both SENSEX legs. `average_price` present on 4 of 4 (NIFTY 25810.36 / 25974.13, SENSEX 84166.65 / 84624.23 INR). **d** Raw `last_trade_time` format, one example (NIFTY r1 58875): `27/11/2026 15:39:59` — `DD/MM/YYYY HH:MM:SS`, string, no timezone marker, no sub-second field. **e** `oi`, `volume` and `last_price` were identical across the 3 samples on 4 of 4 instruments: 1 distinct value per instrument per field, the value shown.
## c. `oi` modulo lot size
| instrument | `oi` (units) | `LOT_SIZE` (units per contract) | `oi mod lot` (units) | contracts (`oi / lot`) | samples |
|---|---|---|---|---|---|
| NIFTY r1 58875 | 12467325 | 65 | 0 | 191805 | 3 of 3 |
| NIFTY r2 54749 | 928265 | 65 | 0 | 14281 | 3 of 3 |
| SENSEX r1 1145756 | 34480 | 20 | 0 | 1724 | 3 of 3 |
| SENSEX r2 1172959 | 3275 | 25 | 0 | 131 | 3 of 3 |

Lot size was found — `dhan_scripmaster."LOT_SIZE"` (text) — so the alternate moduli (65/75 NIFTY, 20/10 SENSEX) were not printed; each modulus above is against that instrument's own lot. `volume mod LOT_SIZE`, computed from `probe_fields_samples.csv` with lot sizes read from the probe's `CONTRACTS`: NIFTY r1 0 (49491 contracts), NIFTY r2 0 (4159), SENSEX r1 0 (1216), SENSEX r2 0 (75) — **0 on 4 of 4 instruments on 3 of 3 samples**, so `volume` is labelled in units above.
## f1. Step 1a — from `capture_index_futures_snapshot_local.py`
| item | line | value |
|---|---|---|
| Dhan endpoint | `:50` | `https://api.dhan.co/v2/marketfeed/ltp` (`DHAN_LTP_URL`) — **ltp**, not `quote` |
| futures exchange-segment strings | `:66`, `:71` | NIFTY `NSE_FNO`; SENSEX `BSE_FNO` |
| index segment + security ids | `:60`, `:61` | `IDX_I`; NIFTY 13, SENSEX 51 |
| `dhan_scripmaster` select | `:161` | `SECURITY_ID, DISPLAY_NAME, INSTRUMENT, INSTRUMENT_TYPE, UNDERLYING_SYMBOL, SM_EXPIRY_DATE, SEGMENT, EXCH_ID` |
| `dhan_scripmaster` filter, re-validation, front-month pick | `:163`–`:167`, `:177`–`:183`, `:200`–`:204` | `UNDERLYING_SYMBOL=eq.<symbol>`, `INSTRUMENT=eq.FUTIDX`, `SM_EXPIRY_DATE=gte.<today, local date>`, `order=SM_EXPIRY_DATE.asc`, `limit=20`; then re-check `UNDERLYING_SYMBOL == symbol` and `INSTRUMENT == 'FUTIDX'`; then sort `SM_EXPIRY_DATE` ascending and take `[0]` |
| credential loading code + NAMES | `:13`–`:16`, `:41`–`:42`, `:47`, `:48` | optional `from dotenv import load_dotenv`; `load_dotenv()`; `DHAN_CLIENT_ID`, `DHAN_API_TOKEN` (also `:45` `SUPABASE_URL`, `:46` `SUPABASE_SERVICE_ROLE_KEY`) |
| request header NAMES | `:251`–`:256` | `Accept`, `Content-Type`, `access-token`, `client-id` |
## f2, f3. Step 1b — non-expired FUTIDX rows, FUTIDX extent, load timestamp (`bin/roq.sh`, `merdian_ro`)
| sym | rank | `SECURITY_ID` | `DISPLAY_NAME` | `SM_EXPIRY_DATE` | `LOT_SIZE` | `SEGMENT` | `EXCH_ID` | `INSTRUMENT_TYPE` |
|---|---|---|---|---|---|---|---|---|
| NIFTY | 1 | 58875 | `NIFTY DEC FUT` | 2026-12-29 | 65.0 | D | NSE | FUT |
| NIFTY | 2 | 54749 | `NIFTY JAN FUT` | 2027-01-25 | 65.0 | D | NSE | FUT |
| SENSEX | 1 | 1145756 | `SENSEX DEC  FUT` | 2026-12-31 | 20.0 | D | BSE | FUTIDX |
| SENSEX | 2 | 1172959 | `SENSEX JAN  FUT` | 2027-01-28 | 25.0 | D | BSE | FUTIDX |

| sym | FUTIDX rows, all | FUTIDX rows, non-expired | `max(SM_EXPIRY_DATE)` | `min(SM_EXPIRY_DATE)` |
|---|---|---|---|---|
| NIFTY | 3 | 2 | 2027-01-25 | 2026-11-23 |
| SENSEX | 3 | 2 | 2027-01-28 | 2026-11-26 |

Filter `SM_EXPIRY_DATE >= 2026-11-28`: rows returned 2 of 3 requested, per symbol, on 2 of 2 symbols. `SYMBOL_NAME` is empty (`''`) on 4 of 4 rows, so `DISPLAY_NAME` is the trading symbol carried; `INSTRUMENT_TYPE` differs by exchange — `FUT` (NSE) vs `FUTIDX` (BSE). Load or update timestamp column: **none exists** — of 29 columns in `public.dhan_scripmaster`, 0 carry a `timestamp%` or `date` data type and 0 match `(_at$|loaded|updated|created|ingest|load_ts|refresh)`; all 29 are `text`.
## f4. Step 2 — Dhan marketfeed and websocket call sites in this tree
| file:line | invoked by | IST time or cycle offset | calls per run |
|---|---|---|---|
| `capture_index_futures_snapshot_local.py:50,263` | cron `*/5 04-09 * * 1-5` and `0,5,10 10 * * 1-5`, one line per symbol | 09:35–15:25 IST every 5 min, then 15:30 / 15:35 / 15:40 IST | 1 POST (+ up to 3 retries, HTTP 429 only) |
| `capture_market_spot_snapshot_local.py:45,143` | cron `41 3 * * 1-5` | 09:11 IST, once per day | 1 POST (+ retries on 429) |
| `compute_gamma_metrics_local.py:119,289` (India VIX, `IDX_I` id 21) | orchestrator step 1–2 at `run_merdian_shadow_runner_aws.py:366`; cron `*/5 03-09 * * 1-5` and `0,5,10 10 * * 1-5` | 08:30–15:25 IST every 5 min, then 15:30 / 15:35 / 15:40 IST | 1 POST per symbol = 2 per cycle; no retry (returns `None`) |
| `preopen_probe.py:107` → `core/dhan_client.py:77,100` (`get_ltp`) | cron `39 3 * * 1-5`; `get_ltp`'s only in-tree caller | 09:09 IST, once per day | 1 POST (+ 1 retry, plain ERROR only) |
| `ingest_breadth_intraday_local.py:64,433` · `ingest_ad_intraday_local.py:32,156` · `capture_spot_1m.py:52,118` · `ingest_breadth_intraday_local.BEFORE_BATCH_FIX.py:344`–`355` | absent from `crontab -l`, no runner step — **NOT SCHEDULED** (for `capture_spot_1m.py`, v2 is scheduled instead; the `BEFORE_BATCH_FIX` file is a backup copy with no importer) | **NOT ESTABLISHED** | `ceil(n_ids / 1000)` POSTs for the breadth site (`LTP_BATCH_SIZE=1000`, `:70`); 1 POST for the other three |
| `stage1_auth_smoke.py:114` · `pull_token_from_supabase.py:27,275` | no cron line, no runner step — manual only | not applicable (manual) | 1 POST each |

All in-scope sites are `/v2/marketfeed/ltp`: `/v2/marketfeed/quote` call sites 0, `/v2/marketfeed/ohlc` call sites 0, `wss://` occurrences 0 — **no Dhan websocket is opened anywhere in this tree** (`ws_feed_zerodha.py` is the Zerodha/Kite feed; its sole Dhan mention is prose at `:13`). Adjacent Dhan endpoints, recorded but outside the quote/ltp/ohlc/websocket scope: `capture_spot_1m_v2.py:86` and `preopen_probe.py:116` (`/v2/charts/intraday`); `core/dhan_client.py:113,120` (`/v2/optionchain`, `/v2/optionchain/expirylist`) called from `ingest_option_chain_local.py:435,478,593`.
## g1. READINGS (simplest reading taken, not asked)
1. The box timezone is `Etc/UTC`, so every crontab hour in §f4 was converted as IST = UTC + 05:30 (verified: `date -u` 11:09:36 vs `TZ=Asia/Kolkata date` 16:39:36, same instant).
2. "First THREE non-expired FUTIDX contracts" yielded two per symbol, so the probe body carries 4 instruments, not 6; SENSEX's two legs carry different `LOT_SIZE` (20 and 25 units), so §c is computed per instrument against its own lot, not one lot per symbol.
3. `./bin/roq.sh` worked in this tree (byte-identical, 8363 bytes, to `~/meridian-cc/bin/roq.sh`), so the absolute-path fallback was not used. Every read emitted a Postgres collation-version-mismatch WARNING, which does not affect the result sets. "Non-zero" for `last_trade_time` read as non-empty, the field being a string. The §a gap column is computed from the `recv` timestamps, taken immediately before each POST, not from the responses. A fourth output file, `probe_fields_keys.json`, carries the per-instrument key sets and per-request statuses, which the CSV's fixed 12 columns cannot.
4. This tree holds no `.env` and `~/.env` does not exist, so a bare `load_dotenv()` would load nothing; the probe names `/home/ssm-user/meridian-engine/.env` explicitly and reads it in-process under the same variable names. Nothing in that tree was cd'd into, edited or executed, and no `.env` was opened, printed, grepped or copied by the session. "Standard library only" was taken as binding on the probe's own logic (`urllib.request`, `json`, `csv`, `datetime`); the credential load mirrors the capture script's optional `dotenv` import, that being the capture script's own mechanism.
## g2. NOT VERIFIED
1. `dhan_scripmaster` holds 2 non-expired FUTIDX rows per symbol; the exchange lists 3 monthly contracts (far month 2027-02 expected). Not established whether the far month is missing from the table or the table is stale.
2. The engine makes no `/v2/marketfeed/quote` call in this tree; whether the quote endpoint's rate limit is separate from the ltp endpoint's was not established.
3. `last_trade_time`'s timezone is not stated anywhere in the response and was not established; IST is not asserted here.
4. Whether `oi mod lot == 0` and `volume mod lot == 0` hold intraday was not tested: all 3 samples carry one frozen post-close value per instrument (§e), so §c rests on 1 distinct value per instrument, not 3.
5. Whether `oi_day_high` / `oi_day_low` reading `0` units for both SENSEX legs is a BSE_FNO property, a post-close artefact or a vendor gap was not established — 1 observation window, 0 intraday samples.
6. The IST offsets in §f4 are cron *firing* times; the second within the minute at which each POST is actually sent was not measured. `run_ingest.sh` and `ingest_option_chain_local.py` were read for Step 2 and reach no marketfeed endpoint; their rate-limit interaction with the §f4 sites was not measured.
## g3. Files written (all under `docs/research/futoi/stage0/`)
`futoi_dhan_quote_probe_fields.py` 12079 bytes · `sample_response_fields.json` 7514 bytes (key-name scan clean — 0 keys containing `token` or `client`) · `probe_fields_samples.csv` 1457 bytes (12 data rows = 4 instruments × 3 responses, plus 1 header) · `probe_fields_keys.json` 7002 bytes · `futoi_stage0a_fields_2026-11-28.md` (this file). `STOPPED.md` was not written — no stop condition fired. No file was created outside this directory.
