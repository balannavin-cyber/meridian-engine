# futoi Stage 0a — far-month check: why `dhan_scripmaster` holds 2 of 3 tradeable FUTIDX rows — 2026-11-28 (Sat)
Lane futoi · `~/meridian-foi` · `foi/live-ingest` · read-only · no DB write, commit, push or branch change. Resolves NOT VERIFIED item 1 of `futoi_stage0a_fields_2026-11-28.md`.
## 1. Files in this tree that write `dhan_scripmaster`
| file:line (write) | source it reads | filter applied before writing | invoked by |
|---|---|---|---|
| `reload_dhan_scripmaster.py` — staging clear `:271`, staging insert `:289`, swap RPC `:321`; allow-list `:85`–`:95`, applied `:210`–`:211` | `--csv` > env `DHAN_SCRIPMASTER_CSV` > `--url` > env `DHAN_SCRIPMASTER_URL` > `DEFAULT_SCRIPMASTER_URL` `:62` = `https://images.dhan.co/api-data/api-scrip-master-detailed.csv` | **column** allow-list only; row kept if ≥1 allow-listed column survives (`:213`). **No `INSTRUMENT`, expiry or row-count filter.** `CHUNK_SIZE=1000` `:70` is pagination, not a cap. The gate `:239`–`:261` checks FUTIDX latest expiry ≥ current month and aborts before any write — it drops no rows | cron line 54 of `crontab -l`, verbatim: `30 01 1,15 * * cd /home/ssm-user/meridian-engine && source .env && /usr/bin/python3 reload_dhan_scripmaster.py --apply >> logs/scripmaster.log 2>&1` |
| `reload_dhan_scripmaster_from_csv.py` — DELETE all rows `:199`, INSERT `:214`; allow-list `:57`–`:99` | hardcoded `CSV_PATH` `:43` = `C:\gammaenginepython\api-scrip-master-detailed.csv` (Windows/Local) | same 41-name column allow-list; same absence of any row filter | no cron line and no runner step — interactive `input("YES")` `:280`, manual only |

**The "2026-11-15 run" is a computed firing date, not an observed run.** `30 01 1,15 * *` is UTC on the box (`/etc/timezone` = `Etc/UTC`) = 07:00 IST on the 1st and 15th of each month; the latest firing date at or before today, 2026-11-28, is therefore **2026-11-15 07:00 IST**, derived from the cron expression and today's date alone. Nothing in reach establishes that the run occurred: `script_execution_log` holds **0 rows** of 0 matching `script_name ILIKE '%scripmaster%'` or `'%scrip_master%'` (neither loader imports `ExecutionLog`), the table carries no load-timestamp column, and the one artefact that would settle it — `logs/scripmaster.log` — sits in `~/meridian-engine`, which this lane's conditions put out of bounds. Not writers, though they name the table: `sql/2026-10-06_s90_dh905_scrip_map_remap.sql:42` reads it in a `NOT EXISTS` (its write target is `dhan_scrip_map`); `sql/2026-11-03_s104_anon_shrink_ROLLBACK.sql:31`–`32` is a `GRANT` rollback. Allow-list vs today's CSV, computed by `farmonth_column_check.py`: 32 named CSV headers, 41 allow-list names, **15 kept, 17 dropped**, 26 allow-list names absent from the CSV. All 7 fields the futures resolver uses (`SECURITY_ID`, `INSTRUMENT`, `UNDERLYING_SYMBOL`, `SM_EXPIRY_DATE`, `LOT_SIZE`, `DISPLAY_NAME`, `INSTRUMENT_TYPE`) are kept, so **no FUTIDX row can be dropped by this filter**. `SYMBOL_NAME` is in the CSV and *not* in the allow-list — which is why §f2 of the fields report found it empty on 4 of 4 live rows.
## 2. Source CSV — index futures for NIFTY and SENSEX, expiry ≥ 2026-11-28
| sym | `SECURITY_ID` | `DISPLAY_NAME` | `SM_EXPIRY_DATE` | `LOT_SIZE` (units/contract) | `INSTRUMENT_TYPE` | `EXCH_ID` | in `dhan_scripmaster`? |
|---|---|---|---|---|---|---|---|
| NIFTY | 58875 | `NIFTY DEC FUT` | 2026-12-29 | 65.0 | FUT | NSE | yes |
| NIFTY | 54749 | `NIFTY JAN FUT` | 2027-01-25 | 65.0 | FUT | NSE | yes |
| NIFTY | 67118 | `NIFTY FEB FUT` | 2027-02-23 | 65.0 | FUT | NSE | **no** |
| SENSEX | 1145756 | `SENSEX DEC  FUT` | 2026-12-31 | 20.0 | FUTIDX | BSE | yes |
| SENSEX | 1172959 | `SENSEX JAN  FUT` | 2027-01-28 | 25.0 | FUTIDX | BSE | yes |
| SENSEX | 838045 | `SENSEX FEB  FUT` | 2027-02-25 | 25.0 | FUTIDX | BSE | **no** |

