<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_step5_build_report_2026-12-28.md -->
# DATA1: build report, NIFTY June 2025 (step 5). 28 Dec 2026

**Contamination register, read 28 Dec 2026, 09:02 IST, before the build: 6 rows, none overlapping 19 May to 30 June 2025 for any table or index. No affected day.**

**Result: A1, A2, A4 and B hold. LOADED 28 Dec, A3 holds (section 7).** The rows are not used by anyone before the engine accepts the month. Full output: `DATA1_step5_build_output_2026-12-28.txt`.

## 1. The runs

| Run | IST, 28 Dec | Took | Result |
|---|---|---|---|
| Build 1 | 16:24:49 to 16:35:43 | 10 min 54 s | 21 sessions, 2,982 rows of 2,982 |
| Build 2 | 16:35:43 to 16:45:41 | 9 min 58 s | the same |
| Checks | 16:45:41 to 16:52:50 | 7 min 9 s | exit 0 |

- Both files: 327,740 bytes, sha256 `3beeda846a790f83e2ace75956bccc8800347fa9cda57bd1942314c16f3a5545`. Combined code sha256 `c2254df5b4bac8c1560e24179f7c96af3f570a978eb7ddc3c731dccd687f74ed`.
- Box, `~/data1-code` at `b971071` throughout. `~/meridian-engine` was pulled to `007cdbc` at 16:45; the builds do not run from it, and no file of this lane differs between the two commits.
- `ingest_equity_eod_local.py` (34 MB) was running just before the start. A2 holds, so it does not matter.
- Table `data1_series_5m`, read back after its creation: 0 rows, row security on, 3 policies, `data1_w` INSERT and SELECT, `merdian_ro` SELECT, no other grant but the owner's.
- **Correction.** This lane told the engine at 16:55 that the process seen at 16:48 was build 1. By the log it was the checks. The progress seen at 16:41 (9 of 21 sessions) was build 2.

## 2. The checks, each against its own line

| Check | Result |
|---|---|
| A1, every mark has its rows | 2,982 of 2,982, none twice, none missing. **Holds** |
| A2, both files identical | Byte for byte, by the code that is on the box. **Holds** |
| A4, open interest by another road | 84 of 84 readings equal to the unit. **Holds** |
| B, the same code on Fyers' bars, 17 to 20 June | All 19 lines hold; no run missing on either side. **Holds** |

B in figures (line in brackets):

| Reading | Front | Next |
|---|---|---|
| Runs judged | 284 | 213 |
| Walls the same (98 %) | 100 % | 100 % |
| Max pain the same (95 %) | 100 % | 100 % |
| Open-interest change within 0.6 % (95 %) | 99.80 % | 100 % |
| Gross: median gap (5 %); within 10 % (90 %) | 0.000 %; 99.30 % | not made |
| Pin the same (95 %) | 100 % | not made |
| Net within its line (95 %) | 99.65 % | not made |
| DEX within 3 % (95 %) | 100 % of 213 | 100 % |
| ATM IV: median gap (2 %); within 5 % (95 %) | 0.000 %; 99.30 % | 0.000 %; 100 % |
| Top share, skew both sides, front less next: median gap | 0.000 points | skew 0.000 points |

**What B does and does not show.** Both sides run the same code, so B shows that the older vendor's bars carry the same readings as Fyers' bars. It cannot show a fault in the method: that rests on gates G2 to G5, G4 and N1/N2. A4 tests the reading of open interest by a separate road, and nothing else.

## 3. C: coverage, labels, blanks

- **THIN, THIN_FWD and THIN_ATM: none fired.** So there are no times or expiries to list.
- **Usable on the engine's coverage line** (90 % of runs on 90 % of days): every series but one.
- **NOT usable: the net SIGN.** Present on 1,149 of 1,491 runs (77.06 %), with 90 % reached on 7 of 21 days. Cause: `NET_SMALL`, which blanks the sign by rule, on 342 runs; none is thin data, though the script prints the word "thin". The net AMOUNT is there on 100 %. On expiry days the sign is blank on 111 of 284 runs (39 %), on other days on 231 of 1,207 (19 %).
- Walls to the stop: 272 of 284 runs. The 12 blanks are the last 30 minutes of the four expiry days (`LATE_EXPIRY`), as written.
- `NEAR_TIE` on 216 front rows, `WALL_NEAR_TIE` on 393 rows of both expiries. `FILLED_HIGH`, `FWD_NOT_PROVEN` and `NO_PREV_CLOSE`: none.
- Carried open interest: front median 0.014 %, largest 1.088 %; next median 0.069 %, largest 3.616 %; the oldest from 27 May 2025.

## 4. D: shown, no line

Our net beside `hist_gamma_metrics` (another method and unit): the same sign on 1,096 of 1,149 readings, 95.4 %. Lowest days: 24 June 47 of 62, 13 June 18 of 23. Not examined further.

## 5. Next, on the engine's word

1. The engine reads this report.
2. Gate W1.
3. The load from the Local PC with A3: `data1_series_load.py`, sha256 `6faba14ac148ef67d0ab7c8871573288d71bcacaad5a5c896724bda51c2972a7`. Rehearsed on a throwaway PostgreSQL with the accepted table definition: one good load, nine refusals that leave the table as it was. One transaction: all rows, compared with the file row by row, or none. Not run on any real database.

## 6. Limits that go with the month (engine, 28 Dec 2026)

- **Net sign: NOT USABLE by itself.** Its blanks are not random (39 % of expiry-day runs, 19 % of others). A study counts "no clear sign" as a state of its own and never drops those runs.
- **Walls, next expiry:** gate W1 passed with 10 misses where 12 are allowed, all from a wider window that takes in a farther, larger strike.
- **Walls, expiry days:** they agree on two days; the window's width does not (median gap 60.57 %, largest 203.97 %) and is NOT proven. A study that uses expiry-day walls states this. **Nobody uses `wall_window_pts` of an expiry day as a reading** (DX-17).

## 7. The load, 28 Dec 2026, between 20:45 and 20:50 IST, from the Local PC

- Table before: 0 rows. Run once, `data1_series_load.py` sha256 `3b50733b...`, the file from `main` at `57c23c7`.
- **A3 holds:** file 2,982, added 2,982, table 2,982; no row only in the file, none only in the table; the sums of all 32 number columns equal.
- `data1_w` off again, read back `false`. The S3 copy is deleted and the folder lists nothing.
- **Read-back by SQL, equal to the engine's scratch load on every figure:** 2,982 rows; 21 days, 2 to 30 June 2025; 2,982 pairs of mark and expiry rank; 1,149 rows with a net sign; `NET_SMALL` on 231 ordinary-day and 111 expiry-day rows; one build, `data1-v1`; one code, `c2254df5`.

**June 2025, NIFTY: ACCEPTED by the engine, 28 Dec 2026, 21:35 IST.** It may be used in a registered experiment only, with the limits of section 6; DEX, skew and the walls to the stop on expiry days stay unchecked.
