# MERIDIAN TRADE — PA-1 premium adequacy: result

**Written:** Mon 14 Dec 2026, 07:51 IST (engine lane, S110).
**Registered in:** `claude/meridian_trade_experiment_register_2026-12-14_addendum2.md`. **Design:** Strategy Architecture v1.4 with amendment A1 (frozen 14 Dec 07:18 IST).
**Code:** `meridian-engine` `4dcc571` (PR #51), `run_pa1_premium.py` `PA1-v1`, model `BLACK76-FWD-UNDISC-1`. Box test: `PA1 PREMIUM PASS (16/16; 15/15)`.
**Run:** production box, 14 Dec about 02:05 UTC, read-only. Files `runtime/x1_put_wall/PA1-NIFTY.jsonl`, `PA1-SENSEX.jsonl`.
**No outcomes were read.** One 10:00 run per entry point; nothing after 10:35 of an entry day; no position opened.

## 1. Sample

13 weekly cycles per index, 52 entry points per index, 46 with a session to enter on. Six entry points per index have no such session because the cycle is shorter than five sessions (NIFTY: all six at four sessions left; SENSEX: five at four left, one at three left). No entry point lacked a run, and no leg lacked a usable quote. The wall method is priced on 3 to 8 entry points per row: no wall is stored before 5 Oct 2026.

## 2. Credit as a share of maximum loss, median (and lowest), per cent

| Sessions left | Method | NIFTY median (min) | SENSEX median (min) | Median distance below spot, NIFTY / SENSEX | Median own delta, NIFTY / SENSEX |
|---|---|---|---|---|---|
| 4 | DELTA-0.30 | 23.3 (16.3) | 24.0 (21.8) | 0.74 % / 0.94 % | 0.307 / 0.300 |
| 3 | DELTA-0.30 | 23.9 (16.7) | 23.8 (19.5) | 0.79 % / 0.78 % | 0.304 / 0.302 |
| 2 | DELTA-0.30 | 19.0 (16.1) | 22.5 (15.2) | 0.72 % / 0.69 % | 0.297 / 0.301 |
| 1 | DELTA-0.30 | 17.9 (13.0) | 19.3 (15.3) | 0.49 % / 0.61 % | 0.306 / 0.305 |
| 4 | DIST-1.0 | 16.3 (4.7) | 20.8 (8.1) | 1.16 % / 1.09 % | 0.241 / 0.268 |
| 3 | DIST-1.0 | 14.5 (5.8) | 18.3 (8.1) | 1.09 % / 1.05 % | 0.239 / 0.254 |
| 2 | DIST-1.0 | 13.7 (3.8) | 14.1 (4.6) | 1.12 % / 1.09 % | 0.208 / 0.218 |
| 1 | DIST-1.0 | 7.1 (1.6) | 10.7 (3.3) | 1.12 % / 1.06 % | 0.158 / 0.198 |
| 4 | DIST-0.5 | 27.7 (8.8) | 31.8 (15.7) | 0.63 % / 0.54 % | 0.346 / 0.360 |
| 1 | DIST-0.5 | 14.3 (4.8) | 21.1 (10.6) | 0.55 % / 0.59 % | 0.265 / 0.311 |
| 4 | DIST-1.5 | 11.4 (2.6) | 13.4 (4.9) | 1.60 % / 1.60 % | 0.185 / 0.195 |
| 1 | DIST-1.5 | 3.8 (0.6) | 5.1 (1.0) | 1.61 % / 1.56 % | 0.096 / 0.111 |

The full table for all seven methods, with quartiles and bin counts, is in the two log files (`/tmp/pa1_nifty.log`, `/tmp/pa1_sensex.log`) and the result files.

## 3. Entry points below candidate floors (count of priced entries)

| Method | Sessions left | NIFTY below 5 % / 10 % / 15 % | SENSEX below 5 % / 10 % / 15 % | Priced (N / S) |
|---|---|---|---|---|
| DELTA-0.30 | 4 | 0 / 0 / 0 | 0 / 0 / 0 | 7 / 8 |
| DELTA-0.30 | 3 | 0 / 0 / 0 | 0 / 0 / 0 | 13 / 12 |
| DELTA-0.30 | 2 | 0 / 0 / 0 | 0 / 0 / 0 | 13 / 13 |
| DELTA-0.30 | 1 | 0 / 0 / 4 | 0 / 0 / 0 | 13 / 13 |
| DIST-1.0 | 4 | 1 / 2 / 3 | 0 / 1 / 2 | 7 / 8 |
| DIST-1.0 | 3 | 0 / 3 / 7 | 0 / 2 / 3 | 13 / 12 |
| DIST-1.0 | 2 | 1 / 5 / 8 | 1 / 3 / 8 | 13 / 13 |
| DIST-1.0 | 1 | 4 / 10 / 12 | 3 / 4 / 10 | 13 / 13 |
| DIST-1.5 | 1 | 9 / 12 / 13 | 6 / 13 / 13 | 13 / 13 |

DELTA-0.35 and DELTA-0.40 have no entry below 10 % anywhere; their lowest readings are 14.1 % and 20.9 % (NIFTY, one session left).

## 4. The four statements made before the run

| # | Statement | Result |
|---|---|---|
| 1 | For the same distance, the ratio falls as sessions remaining fall | **Met in 5 of 6 series.** Exception: NIFTY DIST-0.5 rises from 27.7 (four left, 7 entries) to 29.4 (three left, 13 entries); the two rows are different sets of cycles |
| 2 | With one session remaining, the median of DIST-1.0 is below 5 % | **Not met.** NIFTY 7.1 %, SENSEX 10.7 %. The engine's expectation was too low. Below 5 % on 4 of 13 (NIFTY) and 3 of 13 (SENSEX) |
| 3 | DELTA-0.30's median is above DIST-1.0's at every entry point | **Met**, 8 of 8 |
| 4 | WALL is priced on fewer entry points | **Met** |

## 5. What it shows

1. **A fixed 1 % is a different trade at each point of the cycle.** Its own delta falls from about 0.24 to 0.27 with four sessions left to 0.16 to 0.20 with one left, and its credit share roughly halves (NIFTY 16.3 % to 7.1 %; SENSEX 20.8 % to 10.7 %). This is the operator's point of 14 Dec, measured.
2. **A fixed delta keeps the premium nearly constant and moves the strike instead.** At 0.30 the median credit share stays between 17.9 % and 24.0 % at every entry point on both indices, while the strike moves in from about 0.74 % to 0.49 % below spot (NIFTY) and 0.94 % to 0.61 % (SENSEX). Selection lands on target: median own delta 0.297 to 0.307.
3. **The wall method is the most variable**: 3.7 % to 48.6 % credit share, 0.52 % to 1.87 % median distance, on few entries.
4. More credit is not better by itself: a closer strike is paid more because it is hit more often. PA-1 says nothing about results.

## 6. For the operator's ruling: the minimum credit

For scale (approximate): with a width of about 240 points and a NIFTY lot of 65, a credit share of 5 % is about 11 points (about ₹740 a lot), 10 % about 22 points (about ₹1,420), 15 % about 31 points (about ₹2,040). Round-trip charges on four orders are of the order of ₹100 a lot.

| Floor | Effect |
|---|---|
| 5 % | Removes only the thinnest late entries of DIST-1.0 and DIST-1.5. Charges take roughly an eighth of such a credit |
| **10 % (engine's suggestion)** | Removes nothing from any delta method. Removes 10 of 13 NIFTY and 4 of 13 SENSEX entries of DIST-1.0 with one session left, and nearly all of DIST-1.5 late in the cycle |
| 15 % | Also removes 4 of 13 NIFTY DELTA-0.30 entries with one session left, and more than half of DIST-1.0 from three sessions left |

The floor is fixed before any P&L run and is not moved afterwards. Proposal: E1 to E4 report every comparison both with the floor applied and without it, so the floor's effect is visible and is not a hidden filter.