Credential needed: none — public URL, `curl` with no header. HEAD: HTTP 200, `content-length` 36759739 bytes (35.06 MiB, under the 100 MB cap), `content-type` `application/octet-stream`, `last-modified` Sat 28 Nov 2026 02:50:07 GMT, `etag` `d3ad87e44cfb5d01dc2f9664008cc744`. Downloaded once. Of all `INSTRUMENT='FUTIDX'` rows with `UNDERLYING_SYMBOL IN ('NIFTY','SENSEX')` — 6 rows — **6 of 6 carry expiry ≥ 2026-11-28, i.e. 3 of 3 per symbol on 2 of 2 symbols.** The live table also holds 3 FUTIDX rows per symbol, but its oldest is already expired (NIFTY 2026-11-23, SENSEX 2026-11-26), leaving 2 of 3 tradeable.
## 3. One `POST /v2/marketfeed/quote` for the two absent contracts
| instrument (segment) | keys | `last_price` (INR) | `oi` (units) | contracts (`oi / lot`) | `oi mod lot` (units) | `volume` (units) | `last_trade_time` | `average_price` (INR) |
|---|---|---|---|---|---|---|---|---|
| NIFTY 67118 (NSE_FNO) | 17 | 26030.2 | 128440 | 1976 | 0 | 103090 | `27/11/2026 15:39:58` | 26134.68 |
| SENSEX 838045 (BSE_FNO) | 17 | 85532.7 | 25 | 1 | 0 | 25 | `27/11/2026 10:18:01` | 85532.7 |

Requests sent 1 of 1 planned · HTTP 200 on 1 of 1 · HTTP 429/401/403 on 0 of 1 · DH-904 or DH-901 in body on 0 of 1 · no retry attempted · instrument block returned for 2 of 2 instruments · key set 17 keys, identical to the 17 in §b of the fields report · `STOPPED.md` not written. Both absent contracts are quotable at the vendor today.
## 4. Source file disposed (step 4)
`scripmaster_source_2026-11-28.csv` — 36759739 bytes, sha256 `417434449e2b28d4529bcb4a5810cb8b0e404444499dc45f14e842084a5a3e19`, both recomputed immediately before the delete and matching the values taken at download, then **deleted**. It was source data, not a record.
## READINGS
1. "Writes `dhan_scripmaster`" read as reaching the live table or its staging table: 2 Python files. The two `sql/` files that name the table only read it or re-`GRANT` it, and are listed as non-writers rather than omitted.
2. `script_execution_log` was matched on `script_name`, case-insensitively, on both spellings. 0 rows is absent instrumentation, not a failed run; that relation has no `rows` column — its write-count column is `actual_writes` (jsonb).
3. Step 3's "those contracts only" read as the 2 absent ones in one request (the step says one POST), reusing the fields probe's `clock_guard`, `load_credentials`, `post_quote`, `bad_key_names` and `instrument_block` by import, so the credential load and headers are the same code, not a copy.
4. The HEAD size was read from `content-length` via `curl -sI`; no credential was sent on either the HEAD or the GET.
## NOT VERIFIED
1. **The far month is present at the vendor, absent from the table, and no loader filter can drop it** (§1, §2). What remains unestablished is *when* the table was last loaded — see §1: no load-timestamp column, 0 execution-log rows, and the loader's log file out of bounds. The live content (one expired contract plus Dec and Jan, on both symbols) is *consistent with* a load before NIFTY's 2026-11-23 expiry and with the `1,15` cron, but that is an inference from the rows, not a measurement.
2. Whether the 2026-11-15 firing actually ran, and whether the February contract existed in the vendor CSV on that date, were not established — the vendor publishes one current file and no dated history was fetched.
3. `SENSEX 838045` shows `oi` 25 units = 1 contract and `volume` 25 units = 1 contract with a 10:18:01 last trade; whether that is genuine thin far-month interest or a single print was not established (1 observation, 0 intraday samples).
4. The effect on the live engine was not tested. `capture_index_futures_snapshot_local.py` sorts expiry ascending and takes `[0]` (`:200`–`:204`), so it resolves the nearest non-expired contract and is unaffected by a missing far month — read from the code, not observed on a live cycle.
5. The 17 dropped CSV columns were not checked against the live table's 29 columns for any consequence other than `SYMBOL_NAME`, which alone was traced to an observed empty column.
## Files written (all under `docs/research/futoi/stage0/`)
`futoi_stage0a_farmonth_2026-11-28.md` (this file) · `farmonth_column_check.py` 1452 bytes · `farmonth_quote_probe.py` 3627 bytes · `farmonth_quote_sample.json` 3787 bytes (key-name scan clean — 0 keys containing `token` or `client`). Deleted after use: `scripmaster_source_2026-11-28.csv` (§4) and the `__pycache__` directory the two scripts left. No file was created outside this directory.
