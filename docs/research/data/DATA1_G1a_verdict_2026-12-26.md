<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G1a_verdict_2026-12-26.md -->

# Gate G1a: Fyers bars against our own stored snapshots, October 2026. Verdict (Sat 26 Dec 2026)

Run by the operator in the SQL editor, about 09:15 IST, with `DATA1_G1a_compare.sql` as merged in PR #132 (`24b5ad2`). Pass lines and definitions were fixed and accepted before the run. Read-only; free days only.

## 1. Verdict

| | Judged cells | Worst leg difference (line 1.0 / 1.5 %) | Worst side total (line 0.3 %) | Minute test | Control | Verdict |
|---|---|---|---|---|---|---|
| **NIFTY front** | 17 | 0.118 % | 0.004 % | 17 of 17 | fails on 16 of 16, least 29 % | **PASS** |
| **NIFTY next** | 15 | 0.122 % | 0.037 % | 15 of 15 | fails on 14 of 14, least 13 % | **PASS** |
| **SENSEX front** | 17 | 0.158 % | 0.028 % | 17 of 17 | fails on 16 of 16, least 34 % | **PASS** |
| **SENSEX next** | 14 | 1.300 % | **1.562 %** | 14 of 14 | fails on 14 of 14, least 32 % | **FAIL** on the side line |

SENSEX next breaks the 0.3 % side line on **8 of 14** judged days: 6, 7, 12, 13, 14, 26, 27 and 28 October. Its leg line and minute line hold on every judged day. The failure is recorded; no line is changed.

## 2. What the engine asked to see

| Item | Result |
|---|---|
| Runs against expected | Equal on all 72 cells: 71, and 69 for the expiring contract on expiry day |
| Cells not judged | NIFTY 4, SENSEX 5, each one the first pulled day of its expiry |
| Database size | 54,851,972,243 bytes before the load, 55,671,557,267 after: 819,585,024 more (0.82 GB) |
| Load | 3,498,357 and 850,596 rows, equal to the files; the 120-second limit was not hit |

## 3. Limits of this result

- It tests open interest. Prices are tested by G1b and G5.
- 30 October has no control: the pull holds no later session. The query prints "true" there; it is counted here as not tested.
- The SENSEX next cells shown but not judged (5, 9, 23 and 30 October) are worse than the judged ones, up to 5.2 % on legs. They are the days with no earlier reading to carry.

## 4. SENSEX next: the cause

**Added 26 Dec, after the diagnosis and the volume check.** Legs with no bar yet that day hold 1.0 % of the OI and make 24 % of the gap; legs with a bar in the last 5 minutes hold 99.0 % and make 68 %. Many of those bars are copies of an older one (`DATA1_D_copied_bars_2026-12-26.md`), so old readings may explain more than the 24 %. As first written:

The pattern: the error is largest when an expiry is far off and shrinks as it nears (expiry 15 Oct: 1.30, 0.59, 0.27 % on 6, 7 and 8 October); puts are worse on most days. **A guess, not a finding:** a thin leg's last bar holds the open interest from before that trade was counted, and nothing corrects it until the leg trades again. `DATA1_G1a_diagnosis.sql` (read-only) splits the error by the age of the bar and settles it.

## 5. Proposed; all accepted by the engine on 26 Dec 2026

*The engine adds: SENSEX series that lose their next-expiry part are marked `front only`; a later attempt is a new gate, registered first; prices in part C wait for question D.*

1. **NIFTY:** accept, and let step 3 (NIFTY, October 2026) start.
2. **SENSEX front:** accept. Step 4 follows step 3 as planned.
3. **SENSEX next:** build **no open-interest series from bars** for it (OI change, walls, gamma, DEX), in any period. Its prices may still be used for volatility, front against next, under the `THIN` rule and only if G5 passes. From 23 Sep 2026 our own snapshots hold its open interest.
4. **Part C (31 Aug to 22 Sep 2026):** NIFTY may be used; SENSEX for prices only.

## 6. All cells

All figures in per cent. E = expiry day. "at" and "3 min" are the leg difference at the twelve half-hour marks, at the right minute and three minutes earlier. NIFTY, then SENSEX.

