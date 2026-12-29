<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_step5_build_report_2025-09_2026-12-28.md -->
# DATA1: build report, NIFTY September 2025 (step 5, second month). Run 28 Dec 2026, written 29 Dec

**Contamination register, read 28 Dec 2026, 21:30 IST, before the build: 6 rows, none overlapping 14 August to 30 September 2025 for any table or index. No affected day.**

**Result: A1, A2, A4 and B hold. LOADED 29 Dec, A3 holds, ACCEPTED by the engine (section 6).** Output: `DATA1_step5_build_output_2025-09_2026-12-28.txt`.

## 1. The runs

| Run | IST, 28 Dec | Result |
|---|---|---|
| Build 1 | 21:44:44 to 21:54:42 | 22 sessions, 3,124 rows of 3,124 |
| Build 2 | 21:54:42 to 22:04:38 | the same |
| Checks | 22:04:38 to 22:11:34 | exit 0 |

Both files: 342,248 bytes, sha256 `d1470ebf3029d2e24c72a5d717bac02d73e649fb528949e0dc17993265b16e5c`. Code `c2254df5...`, as in June. Checkout `~/data1-code` at `8247128`.

**A slip:** the engine asked for the expected number of check B runs before the run. This lane worked it out before the start (284 front, 284 next), but it reached the engine only with this report.

## 2. The checks

| Check | Result |
|---|---|
| A1 | 3,124 of 3,124, none twice, none missing. **Holds** |
| A2 | Byte for byte the same, by the code on the box. **Holds** |
| A4 | 88 of 88 readings equal to the unit. **Holds** |
| B, 16 to 19 September | Judged 284 of 284 front and 284 of 284 next. All 19 lines hold. **Holds** |

| B, line in brackets | Front | Next |
|---|---|---|
| Walls (98 %) | 100 % | 100 % |
| Max pain (95 %) | 100 % | 99.65 %, never over one strike |
| Open-interest change (95 %) | 99.21 % | 100 % |
| Gross: median; within 10 % (90 %) | 0.000 %; 100 % | not made |
| Pin (95 %); net (95 %) | 100 %; 99.65 % | not made |
| DEX (95 %) | 100 % of 213 | 100 % |
| ATM IV: median; within 5 % (95 %) | 0.000 %; 99.65 % | 0.000 %; 100 % |
| Skew, top share, front less next: median gap | 0.000 points | skew 0.000 points |

As in June, B compares two vendors through the same code. It cannot show a fault in the method.

## 3. What the engine reads first

- **The Tuesday expiry days (2, 9, 16, 23, 30 September):** 142 of 142 rows on each; `LATE_EXPIRY` on 3 rows a day, as written; walls to the stop on 340 of 355 runs, the 15 blanks being `LATE_EXPIRY`.
- **B on 16 September:** its 71 front and 71 next runs are among those judged. Walls, max pain and pin are the same on 100 % of the front runs, so on every run of that day too. Front DEX and skew are not judged on that day, by the gates' own rule. The script does not print the other lines by day.
- **THIN blanks: none.**

## 4. C: coverage

- Usable: every series but the net sign.
- **Net sign, NOT usable by itself:** 1,295 of 1,562 runs (82.91 %), 90 % reached on 6 of 22 days; blanked by `NET_SMALL` on 267 runs: 103 of 355 on expiry days (29 %), 164 of 1,207 on others (14 %).
- Front skew, call side: one blank run in 1,562.
- Carried open interest: front median 0.007 %, largest 0.847 %; next median 0.036 %, largest 2.417 %.

## 5. D: shown, no line. Lower than in June

**Our net has the same sign as `hist_gamma_metrics` on 1,024 of 1,295 readings, 79.1 %** (June: 95.4 %). The gap sits on some days: 17 September 11 of 58, 22 September 11 of 53, 29 September 15 of 57. On the five days before an expiry it is 156 of 289 (54 %).

**Likely, not shown:** the old table's method has no forward from prices; it takes spot with a flat 6.5 % rate and whole days to expiry (TD-DATA1-NEW-2). On 29 September, gate N2 had measured our forward 1.5 points from the future (day median), and a forward of spot plus 10 % a year 38.8 points below it. N2 covers 24 to 30 September only, so it says nothing about the 17th or the 22nd. Entered as DX-18.

**Engine, 29 Dec 2026: the build report is ACCEPTED.** The month is accepted when it is loaded, A3 reads ok and the read-back matches.

## 6. The load, 29 Dec 2026, finished before 07:20 IST, from the Local PC

- The table held June alone, 2,982 rows; the table change `9f8878ba...` applied once; loader `3b50733b...`, run once.
- **A3 holds:** file 3,124, added 3,124, table 3,124; none only in the file or the table; all 32 sums equal. `data1_w` off, read back `false`. The S3 copy is deleted.
- **Read-back:** September 3,124 rows, 22 days, 3,124 pairs, 1,295 with a net sign, `NET_SMALL` 164 and 103; June unchanged on every figure. Both `data1-v1`, `c2254df5`.
- A password made for `data1_w` came into the chat through an error text. It had never been set on the role; another was used, and the role has none now.
- **September 2025, NIFTY: ACCEPTED by the engine, 29 Dec 2026**, with the same limits of use as June.
