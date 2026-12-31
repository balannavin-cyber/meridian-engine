<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_remaining_months_2026-12-29.md -->
# The four missing Fyers weeks, and the order of the remaining NIFTY months. ACCEPTED with changes, 29 Dec 2026

Answers points 6 and 7 of the engine's message of 28 Dec, 21:35 IST. **Nothing is pulled or built.** The engine's rulings are in section 4; they override what is above them.

## 1. Four weeks for check B

| Month | Week, five sessions each | Expiries expected | Runs B should judge: front, next |
|---|---|---|---|
| April 2025 | 21 to 25 April | 24, 30 April, 8 May | 284, 213 |
| July 2025 | 14 to 18 July | 17, 24, 31 July | 284, 284 |
| October 2025 | 13 to 17 October | 14, 20, 28 October | 284, 284 |
| February 2026 | 9 to 13 February | 10, 17, 24 February | 284, 284 |

- **The sessions are read from the SP1 file; the expiries are expected, not read.** Fyers lists them at the start of the pull. If a week lacks a front or next expiry on any day, or lists other expiries, that week is not pulled and the engine is told; the last column is then stated again before any build.
- **Size, by the G1c pull (12 expiries, 5,676 contracts, 24 minutes):** about 5,700 contracts, one call each, plus a few calls for the lists; about 25 minutes. The exact counts print before the first contract.
- **How:** the G1c tools with the weeks changed, through `data1_pull.py`. Outside market hours, at most 300 calls a minute, stop at the first rate-limit answer. One login, one sitting.
- **A failed contract:** asked three times; then counted as failed, named in the log and in `data1_refused.csv`, and its expiry is not marked finished. A week with a failed contract is NOT COMPLETE and is not loaded.
- **Table:** `DATA1_overlap_four_weeks_window_PROPOSED.sql`. Rehearsed over the accepted table and its later changes: of every day of 2025 and 2026, for both indices, exactly these 20 days, NIFTY, turn from refused to taken. About 720,000 rows, as G1c's 722,066.
- The pull and cut scripts, with tests, come before the pull.

## 2. The order

| # | Month | Fyers week held | B should judge | Note |
|---|---|---|---|---|
| 1 | May 2025 | 19 to 23 May | 284, 213 | |
| 2 | August 2025 | 18 to 22 August | 284, 213 | |
| 3 | November 2025 | 10 to 14 November | 284, 284 | |
| 4 | December 2025 | 15 to 19 December | 284, 284 | Fyers' table lacks contracts lost in the first pull (NEW-15); G1b failed on 16 December for it. B may miss a line for that reason; no line moves |
| 5 | January 2026 | 19 to 23 January | 284, 213 | |
| 6 | March 2026, 2 to 27 | 9 to 13 March | 284, 213 | Ends before the reserve (30 March) |
| 7 | July 2025 | to be pulled | 284, 284 | |
| 8 | October 2025 | to be pulled | 284, 284 | Muhurat, section 3 |
| 9 | February 2026 | to be pulled | 284, 284 | Sunday session, section 3 |
| 10 | April 2025 | to be pulled | 284, 213 | Short carry, section 3 |

The runs B should judge follow one rule: the week's first day is not judged, nor a contract's first pulled day. Months 1 to 6 are proposed in one ruling: one change to the list in `data1_month.py`, one table change, then each month built twice, checked and reported by itself. About 30 minutes a month on the box.

## 3. Three special cases

