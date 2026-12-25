<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_h2_apply_and_e4_first_auto_record_2026-12-10.md -->
# H2 Board views applied, and E4's first automatic runs (record, 9–11 Dec 2026)

**Lane:** FOI (MR-FOI5) · **Status:** record of operator actions and read-backs. Closes MR-FOI4 §4 items 1, 2 and 3. All SQL was run by the operator in the Supabase SQL editor; Claude ran none. **Updated 10 Dec ~20:00 IST:** §2a adds the 10 Dec E4 day and the BSE delay check. **Updated 11 Dec ~20:10 IST:** §2b adds the 11 Dec E4 day (day 3 of 5 per R5-C), the first live proof of R5-B (`fb409ba`) and of the item 8 heartbeat fix.

## 1. The 9 Dec live verdict (item 1)

- **Heartbeat** `~/futoi-1m/2026-12-09/heartbeat.json`: `state verdict`, `reason pass`, `rows_written` 2,352, `exit_code` 0, `peak_rss_kb` 33,692 (about 33 MB), contracts NIFTY 3 / SENSEX 3, no latch, last updated 10:25:43Z (15:55:43 IST). `rows_expected_so_far` null (the known cosmetic fault, item 8).
- **Table cross-check:** `futures_oi_1m` for 2026-12-09: 6 contracts × 392 rows = 2,352.
- Read 10 Dec ~06:40 IST (the checks were not done on the evening of 9 Dec).

## 2. E4: the first automatic run (item 3)

**Rows:** `futures_oi_eod` for 2026-12-09: NIFTY 3, SENSEX 3.

**Timers (10 Dec ~06:45 IST):** `futoi-eod.timer` last fired 9 Dec 14:30 UTC (20:00 IST), next 10 Dec 11:45 UTC (17:15 IST). `futoi-1m.timer` next 10 Dec 03:40 UTC (09:10 IST).

**Ledger** (`script_execution_log`, `capture_futures_oi_eod`, 9 Dec, IST):

| Run | exit_reason | actual_writes |
|---|---|---|
| 17:15, 17:30 | SKIPPED_NO_INPUT ("waiting") | none |
| 17:45, 18:00, 18:15 | SKIPPED_NO_INPUT ("waiting") | `futures_oi_eod` 3 each |
| 18:30 | SUCCESS | `futures_oi_eod` 6 |
| 18:45 … 20:00 (6 runs) | SUCCESS | none |

**Publication times**, from `futures_oi_eod.loaded_at` (first insert; the upsert does not rewrite `loaded_at`):

| Exchange | File | First loaded (IST) | Published between (IST) |
|---|---|---|---|
| **BSE** (SENSEX) | `BhavCopy_BSE_FO_0_0_0_20261209_F_0000.CSV` | 17:45:12 | 17:30 and 17:45 |
| **NSE** (NIFTY) | `BhavCopy_NSE_FO_0_0_0_20261209_F_0000.csv` | 18:30:10 | 18:15 and 18:30 |

On 9 Dec, BSE published first and NSE second, both later than designer brief v3 §4a assumed ("NSE about 15:30–16:00; BSE after 16:45"). The 17:15 timer start found neither file.

**Two observations for the engine (no change made at the time):**
1. **Ledger label.** The 17:45, 18:00 and 18:15 runs are recorded `SKIPPED_NO_INPUT` / "waiting" although each wrote 3 rows: the BSE rows were re-upserted on every run until the NSE file arrived. Harmless (idempotent upsert; `loaded_at` kept), but the ledger reads "skipped" for runs that wrote. **Ruled R5-B; fixed in `fb409ba` (deployed 10 Dec ~20:06 IST); proven live 11 Dec (§2b).**
2. **Timer.** The six runs after the 18:30 success do nothing (no writes). **Ruled R5-C: no change until five days of publication times exist.**

**Not obtained:** the unit journal (`sudo journalctl -u futoi-eod.service`, 17:40–18:35 IST, filtered) printed no matching lines, so the exchange order comes from `loaded_at` only.

## 2a. E4 on 10 Dec (publication times, day 2 of 5)

**Rows:** `futures_oi_eod` for 2026-12-10: NSE/NIFTY 3, BSE/SENSEX 3.

