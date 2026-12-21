# MERIDIAN TRADE experiment register — addendum 80 (Mon 21 Dec 2026, 07:09 IST, read from the clock)

**PM-1 stage 1 is complete on both indices. Coverage only; no outcome joined.**

Part 2b rerun: `run_pm1_stage1c.py` v1.1, box, 06:49 to before 07:08 IST, exit 0, all eight checks YES on each index.

## 1. The registered evidence of stage 1 (stage 2 and RE-1 may use only these)

| File | NIFTY sha256 | SENSEX sha256 |
|---|---|---|
| Part 1 `PM1-S1A` | `3def1d0ff0f7585ba710a7b5cad0b37dfc00e1b9b0fe480afffbe5c142e427ed` | `ec6965d345d7d4e2da7bbcb7dee901d5ff8236ae7ea88081ff911e89f2899d6f` |
| Part 2a `PM1-S1B` | `dd1eff59ec91b7df58e465c99ed01848435152353a60a9c0b070a19a6ea824dc` | `c56f77a0bbe1ea3e2e5cbc4c2b1c03275a29361d4ab88cd67bc767f5105446fe` |
| Part 2b `PM1-S1C` | `01daf74578e5f33791c31d572b2228a5b0f298b3c3d37774ee33262482cce1db` | `c6de6f3cb1824c8dfb8c90406e86555e07c480978624fc33ea24b64cdc6d0189` |

The v1 part 2b files of addendum 78 (`2338a153…`, `fd6f9451…`) are superseded.

## 2. Part 2b coverage

| | NIFTY | SENSEX |
|---|---|---|
| Moments with a quote run | 262 of 262 | 228 of 270 (42 on defect days) |
| Quote run is the checkpoint's own | 257 | 224 |
| Baseline entries re-picked: strikes / credit differ | 0 / 0 of 78 | 0 / 0 of 70 |
| Moments with wall strikes, open interest and volatility read | 156 | 142 |
| Top strike's share of gross gamma, median | 0.14 | 0.11 |
| Front expiry's share of gross gamma | not formed | not formed |
| Sides proposed by the rules before the premium test | 56 | 68 |
| Turned to NO TRADE as premium thin | 20 | 16 |
| Final PUT or CALL | 36 | 52 |

The rules against the open position, at P50 and P75 (SAME SIDE / OTHER SIDE / NO TRADE): NIFTY 5 / 1 / 49 and
4 / 0 / 29; SENSEX 7 / 4 / 40 and 4 / 0 / 23.

## 3. The stage 1 text's expectations, scored

| # | Expectation | Result |
|---|---|---|
| 1 | Walls and the like at under half the moments | **Wrong.** 156 of 262 (60 %) and 142 of 270 (53 %) |
| 2 | Net gamma, concentration, breadth, skew at over four in five | **Mixed.** Skew and NIFTY gamma yes (92 %); SENSEX gamma 79 %; breadth 72 % and 65 % |
| 3 | Fewer than one moment in twenty LATE | **Wrong, narrowly.** Part 2a: 21 of 262 (8 %) and 16 of 270 (6 %) |
| 4 | At P50 and P75 NO TRADE over half; where a side, more often the position's | **Held** on both indices |
| 5 | Sold strike UNCOVERED at over half the moments with walls | to be read from part 1's file at the stage 2 freeze |
| 6 | SENSEX fell more than NIFTY on 40 to 60 % of its late-put intervals | **Held.** 12 of 26 (46 %) |
| 7 | Level and wall TOGETHER under one in five; sold strike BEYOND the last 75-minute level over half | **Mixed.** TOGETHER 22 % NIFTY, 9 % SENSEX; BEYOND 97 % and 98 % |

Addendum 77's three: 1 held; 2 held under the replacement check (addendum 79); 3 held (20 of 56, 16 of 68).

## 4. Cautions carried to stage 2

- The sold strike is BEYOND the last 75-minute candle level almost always: that reading cannot separate anything.
- Skew on the expiry day is unstable (to 47 and 63 volatility points).
- Exposure by expiry could not be formed. Walls, net peak and flip exist from 5 Oct only.
- On the expiry day 8 of 13 gamma readings are LATE on each index.
