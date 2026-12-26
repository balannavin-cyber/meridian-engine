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
- It differs by day: on 12, 13, 15, 16, 19, 26 and 27 October the front has almost no gap. **Why some days lag is not known.** The delay itself is 1 to 5 minutes (section 6).
- **A later start does not cure it.** Day-sides more than 0.6 % off: 12 at 09:25, 14 at 09:30, 5 at 09:45.

**This also limits the levels.** G1a's daily figures are medians and sums, so they do not show it: on some days a side's total OI before 10:00 is 1 to 4 % low.

## 3. Why G2b fails: the last ten minutes, not the bars

`DATA1_G2_diagnosis_overnight.sql`, 58 day-sides (22 October left out: the session before it is not in our capture).

- **Our own stored chain at 15:30 misses the pre-open figure too**, by more than 1 % on 48 of 58; it is within 0.3 % of the bars on 51 of 58.
- **Our own last run, 15:40, equals the pre-open chain exactly on 46 of 58.** Contracts traded to 15:40 in October. The test took the 15:30 reading, so it missed ten minutes of trading. The choice of 15:30 was this lane's.
- **Even a perfect 15:40 reading would fail the 1 % line:** on 7 of 58 the exchange's figure changed overnight by 1.2 to 2.3 % (23, 27, 28 and 29 October).

## 4. Proposed next test

Plan, section 10: gate G2c, on days not yet looked at, written before any comparison. **Engine, 26 Dec:** this verdict accepted as recorded; max pain accepted for NIFTY front and next, walls for the front on expiry days; front walls on ordinary days stay inconclusive; G2c accepted with four additions.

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

## 6. Added 26 Dec: how late the bars were at 09:20

`data1_open_lag.py`, on the pulled files. "Reached" = the first minute at which the bars' side total is at or above our own 09:20 total. The last columns are the bars against that total, in %, so many minutes later. Limits: the total runs over every pulled leg, and our total is worked out from the gap, known to 0.001 %.

| Day | Rank | Side | Gap 09:20 % | Reached | Minutes late | +1 | +2 | +3 | +5 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-05 | front | PE | -1.272 | 09:21 | 1 | 0.619 | 2.130 | 2.754 | 5.553 | 13.045 |
| 2026-10-06 | front | CE | -0.697 | 09:21 | 1 | 1.653 | 3.313 | 5.152 | 6.524 | 9.631 |
| 2026-10-06 | front | PE | -1.309 | 09:21 | 1 | 1.900 | 3.705 | 6.170 | 8.611 | 18.831 |
| 2026-10-07 | front | PE | -0.046 | 09:21 | 1 | 1.770 | 2.986 | 4.296 | 6.037 | 9.273 |
| 2026-10-14 | front | CE | -3.480 | 09:21 | 1 | 0.014 | 2.225 | 4.089 | 7.554 | 14.494 |
| 2026-10-14 | front | PE | -1.537 | 09:22 | 2 | -0.007 | 1.366 | 3.589 | 4.629 | 8.927 |
| 2026-10-22 | front | PE | -0.830 | 09:21 | 1 | 0.237 | 1.160 | 1.537 | 2.703 | 4.190 |
| 2026-10-23 | front | CE | -0.813 | 09:21 | 1 | 0.256 | 1.142 | 2.645 | 3.711 | 5.444 |
| 2026-10-23 | front | PE | -0.978 | 09:21 | 1 | 0.417 | 1.432 | 2.458 | 4.290 | 6.924 |
| 2026-10-29 | front | CE | -1.276 | 09:21 | 1 | 0.020 | 0.555 | 1.586 | 2.955 | 3.800 |
| 2026-10-30 | front | PE | -0.847 | 09:21 | 1 | 0.466 | 1.813 | 2.752 | 4.463 | 8.931 |
| 2026-10-05 | next | PE | -2.276 | 09:22 | 2 | -0.219 | 0.733 | 1.410 | 3.082 | 7.154 |
| 2026-10-07 | next | CE | -1.136 | 09:22 | 2 | -0.410 | 0.129 | 0.357 | 1.280 | 4.857 |
| 2026-10-07 | next | PE | -3.830 | 09:25 | 5 | -3.242 | -1.688 | -1.225 | 1.266 | 6.623 |
| 2026-10-12 | next | CE | -1.127 | 09:21 | 1 | 0.277 | 1.148 | 1.645 | 2.750 | 7.147 |
| 2026-10-23 | next | CE | -0.780 | 09:23 | 3 | -0.059 | -0.228 | 0.349 | 0.500 | 1.819 |
| 2026-10-23 | next | PE | -1.077 | 09:21 | 1 | 0.004 | 0.330 | 0.877 | 2.347 | 3.463 |
| 2026-10-28 | next | CE | -0.879 | 09:21 | 1 | 0.267 | 1.712 | 2.519 | 4.239 | 7.306 |
| 2026-10-28 | next | PE | -0.877 | 09:22 | 2 | -0.067 | 0.624 | 1.331 | 3.090 | 6.474 |
| 2026-10-30 | next | PE | -1.062 | 09:23 | 3 | -0.492 | -0.022 | 0.544 | 1.470 | 2.997 |
