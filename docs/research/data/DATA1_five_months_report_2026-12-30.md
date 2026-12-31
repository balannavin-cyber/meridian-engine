<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_five_months_report_2026-12-30.md -->
# DATA1: build report, NIFTY May, August, November 2025, January and March 2026. Run 29 Dec 2026, written 30 Dec

**Contamination register, read 29 Dec 2026, about 19:10 IST, just before the run: 6 rows; none touches a table the builder or the checks read (`hist_option_bars_1m`, `hist_spot_bars_1m`, `hist_gamma_metrics`, `data1_overlap_bars`). The first range begins on 27 March 2026, 09:45 (breadth). No affected day.**

**Result: no month failed. A1, A2, A4 and B hold in all five; B judged every run it should. Nothing is loaded.** Output: `DATA1_five_months_output_2026-12-29.txt`. One run, 19:10:04 to 21:17:16 IST, `data1_month_run.sh` `8ba7c68e...`, `data1_month.py` `d878909e...`, code of every row `c2254df5...`, checkout `19d7787`.

## 1. The months

| Month | Sessions | Rows | Ended, IST | Result file, sha256 |
|---|---|---|---|---|
| May 2025 | 21 | 2,982 | 19:37:38 | `9bfd20d6f42e9d868658c95110a4e75b4a0be16fb7b3e5f8e16b2d5667b3b1e3` |
| August 2025 | 19 | 2,698 | 20:02:08 | `6d5269cb80d7bf29142e3a12767f3cb48ce58da187934aeb9928fb8d55c16dfa` |
| November 2025 | 19 | 2,698 | 20:26:01 | `b9de89f5c99aa4825b9c607efa9f6975356f01a3e5b1131adecca928a148bad3` |
| January 2026 | 20 | 2,840 | 20:51:49 | `f05e337a05dec683ff0634860c66bef84f483bb1d2ac7e4a12a9b1a12427042e` |
| March 2026, 2 to 27 | 18 | 2,556 | 21:17:16 | `bf1d5d75ca9e593cf74d9e4a8461e315ed646278361b6cf8c2b2e7b2c59b2dfd` |

Each built twice, byte for byte the same (A2). Every mark has its rows, none twice (A1). Rows as planned: 13,774.

## 2. A4 and B

| Month | A4 | B judged, front and next | Front: change, gross, net, ATM IV | Max pain, front |
|---|---|---|---|---|
| May | 84 of 84 | 284 of 284, 213 of 213 | 100, 100, 100, 100 % | 99.30 %, never over one strike |
| August | 76 of 76 | 284 of 284, 213 of 213 | 99.01, 99.30, 99.30, 99.30 % | 100 % |
| November | 76 of 76 | 284 of 284, 284 of 284 | 100, 100, 100, 100 % | 100 % |
| January | 80 of 80 | 284 of 284, 213 of 213 | 100, 100, 100, 100 % | 100 % |
| March | 72 of 72 | 284 of 284, 213 of 213 | 100, 100, 100, 100 % | 100 % |

Lines: 95, 90, 95, 95 %; max pain 95 %. In every month: walls and pin the same on 100 %; next expiry 100 % on every share; DEX within 3 % on 100 %; median gap of ATM IV, skew, top share and front less next 0.000. As before, B compares two vendors through one code and cannot show a fault in the method.

## 3. C: coverage

- **THIN blanks: none, in any month.** `FILLED_HIGH`, `FWD_NOT_PROVEN`, `NO_PREV_CLOSE`: none.
- **Usable: every series but the net sign.**
- **Net sign, NOT usable by itself in any month.** The same rule of use as before: "no clear sign" is a state of its own.

| Month | Sign present | Days at 90 % | Blank on expiry days | Blank on other days |
|---|---|---|---|---|
| May | 1,323 of 1,491, 88.73 % | 14 of 21 | 50 of 284, 18 % | 118 of 1,207, 10 % |
| August | 1,175 of 1,349, 87.10 % | 12 of 19 | 103 of 284, 36 % | 71 of 1,065, 7 % |
| November | 1,108 of 1,349, 82.13 % | 6 of 19 | 87 of 284, 31 % | 154 of 1,065, 14 % |
| January | 1,186 of 1,420, 83.52 % | 9 of 20 | 82 of 284, 29 % | 152 of 1,136, 13 % |
| March | 943 of 1,278, 73.79 % | 5 of 18 | 81 of 284, 29 % | 254 of 994, 26 % |

- Walls to the stop: 272 of 284 runs on expiry days in each month; the 12 blanks are the last 30 minutes.

## 4. Two things to know before use