1. **Sunday, 1 February 2026 (TD-DATA1-NEW-19).** A full session: our table holds 186,770 NIFTY option bars, 09:15 to 15:30. **The builder, and check A4, look at weekdays only, so both would skip it**, and the change since the previous close on 2 February would start from 30 January. No other weekend session in the older year (SP1's reference list). June and September are not touched, nor is any other month: March's ten carry sessions begin after it. **Proposed:** February waits for a builder that takes the days from the table; June and September are rebuilt with it and must be equal in every column but the code's sha256.
2. **Tuesday, 21 October 2025, Muhurat.** Bars only from 13:45. The builder makes rows for its marks and names the missing ones. **Proposed:** rows kept, used by nobody; the change on 23 October then starts from the Muhurat close, the true previous close.
3. **1 to 16 April 2025.** The history begins on 1 April, so these ten sessions have fewer than ten to carry from. **Proposed:** a label `SHORT_CARRY` on every row of those days, demanded by the table's own rule; open-interest totals of those days may miss contracts that had not yet traded. 1 April has no previous close at all: `NO_PREV_CLOSE` fires there already.

## 4. The engine's rulings, 29 Dec 2026

1. **The order: accepted, with December moved behind March.** B is not run against bars known to be incomplete: the contracts lost in the first pull are asked for again, in the same sitting as the four weeks, and December is built after that. Until then `data1_month.py` refuses it.
2. **One ruling for May, August, November 2025, January, March 2026 and December 2025:** one change to the list, one table change (`DATA1_step5_window_six_months_PROPOSED.sql`), each month built twice, checked and reported by itself. Evenings, on the engine's word, one at a time, ended by 05:45 IST. A month whose check misses stops there; the others go on.
3. **The four weeks and their SQL: accepted.** Nothing is applied or pulled before the engine has read the pull and cut scripts with their tests. One login for all of it.
4. **The three special cases: one new builder version, not three.** (a) Sessions come from the table's days, in check A4 likewise. (b) `SHORT_CARRY` on 1 to 16 April 2025, demanded by the table's rule. (c) 21 October 2025: rows kept, with a label `SPECIAL_SESSION`, demanded by the table's rule. June and September are rebuilt with it and must equal the loaded rows in every column but the code's sha256; compared, not loaded. October, February and April use it; July does not need it.

## 5. How the six months run

`data1_month_run.sh` takes the months in order. A month starts only between 15:55 and 05:00 IST, under 80 % disk, one run at a time, and never over files that exist. `data1_month.py check` prints the runs B should judge before it starts, and holds the count against them: under 90 % in either group stops the month. The judged days were checked against the outputs of gates G1b and G1c for the same weeks.

| Month | Sessions | Rows expected | Carry from |
|---|---|---|---|
| May 2025 | 21 | 2,982 | April 2025 |
| August 2025 | 19 | 2,698 | July 2025 |
| November 2025 | 19 | 2,698 | October 2025 |
| January 2026 | 20 | 2,840 | December 2025 |
| March 2026, to the 27th | 18 | 2,556 | February 2026 |
| December 2025, later | 22 | 3,124 | November 2025 |

**Contamination register, as read 28 Dec, 21:30 IST:** the first range begins on 27 March 2026, 09:45 (`BREADTH-STALE-REF-2026-03-27`). It touches March's last day in time, but none of the tables the builder or the checks read (`hist_option_bars_1m`, `hist_spot_bars_1m`, `hist_gamma_metrics`, `data1_overlap_bars`). No affected day in any of the six months. The register is read again before the evening's run.

## 6. DX-18: our net's sign against `hist_gamma_metrics`, by calendar days to expiry (asked by the engine, no line)

| Days to expiry | June 2025 (Thursday) | September 2025 (Tuesday) | Both |
|---|---|---|---|
| 0 | 162 of 173, 94 % | 229 of 252, 91 % | 391 of 425, 92 % |
| 1 | 229 of 240, 95 % | 156 of 289, 54 % | 385 of 529, 73 % |
| 2 | 247 of 264, 94 % | no session | 247 of 264, 94 % |
| 3 | 293 of 298, 98 % | no session | 293 of 298, 98 % |
| 4 | no session | 272 of 277, 98 % | 272 of 277, 98 % |
| 5 | no session | 217 of 258, 84 % | 217 of 258, 84 % |
| 6 | 165 of 174, 95 % | 150 of 219, 68 % | 315 of 393, 80 % |

Two months only; the later months are added as they are built. Expiry day is 0.

## 7. The tool for the four weeks and December: `data1_weeks.py`. Written 29 Dec 2026, for the engine's reading. NOT RUN

**December is pulled whole a second time, not by name.** The first pull lost five NIFTY contracts of December; four are known by name, the fifth is not (`DATA1_G1b_verdict_2026-12-26.md`, section 5). Only asking for all of them again can find it: about 1,411 more calls, 6 minutes. In all about 7,100 calls, 30 minutes, one login.

| Step | What it does | When it stops |
|---|---|---|
| `pull` | Prints what Fyers lists, by week: expiries and contract counts. Then pulls through `data1_pull.py` and the shared puller | A week with other expiries than expected is left out and named. Over 8,500 contracts nothing is pulled. The first rate-limit answer ends the pull. A contract refused three times is named; its week is NOT COMPLETE |
| `cut` | Part B's rows, columns and moments, by `data1_cut.py` unchanged. December is held against the file loaded on 26 Dec | A week not complete; a loaded December row that is missing or not equal; a new row of a contract that was already loaded. Only rows of contracts the loaded file lacks altogether are written, and their contracts named |
| `load` | By `data1_load.py` unchanged: adds, changes nothing. On a separate word, after the table change | Before: any row of the four weeks already there, or December not as loaded. After: the counts must be the files' |

**Tests:** `tests/test_data1_weeks.py`, 12 of 12, each caught on a broken copy, with the real puller, pull and cut scripts against a stand-in for Fyers. The load: `tests/sql_rehearsal/data1_weeks_load_rehearsal.py`, on a scratch PostgreSQL 16 with the accepted table and all its changes: one load, three wrong ones refused.

December and July need no further change to the list: section 8.

## 8. The second builder version, `data1_build2.py`. Written 29 Dec 2026, for the engine's reading. NOT RUN

It imports the first builder unchanged and differs from it in the three points of section 4 and in nothing else:

| Point | How |
|---|---|
| Sessions from the table's days | Every calendar day is asked for; a day without bars is no session. Check A4 likewise |
| `SHORT_CARRY` | On every row of a session with fewer than ten sessions before it in the table. That is 1 to 16 April 2025; the table's own rule demands it on those days and on no other |
| `SPECIAL_SESSION` | On every row of 21 October 2025; the table's rule demands it there and nowhere else |

**Its code sha256** covers the first builder's code and the new file. `data1_month.py` uses it for October, February and April only, and stops if it is not the accepted one. July and all earlier months keep the first version.

**The proof the engine asked for:** `data1_month.py compare 2025-06 OUT` and `compare 2025-09 OUT` rebuild a loaded month with the second version and hold it against the file in git, column by column: equal in all but `code_sha256`, or it fails. The rebuilt files are not loaded. About 10 minutes each.

**A month waits until its Fyers week is loaded.** `data1_month.py` now asks the table before a build: all five days of the week must be there, and for December the four lost contracts that are known by name. This replaces the fixed refusal of December, so no further change to the list is needed.

**Table:** `DATA1_step5_window_last_four_PROPOSED.sql`: 1 April 2025 to 27 March 2026 without a gap, the two labels, and the two rules. Rehearsed with both real files: of every day of 2025 and 2026, both indices, only these 361 days, NIFTY, are taken, each with exactly the label its rule demands. It refuses to run before the six-months change.

**Tests:** `tests/test_data1_month.py`, 16 of 16, each caught on a broken copy. Among them: on the artificial market no figure differs between the versions; a Sunday session that the first version loses is built, carried from, and confirmed by A4; one changed figure makes the comparison fail.

## 9. State, 31 Dec 2026

All ten months are built and every check holds. May, August, November, January and March are loaded and accepted (30 Dec). December, July, October, February and April are built and not loaded: `DATA1_last_five_months_report_2026-12-31.md`.

**31 Dec, 06:25 IST: the last five are loaded and accepted too. This list is finished.**
