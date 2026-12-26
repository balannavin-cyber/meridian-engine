<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G2c_verdict_2026-12-26.md -->

# Gate G2c: closing reading, OI change since the previous close, and walls, NIFTY, 2 to 13 November 2026. Verdict (Sat 26 Dec 2026)

Run by the operator in the SQL editor, by 17:56 IST, with `DATA1_G2c_compare.sql` and `DATA1_G2c_opening.sql` as on `main` (`e94f0c8`), confirmed by the engine before the run. Read-only, free days. Nine sessions; 30 October is the anchor. OI = open interest.

## 1. Verdict: G2c PASSES on every line

| Line | Front, ordinary days (497 runs) | Front, expiry days (138) | Next (639) |
|---|---|---|---|
| Closing reading, worst day and side, at most 0.6 % | 0.142 %: **PASS** | 0.002 %: **PASS** | 0.081 %: **PASS** |
| OI change since the previous close, 10:00 to 15:10, at least 95 % | 99.77 % of 882: **PASS** | 99.18 % of 244: **PASS** | 100 % of 882: **PASS** |
| Walls, all runs, at least 98 % | 100 %: **PASS** | 100 %: **PASS** | 100 %: **PASS** |
| Formula, front, 100 % | 100 % | 100 % | no stored walls |
| Control misses its line (walls / change / closing) | 20.66 / 0.79 / 4.970: yes | 4.35 / 0.00 / 7.776: yes | 55.11 / 0.00 / 6.362: yes |

**What is proven, for NIFTY front and next:** the OI change since the previous close from 10:00, the put and call walls (so the corridor), and the closing reading from bars that run to the contract's stop.

## 2. What to know beside the pass

- **Load:** 358,691 rows, equal to the file. The role `data1_w` was switched on with a new password for it and is off again (read back as false).
- **Near-ties:** 15.1 %, 11.6 % and 11.1 % of runs. They are counted, by the definition fixed before the run: on a near-tie the bars' wall may be either of the two strikes. The query does not show how many runs needed that rule.
- **The wall control is weak on some days.** On 11 and 12 November the next expiry's walls did not move from one session to the next, so the control agrees on 100 % of those runs. Pooled it still misses the line. The other two controls miss it on every day tested.
- **Not judged:** the change of the next expiry on 4 and 11 November (no stored start). The control on 13 November (no later session).
- **Sunday 8 November** (not in our capture) is left out. On 9 November a leg not yet traded carries its reading of the 6th; the closing and change lines pass there all the same.
- **SENSEX is not tested here.** It is step 4.

## 3. The opening, shown and not judged

| Mark | 09:20 | 09:25 | 09:30 | 09:35 | 09:40 | 09:45 | 09:50 | 09:55 | 10:00 | 10:05 | 10:10 | 10:15 | 10:20 | 10:25 | 10:30 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Day-sides over 0.6 %, of 36 | 6 | 4 | 3 | 2 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Largest gap, % | 1.997 | 1.394 | 1.343 | 0.900 | 1.508 | 0.895 | 1.978 | 0.349 | 0.557 | 0.168 | 0.121 | 0.145 | 0.123 | 0.066 | 0.062 |

- From 10:00 no day-side is more than 0.6 % off. The largest is 0.557 % (4 November, next, PE, 10:00). **So the 10:00 cut stays.**
- Before 10:00 the largest is 1.997 % (5 November, next, PE, 09:20). Days with a gap over 0.6 %: 4, 5, 12 November. As in October, only some days lag, and why is not known.
- The share of run-sides inside the line from 09:20 to 09:55 was 91.07 %, 100 % and 94.64 %.

## 4. All days

E = expiry day. Closing in %, CE / PE. The control is walls / change / closing.

| Nov | Rank | Runs | Near-ties % | Walls ok % | Change ok % | Change ok before 10:00 % | Closing | Control |
|---|---|---|---|---|---|---|---|---|
| 10-30 | front | - | - | - | - | - | 0.006 / 0.002 | - / - / 4.970 |
| 11-02 | front | 71 | 21.1 | 100.00 | 99.21 | 100.00 | 0.069 / 0.008 | 0.00 / 2.38 / 7.176 |
| 11-04 | front | 71 | 26.8 | 100.00 | 100.00 | 56.25 | 0.000 / 0.000 | 0.00 / 0.79 / 28.394 |
| 11-05 | front | 71 | 5.6 | 100.00 | 100.00 | 87.50 | 0.056 / 0.059 | 0.00 / 0.00 / 23.125 |
| 11-06 | front | 71 | 5.6 | 100.00 | 99.21 | 100.00 | 0.012 / 0.000 | 0.00 / 1.59 / 36.290 |
| 11-11 | front | 71 | 4.2 | 100.00 | 100.00 | 100.00 | 0.026 / 0.033 | 80.28 / 0.00 / 31.114 |
| 11-12 | front | 71 | 25.4 | 100.00 | 100.00 | 93.75 | 0.001 / 0.004 | 43.66 / 0.00 / 12.318 |
| 11-13 | front | 71 | 16.9 | 100.00 | 100.00 | 100.00 | 0.142 / 0.034 | - / - / - |
| 11-03 E | front | 69 | 15.9 | 100.00 | 100.00 | 100.00 | 0.000 / 0.000 | 0.00 / 0.00 / 7.776 |
| 11-09 E | front | 69 | 7.2 | 100.00 | 98.36 | 100.00 | 0.001 / 0.002 | 8.70 / 0.00 / 26.636 |
| 10-30 | next | - | - | - | - | - | 0.002 / 0.015 | - / - / 83.822 |
| 11-02 | next | 71 | 2.8 | 100.00 | 100.00 | 100.00 | 0.000 / 0.081 | 84.51 / 0.00 / 96.658 |
| 11-03 | next | 71 | 7.0 | 100.00 | 100.00 | 100.00 | 0.001 / 0.000 | 33.80 / 0.00 / 63.816 |
| 11-04 | next | 71 | 18.3 | 100.00 | - | - | 0.040 / 0.000 | 43.66 / - / 98.629 |
| 11-05 | next | 71 | 39.4 | 100.00 | 100.00 | 62.50 | 0.016 / 0.007 | 4.23 / 0.00 / 75.720 |
| 11-06 | next | 71 | 22.5 | 100.00 | 100.00 | 100.00 | 0.004 / 0.004 | 73.24 / 0.00 / 126.666 |
| 11-09 | next | 71 | 9.9 | 100.00 | 100.00 | 100.00 | 0.002 / 0.000 | 1.41 / 0.00 / 82.655 |
| 11-11 | next | 71 | 0.0 | 100.00 | - | - | 0.001 / 0.000 | 100.00 / - / 6.362 |
| 11-12 | next | 71 | 0.0 | 100.00 | 100.00 | 100.00 | 0.000 / 0.008 | 100.00 / 0.00 / 11.357 |
| 11-13 | next | 71 | 0.0 | 100.00 | 100.00 | 100.00 | 0.000 / 0.001 | - / - / - |

## 5. Added 26 Dec: how many runs the near-tie rule decided

Asked for by the engine, not blocking (`DATA1_G2c_ties.sql`).

| | Runs | Near-tie runs | Decided by the rule | Walls without the rule |
|---|---|---|---|---|
| Front, ordinary days | 497 | 75 | 0 | 100.00 % |
| Front, expiry days | 138 | 16 | 0 | 100.00 % |
| Next | 639 | 71 | 2, both on the call side | 99.69 % |

**The wall line (98 %) passes without the rule too.**
