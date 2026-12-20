# MERIDIAN TRADE experiment register — addendum 76 (Sun 20 Dec 2026, 19:56 IST, read from the clock)

**PM-1 stage 1, parts 1 and 2a: complete under the frozen clock. Coverage only; no outcome joined.**

Box on the merge of PR #92 (`752d34e`), started 19:30 IST, both exit 0, checks ALL YES. The operator ran the patch
after being told that running it was his yes to returning to the frozen rule (addendum 75).

## 1. Part 1 (`run_pm1_stage1a.py` v1.4) — reproduces addendum 72

Board readings usable NIFTY 264, SENSEX 299; LATE 0 / 0. Section 4 E unchanged (SENSEX late-put intervals: fell more
than NIFTY on 12, less on 14; NIFTY's: more on 6, less on 18). Registered evidence, superseding addendum 72's hashes:

- NIFTY `3def1d0ff0f7585ba710a7b5cad0b37dfc00e1b9b0fe480afffbe5c142e427ed`
- SENSEX `ec6965d345d7d4e2da7bbcb7dee901d5ff8236ae7ea88081ff911e89f2899d6f`

## 2. Part 2a (`run_pm1_stage1b.py` v1.2)

| | NIFTY | SENSEX |
|---|---|---|
| Distinct moments | 262 | 270 |
| OK | 241 | 212 |
| LATE | 21 | 16 |
| LEFT OUT (defect days) | 0 | 42 |
| Age of the reading: 0 / 5 / 10 / 15 min | 98 / 141 / 1 / 1 | 78 / 131 / 2 / 1 |
| V2 gamma sign POS / NEG | 180 / 61 | 128 / 84 |
| V2 against the earlier stored sign | agree 144 of 151 | agree 126 of 137 |
| Expected move, median % of index | 1.19 | 1.26 |
| Answer rule against the frozen entry rules | 46 of 46 | 46 of 46 |

Candidates before the premium test (PUT / CALL), by kind of moment:

| | P25 | P50 | P75 | GB | Z | EOS |
|---|---|---|---|---|---|---|
| NIFTY | 6 / 11 | 2 / 6 | 0 / 4 | 4 / 6 | 3 / 2 | 4 / 8 |
| SENSEX | 11 / 8 | 9 / 4 | 5 / 3 | 7 / 3 | 4 / 3 | 3 / 8 |

Most moments answer NO TRADE (no lean, contested, cannot read, not paid). On the expiry day 8 of 13 readings are LATE
on each index.

Registered evidence: NIFTY `dd1eff59ec91b7df58e465c99ed01848435152353a60a9c0b070a19a6ea824dc`,
SENSEX `c56f77a0bbe1ea3e2e5cbc4c2b1c03275a29361d4ab88cd67bc767f5105446fe`.

## 3. Still owed in stage 1

Part 2b: the freshly quoted spread and premium test at each moment, open interest and implied volatility at the wall,
skew, concentration, exposure by expiry. Expectations 2 and 4 of the stage 1 text are scored after it.
