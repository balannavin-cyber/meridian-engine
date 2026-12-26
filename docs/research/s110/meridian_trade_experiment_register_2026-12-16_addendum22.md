<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-16_addendum22.md -->
# MERIDIAN TRADE experiment register: addendum 22

Engine lane, S110. Written Wed 16 Dec 2026, 13:02 IST. Records the one run of PIN-1 on window A.

## PIN-1 result: NOT SHOWN on both indices

Run on the production box, 16 Dec 2026: stage 0 at 12:57 IST, stage 1 at 13:01 IST, commit `9d55264` (PR #61), script `PIN1-v1`, file hash matched the frozen value. Output: `runtime/pin1/PIN1-S0-A.json`, `PIN1-S1-A.json`, and a log `~/pin1_stage1_20261216_0731.log` (UTC stamp). Tests passed on Local and the box before the run (10 of 10 cells, 14 of 14 planted defects).

**Contamination read (rule 13):** six ranges; none applies. Five are dated Sep to Dec 2026. The breadth range from 27 Mar 2026 names neither history table and concerns breadth fields.

**Stage 0, primary observation (expiry day 10:00).**

| | Valid | FIRM | NOT FIRM | F and quiet | F not quiet | N and quiet | N not quiet |
|---|---|---|---|---|---|---|---|
| NIFTY | 53 | 12 | 41 | 9 | 3 | 18 | 23 |
| SENSEX | 52 | 10 | 42 | 10 | 0 | 16 | 25 |

SENSEX: one expiry excluded (the 10:00 run carried a different front expiry), one with the benchmark unknown. Stated before stage 1 was run: the "FIRM and not quiet" cell is under 5 on both indices, so NOMINATED was out of reach whatever the outcomes showed.

**Stage 1, primary observation.** `D` is the move from 10:00 to 15:15 divided by the expected move.

| | Median D, FIRM | Median D, NOT FIRM | Share of pairs where FIRM moved less | One-sided p | Median largest excursion, FIRM / NOT FIRM | Result |
|---|---|---|---|---|---|---|
| NIFTY | 0.667 | 0.398 | 0.374 | 0.908 | 0.758 / 0.800 | **NOT SHOWN** |
| SENSEX | 0.328 | 0.694 | 0.590 | 0.192 | 1.002 / 1.001 | **NOT SHOWN** |

**Secondary observations (no result word).** Session before expiry at 10:00: NIFTY 0.618 against 0.704 (p 0.459), SENSEX 0.494 against 0.650 (p 0.236). Session before expiry at 15:15: NIFTY 0.713 against 0.449 (p 0.762), SENSEX 0.604 against 0.618 (p 0.439).

## Reading

- The hypothesis is not supported. On NIFTY the firm expiries moved more, not less; on SENSEX less, but not by enough to pass. The two indices point opposite ways.
- The path diagnostic shows no benefit either: the largest excursion is the same for FIRM and NOT FIRM on both indices.
- Movement toward the pin is negative in every group at every observation: the index ended farther from the frozen pin than it started. FIRM is not better at this on NIFTY and only slightly on SENSEX.
- Firm was close to a subset of quiet (9 of 12, 10 of 10), so the price-only benchmark could not be applied. This matches the expectation written into the frozen text.
- The engine's stated expectation was "not shown". The result agrees.
- Size: 12 and 10 firm expiries. NOT SHOWN means not shown; it does not prove there is no effect.

## What follows, under the frozen text (section 9)

- FIRM is **not** a qualified trading gate. Window B is not run; there is nothing to replicate.
- The one exploratory economic comparison the text allows is not recommended by the engine: the excursion figures give no sign that firmness bears on path risk. It stays available on the operator's ruling.

## A by-product, descriptive only, not a registered result

Under fairly priced options the median of `D` would be about 0.67. On NIFTY the larger group read 0.398; on SENSEX 0.694. That agrees in direction with PA-1a on a different period (NIFTY options priced more movement than followed; SENSEX about fair). It bears on premium compensation, not on the pin, and belongs with the carry test.
