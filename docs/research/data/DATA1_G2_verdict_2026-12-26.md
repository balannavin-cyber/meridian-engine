<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G2_verdict_2026-12-26.md -->

# Gates G2 and G2b: walls, max pain and open-interest change from Fyers bars, NIFTY, October 2026. Verdict (Sat 26 Dec 2026)

Run by the operator in the SQL editor, before 10:45 IST, with `DATA1_G2_compare.sql` as on `main` (`b6e0527`), confirmed by the engine before the run. Read-only, free days only. OI = open interest.

## 1. Verdict: G2 does not pass as a whole

| | Front, ordinary days (994 runs) | Front, expiry days (276) | Next (1,278) |
|---|---|---|---|
| Formula, needs 100 % | 100 / 100 / 100 | 100 / 100 / 100 | **not tested** |
| Same walls, needs 98 % | 99.85 % of 676 runs: **INCONCLUSIVE**, near-ties 25.3 % (limit 15 %) | 99.57 % of 230, near-ties 11.9 %: **PASS** | **not tested** |
| Max pain, needs 95 %, at most 1 strike away | 99.90 %, 1: **PASS** | 100 %, 0: **PASS** | 99.84 %, 1: **PASS** |
| OI change since 09:20, needs 95 % | 72.70 %: **FAIL** | 75.37 %: **FAIL** | 81.43 %: **FAIL** |
| G2b, worst day, needs 1 % | 11.412 %: **FAIL** | 9.572 %: **FAIL** | 6.100 %: **FAIL** |
| Control misses every line | yes | yes | yes, on the two lines tested |

No line is changed. By the plan's own rule for G2b, the previous-session anchor is not used; the change since 09:20 failed too. **So no OI-change series is built from bars for now.**

- **The query printed `FAIL` for the walls of the next expiry. That label is wrong:** `gex_cycle_history` holds no row for the next expiry, so nothing was compared. It is recorded as not tested. The same for the formula there.
- **G2 judges an expiry's first pulled day** (5 October front and next; 7 and 28 October next), as the engine asked to be said. On those days legs with no trade yet count as 0. Without those four cells the mean of the days' OI-change shares is 74.3 % front ordinary and 89.2 % next: still a failure.
- 104 front runs have no stored row (89 ordinary, 15 on expiry days; all 71 of 5 October): they are not in the formula and wall lines.

## 2. Why the change since 09:20 fails: the opening half hour

`DATA1_G2_diagnosis_open.sql`, 72 day-sides.

- **After 10:00 the bars equal our stored OI:** the median gap of a day-side is never above 0.084 %.
- **At 09:20 they do not:** the side total is more than 0.6 % off on 19 of 72 day-sides, up to 3.83 %. **All 19 fail the line**; the other 53 have a gap of at most 0.59 % and all but one (92.9 %) reach 95 %. The bars are the lower one on every failing day-side.
- One wrong starting value shifts the whole day. The day's later readings are not at fault.
- On 16 of the 20 failing day-sides the gap is mainly on legs that HAD traded; on 7 and 28 October, next, mainly on legs not yet traded.
- It differs by day: on 12, 13, 15, 16, 19, 26 and 27 October the front has almost no gap. **Why some days lag is not known.**
- **A later start does not cure it.** Day-sides more than 0.6 % off: 12 at 09:25, 14 at 09:30, 5 at 09:45.

**This also limits the levels.** G1a's daily figures are medians and sums, so they do not show it: on some days a side's total OI before 10:00 is 1 to 4 % low.

## 3. Why G2b fails: the last ten minutes, not the bars

`DATA1_G2_diagnosis_overnight.sql`, 58 day-sides (22 October left out: the session before it is not in our capture).

- **Our own stored chain at 15:30 misses the pre-open figure too**, by more than 1 % on 48 of 58; it is within 0.3 % of the bars on 51 of 58.
- **Our own last run, 15:40, equals the pre-open chain exactly on 46 of 58.** Contracts traded to 15:40 in October. The test took the 15:30 reading, so it missed ten minutes of trading. The choice of 15:30 was this lane's.
- **Even a perfect 15:40 reading would fail the 1 % line:** on 7 of 58 the exchange's figure changed overnight by 1.2 to 2.3 % (23, 27, 28 and 29 October).

