<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_last_five_months_report_2026-12-31.md -->
# DATA1: build report, NIFTY December, July, October 2025, February 2026, April 2025. Run 30 Dec 2026, written 31 Dec

**Contamination register, read 30 Dec 2026, 17:44 IST, just before the run: 6 rows. The first range begins on 27 March 2026, after the last day of all five months; none names a table the builder or the checks read. No affected day.**

**Result: no month failed. A1, A2, A4 and B hold in all five; B judged every run it should. Nothing is loaded.** Output: `DATA1_last_five_months_output_2026-12-30.txt` (sha256 `d765a95c...`). One run, 17:54:22 to 20:12:04 IST, `data1_month_run.sh` `8ba7c68e...`, `data1_month.py` `75c98589...`, checkout `ba20316`. **With these five the older year is built whole: 246 sessions, 1 April 2025 to 27 March 2026.**

Before the run, the second version was held against the two loaded months, 30 Dec, 16:17:56 to 16:39:24 IST: June 2,982 rows and September 3,124 rows, 48 columns, no difference, both `EQUAL`. Accepted by the engine.

## 1. The months

| Month | Code | Sessions | Rows | Ended, IST | Result file, sha256 |
|---|---|---|---|---|---|
| December 2025 | first, `c2254df5` | 22 | 3,124 | 18:21:11 | `6dec18bd06e1bd246524d8cd5cf557dfe7d9e4e40a07545b68de83a9f5bb7242` |
| July 2025 | first, `c2254df5` | 23 | 3,266 | 18:48:51 | `090d802f7f8edefe1ad0995c5c20ef9d2e0deba08cb65093bf766ad5a6457b80` |
| October 2025 | second, `48ca4ac1` | 21 | 2,874 | 19:16:43 | `307b99b2e6bb08e4546f48248c50269b04acda6f052f63e6d006951df04b71fe` |
| February 2026 | second, `48ca4ac1` | 21 | 2,982 | 19:45:30 | `3821ce29606ac833b37cd4f730d422f5a5ea1f4e65d381afeeb5afbede7bf78b` |
| April 2025 | second, `48ca4ac1` | 19 | 2,698 | 20:12:04 | `a88975b7f3aefee6c481e992079ccd6a900e5ad401a57cb5ef60a8c5243737cd` |

Each built twice, byte for byte the same (A2). 14,944 rows. No row twice. Every mark has its rows but 108, all on 21 October (section 2).

## 2. The three special cases, counted in the result files (the engine's request, 30 Dec, point 4)

| Case | Count |
|---|---|
| **Sunday 1 February 2026, built** | 142 rows of 142: 71 marks, 09:20 to 15:10, both expiries (3 and 10 February) |
| **1 February, carried from** | All 142 rows of 2 February take their previous close from 1 February's last bar (15:29 IST), both expiries. 71 rows of 2 February, all of the next expiry, also carry a contract last seen on 1 February. 1 February itself takes its previous close from Friday 30 January |
| **`SHORT_CARRY`** | 1,420 rows: all 142 of each of the ten sessions from 1 to 16 April 2025. On no other row of the twelve months |
| **`SPECIAL_SESSION`** | 34 rows: all rows of 21 October 2025. On no other row of the twelve months |

- **21 October:** 17 marks have rows, 13:50 to 15:10. Of the other 54, 52 have no spot (09:20 to 13:35) and two no option bar yet (13:40, 13:45); two expiries each make the 108. The day's last bar is at 14:45, so the last five marks show a session that has ended. The rows are used by nobody.
- **23 October** takes its previous close from the Muhurat session's last bar, on all 142 rows.
- **1 April 2025** has no previous close: `NO_PREV_CLOSE` on its 142 rows, on no other row.
- **Over the whole year:** on every row but those of 1 April, the previous close is that of the session just before, across the seams between the twelve files too. No session is skipped.

## 3. A4 and B

