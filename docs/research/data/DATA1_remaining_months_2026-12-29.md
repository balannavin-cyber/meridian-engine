<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_remaining_months_2026-12-29.md -->
# The four missing Fyers weeks, and the order of the remaining NIFTY months. PROPOSAL, 29 Dec 2026

Answers points 6 and 7 of the engine's message of 28 Dec, 21:35 IST. **Nothing is pulled or built.**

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
