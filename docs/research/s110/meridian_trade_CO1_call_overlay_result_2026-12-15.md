# MERIDIAN TRADE — CO-1 result: a call spread sold against a losing put spread

**Written:** 15 Dec 2026, 20:07 IST (engine lane, S110). **Status:** exploratory. Every week here has been used before; nothing in this note is a validation, and nothing in it authorises a trade.

**Frozen text:** `claude/meridian_trade_CO1_call_overlay_experiment_v1.1_FOR_FREEZE_2026-12-15.md` (rule `OVERLAY-1`). **Registered:** register addenda 6 and 7 (the build readings and the two gaps, written before the run).

## 1. What was run

| Item | Value |
|---|---|
| Code | `197154a` (PR #56), runner `CO1-v1`; box tests `CO1 CAMPAIGN PASS (19/19; 15/15)`, `CO1 RUNNER PASS (7/7; 8/8)` |
| NIFTY | 13 cycles, 69 positions (23 wall, 46 delta 0.30), peak memory 78 MB |
| SENSEX | 13 cycles, 71 positions (25 wall, 46 delta 0.30), peak memory 112 MB |
| Dates | 26 Aug–26 Nov 2026. No Q1-R reserved day. Quotes only; no open interest read from the chain |
| Files | `runtime/x1_put_wall/CO1-NIFTY.jsonl`, `CO1-SENSEX.jsonl`; logs `/tmp/co1_nifty.log`, `/tmp/co1_sensex.log` |
| Run | started 19:01 IST, both indices complete by 20:06 IST |

**Check on real data:** P0 equals PA-1b's hold result exactly in all four rows (33,623; 2,863; 3,621; −48,994).

All figures: rupees per lot after charges, one tick. Policies: P0 hold; P1 close the puts; P2 keep the puts and sell a call spread; P3 close the puts and sell a call spread. Primary trigger: the put spread costs 1.5 × its credit on two consecutive cycles.

## 2. Full cohort, primary trigger

| Index | Method | n | P0 | P1 | P2 | P3 |
|---|---|---|---|---|---|---|
| NIFTY | wall | 23 | +33,623 | +13,148 | +9,003 | −8,179 |
| NIFTY | delta 0.30 | 46 | +2,863 | −14,467 | −19,197 | −33,234 |
| SENSEX | wall | 25 | +3,621 | −11,163 | −31,300 | −47,295 |
| SENSEX | delta 0.30 | 46 | −48,994 | −54,837 | −72,375 | −79,428 |

The order is P0 > P1 > P2 > P3 in all four rows. The 10 % floor refused nothing, so the floor-off table is identical.

Worst single position:

| Index | Method | P0 | P1 | P2 | P3 |
|---|---|---|---|---|---|
| NIFTY | wall | −5,038 | −2,935 | −6,052 | −8,729 |
| NIFTY | delta 0.30 | −4,481 | −4,481 | −5,730 | −9,514 |
| SENSEX | wall | −5,714 | −2,702 | −13,127 | −12,818 |
| SENSEX | delta 0.30 | −7,650 | −4,317 | −15,349 | −14,098 |

Return on the December margin snapshot, per position (margin is a December 2026 snapshot applied to earlier months; rough, not measured): P0 +2.96 %, +0.13 %, +0.30 %, −2.20 %; P1 +1.16 %, −0.64 %, −0.92 %, −2.46 %; P3 −0.72 %, −1.46 %, −3.91 %, −3.56 %; **P2 NOT MEASURED** (it holds both sides).

## 3. Counts, primary trigger

| Index | Method | Positions | Stopped first | Trigger-qualified | First call taken | Refused | Second call |
|---|---|---|---|---|---|---|---|
| NIFTY | wall | 23 | 0 | 10 | 10 | 0 | 1 |
| NIFTY | delta 0.30 | 46 | 0 | 26 | 25 | 1 (expiry day) | 1 |
| SENSEX | wall | 25 | 0 | 16 | 14 | 2 (expiry day) | 1 |
| SENSEX | delta 0.30 | 46 | 2 | 27 | 24 | 3 (2 expiry day, 1 no usable quote) | 1 |

No crossed strikes under the primary trigger.

## 4. Paired differences on the trigger-qualified opportunities

| Index | Method | n | P2 − P0 | P3 − P1 | P2 − P3 | P1 − P0 |
|---|---|---|---|---|---|---|
| NIFTY | wall | 10 | −24,620 | −21,327 | +17,182 | −20,476 |
| NIFTY | delta 0.30 | 26 | −22,060 | −18,767 | +14,037 | −17,330 |
| SENSEX | wall | 16 | −34,921 | −36,132 | +15,996 | −14,785 |
| SENSEX | delta 0.30 | 27 | −23,380 | −24,591 | +7,054 | −5,843 |

P2 − P0 by path (from the action cycle to expiry-day 14:30, half an expected move):

| Index | Method | A, continued down | B, rebound | C, between |
|---|---|---|---|---|
| NIFTY | wall | none | −19,361 (5) | −5,259 (5) |
| NIFTY | delta 0.30 | +8,043 (7) | −25,901 (9) | −4,203 (10) |
| SENSEX | wall | +2,303 (3) | −35,461 (11) | −1,763 (2) |
| SENSEX | delta 0.30 | +12,818 (8) | −34,157 (12) | −2,042 (7) |

**Paths after the trigger, all four rows together: A 18, B 37, C 24, of 79.** A rebound was the most common path.

P1 − P0 by path: A +7,482 (7), +7,348 (3), +19,035 (8); B −12,861, −15,055, −20,909, −28,518; C −7,615, −9,758, −1,223, +3,639.

## 5. The four measures stated before the run

| # | Expectation | Result |
|---|---|---|
| 1 | Among positions that end in the put risk exit under P0, the overlay is placed before the stop in fewer than half | **Not met.** NIFTY 20 of 24; SENSEX 21 of 37 |
| 2 | P1 beats P2 in total in at least 3 of 4 rows | **Met.** 4 of 4 |
| 3 | At least a quarter of first call spreads lose | **Met.** NIFTY 16 of 35; SENSEX 21 of 38 |
| 4 | The 10 % floor refuses fewer than 10 % of call entries | **Met.** 0 of 35; 0 of 38 |

## 6. Sensitivity trigger (spot at or below the short put strike)

Fewer opportunities (NIFTY 5 and 16; SENSEX 7 and 16). Same direction on NIFTY and on SENSEX wall. On SENSEX delta 0.30 it differs: P1 −32,560 and P3 −26,893 are better than P0 −48,994, and P2 − P0 on the qualified is +5,668. Reported as sensitivity; it does not decide anything.

## 7. Reading

1. **With this mechanical trigger, selling a call spread against a losing put spread made results worse in all four rows,** both against holding and against simply closing the puts.
2. **The reason is the path.** After the put spread reached 1.5 × its credit, the market rebounded by half an expected move or more in 37 of 79 cases and continued down in 18. The trigger tends to fire near a low, and the call spread is then sold into the rebound.
3. **When the fall did continue, the overlay helped every time it was tried on the delta method** (7 of 7 on NIFTY, 7 of 8 on SENSEX). So the idea works on the path it was designed for; the trigger does not select that path.
4. **Simply exiting at 1.5 × was also worse than holding** to the stop or the planned close, for the same reason: many triggered positions recovered.
5. **The overlay raised the worst single loss,** most on SENSEX (−13,127 and −15,349 against −5,714 and −7,650).
6. **The 0.30-delta call always offered more than 10 % of its maximum loss,** as PA-1a implied.

## 8. To check before any conclusion is leaned on

- **Call stops that lost far more than the stop level.** The call stop is at twice its credit, which should cost about one credit. The SENSEX entries of 4 Nov (action 4 Nov 11:10, expiry 5 Nov) lost about 12,000 on the call spread, close to its maximum loss, and the NIFTY entries of 4 Nov lost about 7,600. Either the market jumped through the stop between two cycles (an overnight gap on expiry morning), or the call legs had no usable quote for a stretch so the stop could not be acted on. The files hold the answer; a read of the call exits is owed. One SENSEX event accounts for about a third of the SENSEX wall P2 − P0 figure.
- **Overlap.** Up to four entries share an expiry, and the wall and delta methods often hold the same strikes. Several path-B rows are the same market event counted twice. These are 13 weeks per index.
- **The path label is known only afterwards.** Whether the readings recorded at the action cycle (V2 gamma sign, volatility change, sessions left, the size of the fall) separate path A from path B is the next question, and it is descriptive on these weeks.

## 9. Gaps in this run (stated before it, register addendum 7)

Corridor and futures readings were not read. The market state was recorded at the action cycle only. SENSEX readings built on open interest are quarantined; the derived tables for 16–19 Nov are not yet rebuilt.

## 10. What is not claimed

No policy is adopted or rejected for trading. The overlay with **this** trigger is not supported on these weeks. Nothing here says a call overlay cannot help under a trigger that identifies a continuing fall.