| Month | A4 | B judged, front and next | Front: change, gross, net, ATM IV | Next: change, max pain |
|---|---|---|---|---|
| December | 88 of 88 | 284 of 284, 284 of 284 | 100, 100, 100, 100 % | 100, 100 % |
| July | 92 of 92 | 284 of 284, 284 of 284 | 100, 100, 100, 100 % | 99.80, 100 % |
| October | 82 of 82 | 284 of 284, 284 of 284 | 99.01, 100, 100, 99.30 % | 100, 100 % |
| February | 84 of 84 | 284 of 284, 284 of 284 | 100, 100, 100, 100 % | 100, 99.65 % (never over one strike) |
| April | 76 of 76 | 284 of 284, 213 of 213 | 100, 100, 100, 100 % | 100, 100 % |

Lines: 95, 90, 95, 95 %; change and max pain 95 %. In every month: walls the same on 100 % of runs, front and next; pin and front max pain 100 %; DEX within 3 % on 100 %; median gap of ATM IV, skew, top share and front less next 0.000. December was judged with the contracts of the second pull in place. As before, B compares two vendors through one code and cannot show a fault in the method.

## 4. C: coverage

- **Usable: every series but the net sign.** October's coverage counts 21 October as a day like the others; it is the one day short in "20 of 21".
- **Net sign, NOT usable by itself in any month** (L1), as in the seven before.

| Month | Sign present | Days at 90 % | Blank on expiry days, `NET_SMALL` | Blank on other days, `NET_SMALL` |
|---|---|---|---|---|
| December | 1,302 of 1,562, 83.35 % | 10 of 22 | 127 of 355, 36 % | 133 of 1,207, 11 % |
| July | 1,530 of 1,633, 93.69 % | 19 of 23 | 61 of 355, 17 % | 42 of 1,278, 3 % |
| October | 1,244 of 1,437, 86.57 % | 12 of 21 | 39 of 284, 14 % | 147 of 1,153, 13 % |
| February | 1,282 of 1,491, 85.98 % | 13 of 21 | 86 of 284, 30 % | 123 of 1,207, 10 % |
| April | 1,169 of 1,349, 86.66 % | 13 of 19 | 115 of 355, 32 % | 64 of 994, 6 % |