**a. March, next expiry, 25 and 27 March: much of the open interest is carried.** From 25 March the next expiry is 7 April, 13 days away and thinly traded. On 25 March 23.4 % of its open interest at 09:20 comes from earlier sessions, the oldest from 11 March; 17 % at 09:30, 5.7 % at 15:10. On 27 March 14.1 % at 09:20, 3.0 % at 15:10. All 71 runs of both days are above 3 %. Elsewhere in the seven months built so far the share passes 3 % on 8 runs only, and its largest is 5.4 % (May). A contract without a trade cannot change its open interest, so a carried figure should still be right; a trade the vendor missed would make it wrong. **Check B did not look at these days** (its week is 9 to 13 March). No label is asked for by the rules; the share stands in every row (`carried_oi_pct`).

**b. 21 August 2025, an expiry day, 15:00, 15:05 and 15:10:** no expected move and no walls to the stop, because the strike nearest the forward has no fresh call-and-put pair. On the last two marks our ATM IV reads 23.2 and 26.2 after 11.9 at 15:00. It is taken from strikes further out and is not to be believed. The spot stood at 25,084 to 25,104, where a pair would be expected to trade, so bars missing at the vendor are likely, not shown. The two front runs that miss the ATM line in August's check B fit these two marks; the script does not name them. The rows carry `LATE_EXPIRY`, which nobody uses.

## 5. D and DX-18: shown, no line

Same sign as `hist_gamma_metrics`: May 1,284 of 1,323 (97.1 %), August 1,116 of 1,175 (95.0 %), November 1,017 of 1,108 (91.8 %), January 1,131 of 1,186 (95.4 %), March 863 of 901 (95.8 %). The old table has no reading on 10 March 2026.

By calendar days to expiry, all seven months:

| Days | May | June | August | September | November | January | March | All |
|---|---|---|---|---|---|---|---|---|
| 0 | 226/234, 97 % | 162/173, 94 % | 173/181, 96 % | 229/252, 91 % | 184/197, 93 % | 183/202, 91 % | 143/161, 89 % | 1,300/1,400, 93 % |
| 1 | 226/239, 95 % | 229/240, 95 % | 163/194, 84 % | 156/289, 54 % | 196/253, 77 % | 163/176, 93 % | 171/172, 99 % | 1,304/1,563, 83 % |
| 2 | 272/279, 97 % | 247/264, 94 % | 260/264, 98 % | - | - | - | - | 779/807, 97 % |
| 3 | 281/281, 100 % | 293/298, 98 % | 253/264, 96 % | - | - | - | 29/29, 100 % | 856/872, 98 % |
| 4 | - | - | 71/71, 100 % | 272/277, 98 % | 229/232, 99 % | 329/340, 97 % | 160/162, 99 % | 1,061/1,082, 98 % |
| 5 | - | - | - | 217/258, 84 % | 231/239, 97 % | 236/239, 99 % | 185/192, 96 % | 869/928, 94 % |
| 6 | 279/290, 96 % | 165/174, 95 % | 196/201, 98 % | 150/219, 68 % | 177/187, 95 % | 220/229, 96 % | 175/185, 95 % | 1,362/1,485, 92 % |

The day before an expiry is the weakest in all (83 %), through August, September and November only. September stands alone at 5 and 6 days. In all 7,531 of 8,137, 92.6 %.

## 6. The load, on the engine's separate word

The six-months table change `522be8fc...` first, then the five files, one by one. Rehearsed on a scratch PostgreSQL 16 with the real files of all seven months: each load ends with A3 ok, 19,880 rows together. The read-back to expect:

| Month | Rows | Days | First, last | Net sign | `NET_SMALL` other days, expiry days |
|---|---|---|---|---|---|
| 2025-05 | 2,982 | 21 | 2 May, 30 May | 1,323 | 118, 50 |
| 2025-08 | 2,698 | 19 | 1 Aug, 29 Aug | 1,175 | 71, 103 |
| 2025-11 | 2,698 | 19 | 3 Nov, 28 Nov | 1,108 | 154, 87 |
| 2026-01 | 2,840 | 20 | 1 Jan, 30 Jan | 1,186 | 152, 82 |
| 2026-03 | 2,556 | 18 | 2 Mar, 27 Mar | 943 | 254, 81 |

June (2,982) and September (3,124) stay as they are.

## 7. LOADED 30 Dec 2026, and ACCEPTED by the engine the same day

The table change, then the five loads, one by one: A3 ok on each, 13,774 rows added, none only in the file, none only in the table. The read-back equals the table in section 6 on every figure; June and September unchanged; 19,880 rows together. `data1_w` off, read back `false`. One sum differs in its last printed digit (January, `carried_oi_pct`, 122.716 and 122.717): the order of adding floating numbers; the row-by-row comparison finds no difference.

The same afternoon the overlap table took the four weeks and December's lost contracts: 806,119 and 682 rows, read back by week, 5 sessions and 3 expiries each.