| Oct | Expiry | leg | CE | PE | at | 3 min | control | absent | Result |
|---|---|---|---|---|---|---|---|---|---|
| 05 front | 10-06 | 0.107 | 0.002 | 0.031 | 0.146 | 1.473 | 66.074 | 0.011 | not judged |
| 05 next | 10-13 | 0.104 | 0.011 | 0.021 | 0.103 | 0.853 | 65.355 | 0.017 | not judged |
| 06 front | 10-06 E | 0.057 | 0.001 | 0.001 | 0.047 | 1.689 | 47.812 | 0.001 | pass |
| 06 next | 10-13 | 0.068 | 0.005 | 0.007 | 0.067 | 0.608 | 102.642 | 0.001 | pass |
| 07 front | 10-13 | 0.118 | 0.001 | 0.003 | 0.130 | 1.396 | 43.225 | 0.000 | pass |
| 07 next | 10-19 | 0.235 | 0.092 | 0.087 | 0.272 | 1.405 | 85.851 | 0.110 | not judged |
| 08 front | 10-13 | 0.080 | 0.003 | 0.002 | 0.095 | 1.170 | 53.504 | 0.000 | pass |
| 08 next | 10-19 | 0.122 | 0.010 | 0.037 | 0.186 | 1.000 | 50.995 | 0.005 | pass |
| 09 front | 10-13 | 0.104 | 0.001 | 0.002 | 0.151 | 1.204 | 38.841 | 0.000 | pass |
| 09 next | 10-19 | 0.092 | 0.006 | 0.014 | 0.104 | 0.731 | 74.110 | 0.003 | pass |
| 12 front | 10-13 | 0.034 | 0.001 | 0.002 | 0.022 | 1.211 | 48.170 | 0.000 | pass |
| 12 next | 10-19 | 0.056 | 0.006 | 0.009 | 0.049 | 0.715 | 68.101 | 0.000 | pass |
| 13 front | 10-13 E | 0.095 | 0.001 | 0.002 | 0.142 | 1.598 | 47.226 | 0.000 | pass |
| 13 next | 10-19 | 0.072 | 0.007 | 0.012 | 0.078 | 0.864 | 119.948 | 0.000 | pass |
| 14 front | 10-19 | 0.087 | 0.002 | 0.002 | 0.102 | 1.264 | 37.244 | 0.000 | pass |
| 14 next | 10-27 | 0.041 | 0.003 | 0.007 | 0.047 | 0.261 | 12.963 | 0.006 | pass |
| 15 front | 10-19 | 0.023 | 0.001 | 0.001 | 0.017 | 1.141 | 71.331 | 0.000 | pass |
| 15 next | 10-27 | 0.029 | 0.003 | 0.005 | 0.037 | 0.370 | 21.195 | 0.003 | pass |
| 16 front | 10-19 | 0.028 | 0.001 | 0.004 | 0.036 | 1.349 | 54.716 | 0.000 | pass |
| 16 next | 10-27 | 0.030 | 0.002 | 0.005 | 0.057 | 0.395 | 27.158 | 0.003 | pass |
| 19 front | 10-19 E | 0.078 | 0.000 | 0.001 | 0.047 | 2.266 | 48.724 | 0.000 | pass |
| 19 next | 10-27 | 0.045 | 0.004 | 0.004 | 0.047 | 0.669 | 95.322 | 0.002 | pass |
| 22 front | 10-27 | 0.036 | 0.001 | 0.001 | 0.047 | 0.770 | 34.408 | 0.000 | pass |
| 22 next | 11-03 | 0.085 | 0.005 | 0.012 | 0.117 | 0.812 | 43.771 | 0.003 | pass |
| 23 front | 10-27 | 0.049 | 0.002 | 0.002 | 0.065 | 1.117 | 29.261 | 0.000 | pass |
| 23 next | 11-03 | 0.060 | 0.007 | 0.008 | 0.055 | 0.649 | 37.698 | 0.001 | pass |
| 26 front | 10-27 | 0.046 | 0.002 | 0.002 | 0.059 | 1.233 | 41.481 | 0.000 | pass |
| 26 next | 11-03 | 0.050 | 0.006 | 0.008 | 0.046 | 0.767 | 65.136 | 0.000 | pass |
| 27 front | 10-27 E | 0.086 | 0.002 | 0.003 | 0.138 | 1.556 | 36.656 | 0.000 | pass |
| 27 next | 11-03 | 0.065 | 0.006 | 0.007 | 0.074 | 0.686 | 133.757 | 0.000 | pass |
| 28 front | 11-03 | 0.099 | 0.001 | 0.001 | 0.224 | 1.524 | 31.724 | 0.000 | pass |
| 28 next | 11-09 | 0.207 | 0.066 | 0.058 | 0.252 | 1.092 | 61.660 | 0.092 | not judged |
| 29 front | 11-03 | 0.048 | 0.001 | 0.003 | 0.058 | 1.160 | 57.534 | 0.000 | pass |
| 29 next | 11-09 | 0.070 | 0.007 | 0.010 | 0.079 | 0.843 | 64.594 | 0.004 | pass |
| 30 front | 11-03 | 0.045 | 0.001 | 0.002 | 0.077 | 1.338 | - | 0.000 | pass |
| 30 next | 11-09 | 0.074 | 0.006 | 0.012 | 0.108 | 0.724 | - | 0.001 | pass |

