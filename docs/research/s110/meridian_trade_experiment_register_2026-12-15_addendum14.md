# MERIDIAN TRADE — Experiment register, addendum 14 (15 Dec 2026)

**Written:** 15 Dec 2026, 21:42 IST (engine lane, S110), before the first run of READ-1 stage 0.

## 1. The inputs as stored (stage 0, check 5, first read)

Read on the box 15 Dec 2026, 16:03 UTC; column names, dates and counts only; no reserved day.

| Input | Table | First to last date (NIFTY) | Days |
|---|---|---|---|
| V2 gamma | `gex_run_v2` | 25 May to 26 Nov 2026 | 124 (9,640 runs) |
| Walls, corridor | `gex_cycle_history` | 5 Oct to 26 Nov 2026 | 35 (2,858 rows with a put wall) |
| Futures OI, end of day | `futures_oi_eod` | 1 Sep to 26 Nov 2026 | 58 |
| VIX within the day | `gamma_metrics.vix` | 12 Jun to 26 Nov 2026 | 115 |
| Spot path | `market_spot_snapshots` | 15 Feb to 26 Nov 2026 | not counted |
| VIX official close | `india_vix_daily` | not yet read; the runner prints it | |
| Basis | `index_futures_snapshots` | not yet read; the runner prints it | |

SENSEX: V2 125 days; walls 5 Oct to 30 Nov; futures from 1 Sep; `gamma_metrics` from 10 Jun.

## 2. Stage 0 build record

| Field | Entry |
|---|---|
| Code | branch `engine/s110-read1-stage0`, commit `06e8788` on `197154a`; patch `s110_read1_stage0.patch`, sha256 `38cbebc1dfe73f422065b7174351d92304759811726510a960ab5ba40b97b238` |
| Files | `merdian_compute/situations/readsheet.py` (pure), `run_read1_stage0.py` (`READ1-S0-v1`), `tests/test_read1_stage0.py` |
| Test | `READ1 STAGE0 PASS (8/8 cells; mutants caught 16/16)` on Python 3.13 and 3.11 in the engine's sandbox. Includes the prefix property: every stored value after an observation is altered and the observation must not change |
| Output | `runtime/x1_put_wall/READ1-S0-<SYMBOL>-<window>.jsonl` and one printed row per hypothesis |
| What it reads | readings and their stored-at times only. No spot, quote or reading later than an observation's base run enters that observation. No outcome is computed |

## 3. Readings of the frozen text made in the build (fixed before the run)

1. **The run index is `gex_run_v2`.** The base run of an observation is the earliest front-expiry run at or after the grid time, within 10 minutes. Chain rows are joined to it by `run_id`. An observation with no such run is MISSING for every reading.
2. **"Known at the time" has a number.** An input stored more than 15 minutes after the grid time is treated as not known, and its reading is UNKNOWN. For V2, which is a backfill, the stored-at time is that of the run's rows in `gex_strike_snapshots` (v1.4 A1.3). The 15 minutes is the 10-minute run window plus one 5-minute cycle; it is not tuned.
3. **The decision time** is the latest stored-at time among the inputs used, and never earlier than the base run.
4. **R** is |net| ÷ sum of |strike net| over strikes inside the 5 % band, as in PA-1b and CO-1.
5. **H4** uses the PA-1b basket and volatility strike unchanged (v1.4 3.5).
6. **H5** uses the front futures contract of the last completed session against the session before, same contract. Official end-of-day figures are taken as known the next morning; their load time in our table (December) is not used.
7. **H6** uses the front futures contract; the current reading must be no older than 10 minutes at the base run.
8. **H7 and H9** use the latest wall row stored in time and no older than 10 minutes at the base run. Stable means the same put wall on the six consecutive 5-minute points ending at that row.
9. **H10**: implied volatility = chain-implied move ÷ (forward × √T). Realised volatility: 5-minute log returns over the last five completed sessions, with the four overnight gaps between them, annualised on 252 sessions.
10. **A session** is a day with runs, not marked closed, whose spot path moved.
11. **Left out:** days inside a `data_contamination_ranges` row that names the index (or every index) and any table READ-1 reads.
12. **The two retrospective cuts** (median R among positive readings; median realised volatility) are computed over the window with expiry days left out, and printed.
13. **Chain-based readings (H4, H8, H10)** are not formed before 24 Aug 2026 and are absent from the held-back window.

## 4. Order of runs

NIFTY, explore window first. Then NIFTY, held-back window. SENSEX after the 16–19 Nov rebuild. The one-row-per-hypothesis table is recorded here before stage 1 is written.