- **THIN blanks: 17 rows, all `THIN_FWD`, the first of the year.** 7 October 15:00 to 15:10, front, an expiry day (3; `LATE_EXPIRY` too); 21 October 14:50 to 15:10 (9; after the session's end); 3 February 2026 09:20 and 09:25, next (2); 7 April 2025 09:20, front, and 09:20 and 09:25, next (3). The last five rows are also `OPENING`.
- `FILLED_HIGH`, `FWD_NOT_PROVEN`: none.
- **Walls to the stop:** the blanks are the last 30 minutes of each expiry day, as before.
- **Carried open interest above 3 %, next expiry only:** 25 April 09:20 (4.4 %), 21 October 13:50 (3.8 %), 17 December 09:20 and 09:25 (5.7 and 3.0 %). Nothing like 25 and 27 March 2026.

## 5. D and DX-18: shown, no line

Same sign as `hist_gamma_metrics`: December 1,246 of 1,302 (95.7 %), July 1,475 of 1,530 (96.4 %), **October 1,024 of 1,243 (82.4 %)**, February 1,193 of 1,211 (98.5 %), April 1,035 of 1,098 (94.3 %). The old table gives nothing to compare on 23 April 2025, on Sunday 1 February 2026, or on 10 March 2026.

**The earlier report said September stands alone. With October built, that is no longer so:** September is 79.1 %, October 82.4 %, every other month 91.8 % or more. All twelve months: 13,504 of 14,521, 93.0 %.

| Calendar days to expiry | September | October | The other ten months | All |
|---|---|---|---|---|
| 0 | 229/252, 91 % | 219/242, 90 % | 1,938/2,108, 92 % | 2,386/2,602, 92 % |
| 1 | 156/289, 54 % | 152/180, 84 % | 2,252/2,426, 93 % | 2,560/2,895, 88 % |
| 2 | - | - | 1,432/1,473, 97 % | 1,432/1,473, 97 % |
| 3 | - | 48/59, 81 % | 1,275/1,291, 99 % | 1,323/1,350, 98 % |
| 4 | 272/277, 98 % | 268/309, 87 % | 1,280/1,308, 98 % | 1,820/1,894, 96 % |
| 5 | 217/258, 84 % | 168/257, 65 % | 1,204/1,246, 97 % | 1,589/1,761, 90 % |
| 6 | 150/219, 68 % | 157/184, 85 % | 2,075/2,131, 97 % | 2,382/2,534, 94 % |
| 7 | - | 12/12 | - | 12/12 |

**A lead for DX-18, seen after the fact and not a finding.** Fourteen days of the year have 20 readings or more and under 70 % agreement; eleven of them lie between 11 September and 3 November 2025. On twelve of the fourteen our sign is mostly plus and our forward stands 13 to 78 points above spot. On 9 April 2025 it is the other way round: our sign is minus and the forward 10 points below spot. On 27 October our signs are half and half. That is what one would see if the old method, which has no forward from prices, were tilted by it. But the forward stands above spot on most days anyway, so this proves nothing; it needs its own test, written before it is run.

## 6. Asked of the engine

1. **Acceptance of the five build reports.**
2. **Two limits to add to the seven:** L8, `SPECIAL_SESSION` rows (21 October 2025) are used by nobody, as ruled on 29 Dec; L9, a study that uses open interest, walls, max pain or gamma of 1 to 16 April 2025 states that the label `SHORT_CARRY` stands there: the totals may miss contracts that had not yet traded.
3. **The word for the five loads,** in the order December, July, October, February, April.

## 7. The loads, on the engine's separate word

No table change is needed: `661b7fe9...` was applied on 30 Dec and read back right. Rehearsed on a scratch PostgreSQL 16 with all four table files and the real files of all twelve months: each load ends with A3 ok; 34,824 rows, 246 sessions, 17 MB. The read-back to expect:

| Month | Rows | Days | First, last | Net sign | `NET_SMALL` other days, expiry days | `SHORT_CARRY` | `SPECIAL_SESSION` |
|---|---|---|---|---|---|---|---|
| 2025-04 | 2,698 | 19 | 1 Apr, 30 Apr | 1,169 | 64, 115 | 1,420 | 0 |
| 2025-07 | 3,266 | 23 | 1 Jul, 31 Jul | 1,530 | 42, 61 | 0 | 0 |
| 2025-10 | 2,874 | 21 | 1 Oct, 31 Oct | 1,244 | 147, 39 | 0 | 34 |
| 2025-12 | 3,124 | 22 | 1 Dec, 31 Dec | 1,302 | 133, 127 | 0 | 0 |
| 2026-02 | 2,982 | 21 | 1 Feb, 27 Feb | 1,282 | 123, 86 | 0 | 0 |

The seven months already in stay as they are: 19,880 rows.

## 8. ACCEPTED and LOADED, 31 Dec 2026

- **The engine, 06:03 IST:** the five reports accepted, after its own recount from the twelve files. L8 accepted, with one addition: 23 October stays usable, and a study of open-interest change that uses it says so. L9 accepted and made wider: every series built on open interest. L4 now reads "until the cause of September and October is known". DX-18: the lead stays a lead; its test is written before anything more is looked at.
- **The loads, 06:24 to 06:25 IST, from the Local PC, `main` at `a835d0d`,** on the engine's word of 06:22: December, July, October, February, April, one by one. A3 ok on each; 14,944 rows added; none only in the file, none only in the table; all sums equal.
- **Switching the role on took two tries:** the first statement was refused with a syntax error and changed nothing. A new password was made for the second.
- `data1_w` off, read back `false`. The S3 copies are deleted.
- **The read-back equals section 7 on every figure.** 34,824 rows, 246 sessions, 1 April 2025 to 27 March 2026; the seven earlier months unchanged, 19,880 rows.