## 4. Proposed next test

Plan, section 10: a new gate, on days not yet looked at, written before any comparison. For the engine's word.

## 5. All days

E = expiry day. "Gap" = (bars less stored) / stored, side total. "Prev. close" = G2b's figure. The control is empty on 30 October: no later session in the pull.

| Oct | Rank | Runs without stored row | Near-ties % | Same walls % | Same max pain % | OI change ok % | Gap 09:20 CE / PE % | Gap from 10:00 CE / PE % | Prev. close CE / PE % | Control: walls / max pain / change % |
|---|---|---|---|---|---|---|---|---|---|---|
| 05 | front | 71 | - | - | 100.00 | 52.14 | -0.366 / -1.272 | 0.000 / -0.021 | - / - | - / 7.04 / 5.00 |
| 07 | front | 10 | 19.7 | 100.00 | 98.59 | 95.00 | -0.013 / -0.046 | 0.000 / -0.001 | 6.087 / 4.844 | 0.00 / 0.00 / 0.71 |
| 08 | front | 0 | 28.2 | 100.00 | 100.00 | 97.14 | -0.030 / 0.024 | 0.000 / -0.001 | 0.545 / 3.055 | 1.96 / 29.58 / 0.00 |
| 09 | front | 0 | 38.0 | 97.73 | 100.00 | 96.43 | -0.344 / -0.399 | 0.000 / 0.000 | 2.076 / 1.579 | 15.91 / 16.90 / 0.00 |
| 12 | front | 0 | 22.5 | 100.00 | 100.00 | 100.00 | 0.000 / 0.001 | 0.000 / 0.000 | 5.789 / 6.331 | 18.18 / 12.68 / 0.00 |
| 14 | front | 0 | 40.8 | 100.00 | 100.00 | 0.71 | -3.480 / -1.537 | 0.000 / 0.000 | 3.341 / 8.433 | 30.95 / 8.45 / 0.00 |
| 15 | front | 0 | 2.8 | 100.00 | 100.00 | 100.00 | 0.000 / 0.009 | 0.000 / 0.000 | 2.238 / 2.530 | 1.45 / 0.00 / 2.14 |
| 16 | front | 6 | 3.1 | 100.00 | 100.00 | 100.00 | 0.000 / -0.024 | 0.000 / 0.000 | 3.389 / 4.377 | 9.52 / 1.41 / 0.71 |
| 22 | front | 0 | 57.7 | 100.00 | 100.00 | 52.14 | -0.406 / -0.830 | 0.000 / -0.001 | 1.634 / 0.613 | 56.67 / 8.45 / 5.71 |
| 23 | front | 0 | 15.5 | 100.00 | 100.00 | 15.00 | -0.813 / -0.978 | 0.000 / 0.000 | 0.363 / 1.264 | 41.67 / 52.11 / 1.43 |
| 26 | front | 1 | 5.7 | 100.00 | 100.00 | 99.29 | 0.001 / 0.015 | 0.001 / 0.000 | 3.180 / 2.890 | 15.15 / 23.94 / 2.14 |
| 28 | front | 0 | 22.5 | 100.00 | 100.00 | 97.86 | -0.060 / -0.265 | -0.001 / -0.001 | 11.412 / 6.072 | 0.00 / 1.41 / 1.43 |
| 29 | front | 1 | 17.1 | 100.00 | 100.00 | 50.00 | -1.276 / -0.582 | -0.001 / -0.002 | 3.614 / 4.518 | 0.00 / 0.00 / 1.43 |
| 30 | front | 0 | 52.1 | 100.00 | 100.00 | 62.14 | -0.564 / -0.847 | 0.000 / -0.002 | 2.698 / 4.696 | - / - / - |
| 06 E | front | 15 | 16.7 | 100.00 | 100.00 | 5.88 | -0.697 / -1.309 | 0.000 / -0.001 | 6.564 / 7.037 | 0.00 / 0.00 / 0.00 |
| 13 E | front | 0 | 13.0 | 100.00 | 100.00 | 98.53 | 0.001 / 0.005 | 0.000 / 0.000 | 5.331 / 9.572 | 6.67 / 1.45 / 0.74 |
| 19 E | front | 0 | 8.7 | 98.41 | 100.00 | 98.53 | 0.000 / 0.000 | 0.000 / 0.000 | 3.817 / 2.871 | 7.94 / 27.54 / 0.00 |
| 27 E | front | 0 | 10.1 | 100.00 | 100.00 | 98.53 | -0.004 / 0.005 | 0.000 / 0.001 | 6.469 / 5.814 | 25.81 / 34.78 / 0.00 |
| 05 | next | 71 | - | - | 100.00 | 50.00 | -0.347 / -2.276 | -0.008 / -0.016 | - / - | - / 12.68 / 2.86 |
| 06 | next | 71 | - | - | 98.59 | 100.00 | -0.288 / -0.473 | -0.002 / -0.003 | 1.179 / 2.684 | - / 50.70 / 1.43 |
| 07 | next | 71 | - | - | 100.00 | 6.43 | -1.136 / -3.830 | -0.084 / -0.053 | - / - | - / 0.00 / 0.00 |
| 08 | next | 71 | - | - | 100.00 | 99.29 | -0.302 / -0.197 | -0.005 / -0.023 | 6.100 / 4.744 | - / 43.66 / 0.00 |
| 09 | next | 71 | - | - | 100.00 | 100.00 | 0.027 / -0.442 | -0.002 / -0.012 | 2.141 / 0.866 | - / 74.65 / 0.00 |
| 12 | next | 71 | - | - | 100.00 | 54.29 | -1.127 / -0.407 | -0.005 / -0.005 | 0.470 / 2.190 | - / 36.62 / 0.71 |
| 13 | next | 71 | - | - | 100.00 | 99.29 | -0.002 / -0.020 | -0.003 / -0.011 | 1.521 / 2.133 | - / 1.41 / 1.43 |
| 14 | next | 71 | - | - | 100.00 | 100.00 | -0.038 / -0.072 | -0.001 / -0.007 | 0.022 / 0.580 | - / 100.00 / 24.29 |
| 15 | next | 71 | - | - | 100.00 | 100.00 | -0.034 / -0.055 | -0.001 / -0.004 | 0.857 / 0.398 | - / 0.00 / 7.14 |
| 16 | next | 71 | - | - | 98.59 | 100.00 | 0.013 / -0.097 | 0.000 / -0.004 | 0.360 / 1.295 | - / 52.11 / 6.43 |
| 19 | next | 71 | - | - | 100.00 | 100.00 | -0.005 / 0.076 | -0.002 / -0.004 | 0.980 / 0.780 | - / 0.00 / 1.43 |
| 22 | next | 71 | - | - | 100.00 | 100.00 | -0.060 / -0.590 | -0.003 / -0.006 | 0.030 / 0.562 | - / 19.72 / 1.43 |
| 23 | next | 71 | - | - | 100.00 | 34.29 | -0.780 / -1.077 | -0.003 / -0.003 | 1.534 / 2.599 | - / 54.93 / 2.14 |
| 26 | next | 71 | - | - | 100.00 | 100.00 | -0.108 / 0.162 | -0.003 / -0.004 | 0.097 / 1.269 | - / 12.68 / 0.00 |
| 27 | next | 71 | - | - | 100.00 | 100.00 | -0.002 / 0.000 | -0.004 / -0.007 | 1.130 / 2.906 | - / 5.63 / 0.71 |
| 28 | next | 71 | - | - | 100.00 | 70.71 | -0.879 / -0.877 | -0.034 / -0.045 | - / - | - / 2.82 / 0.00 |
| 29 | next | 71 | - | - | 100.00 | 100.00 | -0.577 / -0.220 | -0.003 / -0.008 | 2.444 / 3.698 | - / 0.00 / 3.57 |
| 30 | next | 71 | - | - | 100.00 | 51.43 | -0.502 / -1.062 | 0.001 / -0.007 | 3.467 / 4.404 | - / - / - |
