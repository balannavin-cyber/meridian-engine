# MERIDIAN TRADE experiment register — addendum 72 (Sun 20 Dec 2026, 17:50 IST, read from the clock)

**PM-1 stage 1 part 1: COMPLETE. Third run, 17:46 IST, box on `68329c7` (PR #89), code v1.2, exit 0, checks ALL YES.**
Evidence (registered; stage 2 may use only these for part 1): `runtime/s1/PM1-S1A-NIFTY.json` sha256
`9e5cd37b22ef8320aa270025169302ee7d612bea569cb78e2871e9a4112be980`; `PM1-S1A-SENSEX.json` sha256
`42a4544473eb6a77e8e17f13e373b79a0060f327667204a167463587ac761e36`. Coverage only; no outcome read, printed or stored.
Board readings and section 4 E are identical to the first two runs (addendum 70). Stage 1 is not complete until part 2 runs.

## 1. Candle coverage (to 15:15, addendum 71)

| | NIFTY | SENSEX |
|---|---|---|
| Sessions with candles / dropped | 71 / 2 | 73 / 2 |
| Observations with candle readings | 461 of 480 | 474 of 493 |
| Sold strike BEYOND the last 75-minute candle level | 446 of 461 (97 %) | 464 of 474 (98 %) |
| Sold strike BEYOND the previous day's candle level | 375 of 461 (81 %) | 384 of 474 (81 %) |
| Last-75-minute level and a wall TOGETHER, of observations with walls | 58 of 264 (22 %) | 28 of 299 (9 %) |
| Previous-day level and a wall TOGETHER, of observations with walls | 39 of 264 (15 %) | 38 of 299 (13 %) |
| Entry-day first 45 minutes against the lean (observations) | no lean 293, agree 121, oppose 47 | no lean 318, agree 73, oppose 80 |

## 2. What the coverage says about stage 2, before any outcome is seen

1. **The last 75-minute candle level cannot separate anything about the sold strike:** the strike is beyond it at 97 and
   98 % of observations. Pair (i) of the stage 2 draft, as written on that level, would be empty. The previous day's
   level has spread (81 % beyond, 19 % inside). Proposed to the operator: pair (i) uses the previous day's level. The
   stage 2 text is a draft and no outcome has been joined, so this is a change of design, not of a result.
2. Pair (ii) (lean against the opening candle) rests on about a third of observations; most entries had no lean.
3. Pair (iii) (level and wall together) is thin: 58 and 28 observations on the 75-minute level.
4. The last 75-minute level had been traded through at 3 to 8 % of P50 and P75 observations and at about half or more of
   GB and Z observations. These kinds are set by the position's value at that moment, not by how it ended; this is
   noted as description only.

## 3. Expectation 7 (text section 7)

| Part | Result |
|---|---|
| Level and wall TOGETHER at fewer than one in five of observations with walls | NIFTY 22 %: WRONG, narrowly. SENSEX 9 %: HELD |
| Sold strike BEYOND the last 75-minute level at more than half of all observations | HELD (93 % and 94 % of all observations), and so far beyond half that the reading has no spread |

Expectations 2 and 4 wait for part 2.