**Ledger** (10 Dec, IST; old code `1033a2e` still deployed):

| Run | exit_reason | actual_writes |
|---|---|---|
| 17:15 … 18:15 (5 runs) | SKIPPED_NO_INPUT ("waiting") | none |
| 18:30, 18:45, 19:00 | SKIPPED_NO_INPUT ("waiting") | `futures_oi_eod` 3 each (NSE re-upserted; the R5-B label fault again) |
| 19:15 | SUCCESS | `futures_oi_eod` 6 |
| 19:30, 19:45 | SUCCESS | none |

**Publication times** (from `loaded_at`):

| Exchange | File | First loaded (IST) | Published between (IST) |
|---|---|---|---|
| **NSE** (NIFTY) | `BhavCopy_NSE_FO_0_0_0_20261210_F_0000.csv` | 18:30:11 | 18:15 and 18:30 |
| **BSE** (SENSEX) | `BhavCopy_BSE_FO_0_0_0_20261210_F_0000.CSV` | 19:15:15 | 19:00 and 19:15 |

**BSE delay check (10 Dec ~19:09 IST, production box, `curl` with the loader's User-Agent and Referer):** the 10 Dec URL returned HTTP 200 with BSE's HTML home page (16,612 bytes), which the loader correctly classes `not_published`; the 9 Dec URL returned HTTP 200, 161,246 bytes, starting `TradDt,BizDt,…`. So BSE was serving the box normally and the 10 Dec file was simply not yet published. The 19:15 run loaded it.

## 2b. E4 on 11 Dec (publication times, day 3 of 5; first day on `fb409ba`)

**Rows:** `futures_oi_eod` for 2026-12-11: BSE/SENSEX 3, NSE/NIFTY 3.

**Ledger** (11 Dec, IST; `fb409ba` deployed):

| Run | exit_reason | notes | actual_writes |
|---|---|---|---|
| 17:15 | SKIPPED_NO_INPUT | "waiting" | none |
| 17:30, 17:45, 18:00, 18:15, 18:30 | **SUCCESS** | **"partial: NIFTY waiting; wrote SENSEX"** | `futures_oi_eod` 3 each |
| 18:45 | SUCCESS | — | `futures_oi_eod` 6 |
| 19:00 … 20:00 (5 runs) | SUCCESS | — | none |

**R5-B proven live:** every run that wrote SENSEX while NIFTY was unpublished closed `SUCCESS` with the partial note; the run that wrote nothing stayed `SKIPPED_NO_INPUT` / "waiting". The re-upsert of the already-loaded exchange on later runs continues, as scoped (out of scope of R5-B).

**Publication times** (from `loaded_at`):

| Exchange | File | First loaded (IST) | Published between (IST) |
|---|---|---|---|
| **BSE** (SENSEX) | `BhavCopy_BSE_FO_0_0_0_20261211_F_0000.CSV` | 17:30:12 | 17:15 and 17:30 |
| **NSE** (NIFTY) | `BhavCopy_NSE_FO_0_0_0_20261211_F_0000.csv` | 18:45:10 | 18:30 and 18:45 |

**NSE check (11 Dec ~20:06 IST, production box):** the 11 Dec zip returned HTTP 200, 1,275,360 bytes, first bytes `PK\003\004` (a zip). Consistent with the 18:45 load.

**Three days so far:**

| Day | NSE published between | BSE published between | First |
|---|---|---|---|
| Wed 9 Dec | 18:15–18:30 | 17:30–17:45 | BSE |
| Thu 10 Dec | 18:15–18:30 | 19:00–19:15 | NSE |
| Fri 11 Dec | 18:30–18:45 | 17:15–17:30 | BSE |

NSE: 18:15–18:45 on all three days. BSE: 17:15–19:15 (a two-hour spread; latest on Thursday, the SENSEX weekly expiry, not established as the cause). No file has appeared before 17:15, so the 17:15 timer start has never been early enough to matter; the last useful run so far was 19:15. R5-C: no timer change until five days exist (two more trading days, 14–15 Dec).

**Item 8 proven live (11 Dec verdict):** `~/futoi-1m/2026-12-11/heartbeat.json`: `verdict` / `pass`, `rows_written` 2,352, **`rows_expected_so_far` 2,352** (null before `fb409ba`), `exit_code` 0, `peak_rss_kb` 33,896, no latch; `futoi-1m.timer` next Mon 14 Dec 03:40 UTC.

## 3. H2 apply (item 2)

**When:** 10 Dec ~06:45 IST, not after 16:00 on 9 Dec as ruled (R3-H, change 3). The ruling's purpose was that R2 shows a full session. Before the writer's first 10 Dec row (09:15:30 IST), the view's latest session is the complete 9 Dec session, so R2 still reads the full 784 rows. Every read-back below was completed by ~06:50 IST.

**Pre-checks (each run on its own): all pass.**

| Check | Result |
|---|---|
| P1 types | `market_spot_snapshots`: `ts` timestamptz, `symbol` text, `spot` numeric. `fyers_futures_bars_1m`: `underlying` text, `expiry_date` date, `ts` timestamptz, `oi` bigint, `close` numeric. `futures_oi_eod`: `trade_date` date, `symbol` text, `expiry_date` date, `lot_size` integer, `oi_units` bigint, `close_price` numeric. |
| P2 spellings | `NIFTY` 1,131 rows, `SENSEX` 1,131 rows (3 days); last `ts` 9 Dec 10:30:03Z (16:00 IST) |
| P3 indexes | `futures_oi_1m_pk` UNIQUE (`symbol`, `expiry_date`, `ts`); `fyers_futures_bars_1m_pkey` UNIQUE (`underlying`, `expiry_date`, `ts`); `idx_market_spot_snapshots_symbol_ts` (`symbol`, `ts DESC`) |

**Forward SQL:** the FINAL §4 text, one execution as `postgres`. Result "Success. No rows returned".

**Read-backs (each run on its own): all pass.**

| # | Expected | Result |
|---|---|---|
| R1 | both `{security_invoker=false}`; no public entry; `anon` and `authenticated` cannot SELECT | both views `{security_invoker=false}`; ACL `{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres}`; `has_public_entry` f, `anon_select` f, `authenticated_select` f. `service_role` is the Supabase default (R3-J). |
| R2 | 784 rows, 09:15–15:55, the latest session | 784 rows, 2 symbols, 09:15–15:55, day 2026-12-09 |
| R3 | 0, 0 | `gap_with_value` 0, `zero_f` 0 |
| R4 | 0 | `nifty_unheld` 0 |
| R5 | 0 | `unflagged_late` 0 |
| R6 | view F = hand F, `src` live | 11:00: NIFTY 209,796.00 = 209,796.00; SENSEX 1,860.00 = 1,860.00; both `live` |
| R7 | view F = hand F | 2026-12-09: NIFTY 207,350.00 = 207,350.00; SENSEX 1,844.00 = 1,844.00; `day_state` ok; `day_class` long_unwinding for both |
| R8 | under 1 s (stop if over) | **Execution Time 44.806 ms**; planning 5.367 ms; shared hit 11,799 buffers, no reads |

**R8 plan notes (for the engine; no stop):**
- The live join (`cm`) hashes **all of `futures_oi_1m`** (Seq Scan, 17,072 rows, 349 buffers) rather than using the PK. That cost grows by about 2,352 rows a trading day (roughly 590,000 rows in a year), so the timing will rise over time. It is far under 1 s today; worth re-reading R8 after a few months, or when the Board tile reads it.
- The Fyers fallback uses `fyers_futures_bars_1m_pkey` (2,352 index probes, 0 hits on a fully live day).
- The spot lookup uses `idx_market_spot_snapshots_ts` with a symbol filter (784 probes, 1 row each).
- `prev_off` scans `futures_oi_eod` (401 rows) with a per-row subplan; trivial at this size.

## 4. State after this record

- `v_futoi_board_minute` and `v_futoi_board_day` exist; only `postgres` (and `service_role`, by default) can read them. **No role, grant or route** until the engine builds the Board tile (R3-L).
- H2 closed by the engine (R5-A).
- R5-B and item 8 live on `fb409ba` (on `main` via PR #36, merge `b3b8c5c`); deployed tree `~/futoi-1m-code` = `fb409ba`, `.prev` = `1033a2e`.
- `futoi_board_view_FINAL_2026-12-09.md` becomes a GO file at this session's close (P4), its git copy already on `main`.