| Oct | Expiry | leg | CE | PE | at | 3 min | control | absent | Result |
|---|---|---|---|---|---|---|---|---|---|
| 05 front | 10-08 | 0.215 | 0.032 | 0.370 | 0.250 | 2.105 | 57.577 | 0.161 | not judged |
| 05 next | 10-15 | 3.801 | 1.197 | 5.172 | 3.777 | 5.493 | 170.053 | 2.899 | not judged |
| 06 front | 10-08 | 0.079 | 0.018 | 0.024 | 0.129 | 1.428 | 152.595 | 0.019 | pass |
| 06 next | 10-15 | 1.300 | 0.505 | 1.562 | 1.339 | 2.367 | 182.008 | 0.655 | **FAIL (side)** |
| 07 front | 10-08 | 0.077 | 0.004 | 0.008 | 0.176 | 2.635 | 108.548 | 0.005 | pass |
| 07 next | 10-15 | 0.592 | 0.271 | 0.473 | 0.593 | 2.087 | 142.536 | 0.138 | **FAIL (side)** |
| 08 front | 10-08 E | 0.086 | 0.002 | 0.003 | 0.252 | 3.455 | 58.630 | 0.001 | pass |
| 08 next | 10-15 | 0.271 | 0.041 | 0.148 | 0.261 | 1.709 | 233.915 | 0.031 | pass |
| 09 front | 10-15 | 0.072 | 0.012 | 0.024 | 0.093 | 1.649 | 59.181 | 0.007 | pass |
| 09 next | 10-22 | 2.810 | 1.307 | 2.462 | 2.813 | 4.184 | 163.154 | 1.431 | not judged |
| 12 front | 10-15 | 0.137 | 0.011 | 0.028 | 0.110 | 1.708 | 39.932 | 0.023 | pass |
| 12 next | 10-22 | 0.842 | 0.389 | 0.673 | 0.796 | 2.031 | 92.249 | 0.074 | **FAIL (side)** |
| 13 front | 10-15 | 0.071 | 0.007 | 0.016 | 0.113 | 1.568 | 158.462 | 0.008 | pass |
| 13 next | 10-22 | 0.988 | 0.168 | 1.198 | 0.838 | 1.993 | 155.867 | 0.026 | **FAIL (side)** |
| 14 front | 10-15 | 0.098 | 0.005 | 0.006 | 0.205 | 1.924 | 99.846 | 0.003 | pass |
| 14 next | 10-22 | 0.710 | 0.172 | 0.909 | 0.694 | 1.700 | 133.208 | 0.009 | **FAIL (side)** |
| 15 front | 10-15 E | 0.121 | 0.005 | 0.002 | 0.280 | 2.698 | 64.757 | 0.001 | pass |
| 15 next | 10-22 | 0.257 | 0.042 | 0.091 | 0.249 | 1.625 | 331.873 | 0.003 | pass |
| 16 front | 10-22 | 0.076 | 0.008 | 0.008 | 0.102 | 2.155 | 48.595 | 0.000 | pass |
| 16 next | 10-29 | 0.589 | 0.106 | 0.158 | 0.593 | 1.103 | 32.409 | 0.059 | pass |
| 19 front | 10-22 | 0.063 | 0.005 | 0.004 | 0.137 | 1.691 | 353.953 | 0.000 | pass |
| 19 next | 10-29 | 0.531 | 0.066 | 0.207 | 0.520 | 1.227 | 229.365 | 0.020 | pass |
| 22 front | 10-22 E | 0.115 | 0.002 | 0.002 | 0.300 | 3.307 | 49.161 | 0.000 | pass |
| 22 next | 10-29 | 0.392 | 0.042 | 0.058 | 0.430 | 1.661 | 254.767 | 0.005 | pass |
| 23 front | 10-29 | 0.101 | 0.011 | 0.018 | 0.178 | 1.914 | 45.784 | 0.001 | pass |
| 23 next | 11-05 | 1.748 | 0.603 | 1.084 | 1.737 | 3.463 | 66.639 | 0.410 | not judged |
| 26 front | 10-29 | 0.078 | 0.007 | 0.014 | 0.140 | 1.665 | 33.894 | 0.000 | pass |
| 26 next | 11-05 | 1.047 | 0.395 | 0.762 | 1.060 | 2.088 | 68.612 | 0.076 | **FAIL (side)** |
| 27 front | 10-29 | 0.086 | 0.012 | 0.008 | 0.116 | 1.210 | 159.319 | 0.000 | pass |
| 27 next | 11-05 | 0.802 | 0.497 | 0.444 | 0.798 | 1.754 | 207.682 | 0.020 | **FAIL (side)** |
| 28 front | 10-29 | 0.109 | 0.009 | 0.009 | 0.212 | 2.432 | 108.998 | 0.000 | pass |
| 28 next | 11-05 | 0.795 | 0.170 | 0.835 | 0.799 | 2.176 | 101.035 | 0.004 | **FAIL (side)** |
| 29 front | 10-29 E | 0.158 | 0.004 | 0.004 | 0.188 | 3.118 | 59.352 | 0.000 | pass |
| 29 next | 11-05 | 0.657 | 0.073 | 0.259 | 0.425 | 1.769 | 274.562 | 0.001 | pass |
| 30 front | 11-05 | 0.120 | 0.017 | 0.013 | 0.196 | 2.092 | - | 0.000 | pass |
| 30 next | 11-12 | 5.209 | 4.558 | 4.059 | 5.155 | 7.180 | - | 2.269 | not judged |
