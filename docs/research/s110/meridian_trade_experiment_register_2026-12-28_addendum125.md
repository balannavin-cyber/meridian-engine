<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-28_addendum125.md -->

# MERIDIAN TRADE experiment register, addendum 125 (Mon 28 Dec 2026, 08:28 IST). DIM-1: the result

Registered in addendum 123; limits recorded before the run in addendum 124. Operator: "Freeze. Run it now, with some checks and safegaurds" (28 Dec, 08:24 IST). **EXPLORATORY. A search for leads, not a test of a rule. It authorises no trade and changes no rule.**

## 1. The run

| Item | Value |
|---|---|
| Box commit | `608a53e` (PR #171) |
| Started, finished (box clock) | 02:54:49 UTC, 02:55:33 UTC, Mon 28 Dec 2026 (08:24:49 to 08:25:33 IST) |
| Guard | `ulimit -v 700000`, `nice -n 19`, `ionice -c 3`, `timeout 600`; free memory 2,254 MB before, 2,237 MB after |
| Exit code | 0 |
| Output | 621 lines; `docs/research/s110/DIM1_output_2026-12-28.txt` is the operator's pasted copy, line ends made plain. The run is from a fixed seed, so it can be reproduced |
| The five checks | all pass |
| Sales | NIFTY 6,344 on 46 days, 33.4 % stopped. SENSEX 6,325 on 46 days, 37.0 % stopped; 828 SENSEX sales had their table readings set aside (defect or frozen-open-interest days) |

## 2. The result

**One reading leads, the same one in both passes: P9, the index's place in its ten-session range.** No gamma, open-interest, Board, volatility, futures or breadth reading is a lead.

| P9 | Lower half (index on the strike's side of the range) | Upper half (far side) | D | Deals as strong |
|---|---|---|---|---|
| NIFTY, alone | 48 % stopped | 19 % | -29.0 (halves -30.0, -28.0) | 0 of 1,000 |
| SENSEX, alone | 50 % | 24 % | -25.8 (halves -41.0, -10.7) | |
| NIFTY, beside direction | 46 % | 20 % | -26.3 (halves -25.7, -31.8) | 0 of 1,000 |
| SENSEX, beside direction | 53 % | 23 % | -30.0 (halves -42.4, -20.4) | |

Thirds, alone: NIFTY 53 / 33 / 14, SENSEX 56 / 33 / 23.

| Verdict | Alone (66) | Beside direction (65) |
|---|---|---|
| LEAD | 1 | 1 |
| matched by chance | 37 | 31 |
| the two indices disagree | 27 | 30 |
| not the same sign in both halves | 1 (P1) | 2 (P1, F1) |
| too few days | 0 | 1 (B7) |

**Against chance, the count.** Alone: 1 lead; a deal gives a median of 0 and a 95th of 3; 364 of 1,000 deals give one or more. Beside direction: 1 lead; median 0, 95th 2; 355 of 1,000. **So the number of leads is what chance gives.** What stands out is P9's own size: no deal of 1,000 matched it, in either pass.

## 3. The eight expectations, scored as written

| # | Expectation | Result | Score |
|---|---|---|---|
| 1 | E1 is a lead, D under -10 on both; E2, E3 or P2 lead too | E1 D -21.0 and -15.6, but 47 of 1,000 deals as strong: not a lead. E2, E3, P2: the indices disagree | **Wrong** |
| 2 | E5 above zero on both and a lead | +12.4 and +3.2; strength 3.2, 286 of 1,000: not a lead | **Wrong** (sign right) |
| 3 | V8 a lead alone, not beside direction | Alone 87 of 1,000: not a lead. Beside: not a lead | **Wrong** on the first part |
| 4 | No Board reading leads in either pass | None does | **Right** |
| 5 | G1 is not a lead | Alone 81 of 1,000; beside 40 of 1,000 | **Right** |
| 6 | F5 to F8 disagree or are matched by chance | All four, both passes | **Right** |
| 7 | Alone: more leads than the deals' 95th. Beside: no more than the 95th, at most two | Alone 1 against a 95th of 3. Beside 1 against 2 | **Wrong** alone, **right** beside |
| 8 | One chance in three of a volatility or open-interest lead beside direction | None | Did not happen |

The engine expected the day's own direction to lead and it did not clear chance. The reading that led, P9, was not named in any expectation.

## 4. Not leads, and left as not leads

No line is loosened. These came nearest and each failed a rule fixed before the run:

- **P1** (room to the sold strike): 7 and 2 of 1,000 deals, but on NIFTY the later half reads +0.6 and +0.8. Not the same sign in both halves.
- **F1** (last session's fresh futures positions): strength 36.7 beside direction, 10 of 1,000, on 12 days a state; NIFTY's halves read -85.2 and +11.8. Not the same sign in both halves.
- **E1, P7, B10, V7, B6**: 23 to 48 of 1,000 deals as strong. Matched by chance by the rule (at most 10).
- **R1 and R2** print the same figures alone: the breadth score and net advances are one reading here, not two.
- **V8 and R1** have D above zero on both indices: stopped more when the day's VIX and breadth were with the side. That is the opposite of what the engine expected. Neither is beyond chance.

## 5. How P9 may be read, and how it may not

1. **What it says.** In these weeks a put spread sold with the index in the upper part of its last ten sessions' range, or a call spread sold with it in the lower part, was stopped about one time in five. Sold the other way round, about one time in two. It says this beside the first 45 minutes' direction as well as alone.
2. **It is a price reading.** It needs the index only. Nothing MERIDIAN computes from the chain, the Board or futures passed the same test.
3. **It moves slowly.** The place in a ten-session range hardly changes inside a day, and nine of the ten sessions are shared with the next day. The evidence is about 46 days an index, fewer if neighbouring days are counted as one. The deal moves whole days but does not keep runs of like days together, so it may flatter a reading of this kind.
4. **It may be one stretch of market.** If the thirteen weeks trended, P9 partly sorts put sales from call sales. A market that ranges could turn it over.
5. **Gamma, as fixed in addendum 124.** That G1, G2, G5, G6 and G8 do not lead is not evidence that gamma's sign carries no warning.
6. **One cut, at the sale.** High against low, at entry. Readings that matter at their extremes, or after entry, were not asked (definition, section 8).

## 6. What follows

- P9 earns a column in the CTX-1 matrix **as a lead to be tested**, not as a rule.
- The test on other data is registered separately before it runs. It must keep runs of days together when it deals.
- DIM-2 (banded gamma sign, net on our own forward, per-strike readings) stands as planned.
