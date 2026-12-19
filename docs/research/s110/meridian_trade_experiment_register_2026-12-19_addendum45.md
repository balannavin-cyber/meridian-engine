<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum45.md -->

# MERIDIAN TRADE experiment register, addendum 45: ENTRY-1 result

Engine lane, Sat 19 Dec 2026, written 11:55 IST. **EXPLORATORY: used weeks, outcomes known in outline before the rules were written; 21 positions.** Recorded whether favourable or not. No rule, threshold or indicator is changed after this. No live trade is authorised.

## 1. Procedure

Join run on the box about 11:55 IST on `5bc5bc0` (PR #78); box tests: classification 7 of 7 cells and 10 of 10 planted defects, join 5 of 5 and 7 of 7. Both classification files matched their registered hashes (addendum 44). Check: puts at every entry and calls at every entry equal the S2a totals of addendum 33 to the rupee on both indices (1,854 / 25,781; -46,670 / -1,823). Exit 0. Every position: 0.30 delta, 1 % wide, one lot, 2 x stop, 13:30 expiry-day close, after costs.

## 2. The whole policy (a flat entry is zero)

| Policy | Positions | Rupees | Wins | Stopped | Sum of losses | Worst week | Largest fall | Per lakh-day |
|---|---|---|---|---|---|---|---|---|
| **Both indices: MERIDIAN** | 21 | **+5,928** | 12 | 9 | -24,415 | -4,513 | 8,926 | +207 |
| Both sides blind | 184 | -20,857 | 103 | 77 | -274,822 | -14,847 | 43,954 | -78 |
| Calls at every entry | 92 | +23,958 | 59 | 33 | -117,573 | -19,655 | 58,694 | +176 |
| Puts at every entry | 92 | -44,815 | 44 | 44 | -157,248 | -14,298 | 105,881 | -339 |
| **NIFTY: MERIDIAN** | 11 | **+14,653** | 8 | 3 | -7,105 | -4,513 | 4,513 | +826 |
| Both sides blind | 92 | +27,635 | 57 | 33 | -110,314 | -4,320 | 18,030 | +206 |
| Calls at every entry | 46 | +25,781 | 32 | 14 | -49,138 | -14,654 | 27,133 | +368 |
| Puts at every entry | 46 | +1,854 | 25 | 19 | -61,176 | -13,310 | 45,672 | +29 |
| **SENSEX: MERIDIAN** | 10 | **-8,725** | 4 | 6 | -17,310 | -3,601 | 10,369 | -799 |
| Both sides blind | 92 | -48,492 | 46 | 44 | -164,508 | -14,847 | 58,099 | -362 |
| Calls at every entry | 46 | -1,823 | 27 | 19 | -68,436 | -19,655 | 34,074 | -28 |
| Puts at every entry | 46 | -46,670 | 19 | 25 | -96,072 | -14,298 | 69,793 | -688 |

## 3. Choosing the side (only the entries taken)

| | MERIDIAN | Both sides | Calls | Puts |
|---|---|---|---|---|
| Both indices, 21 entries | +5,928 | -13,218 | +3,630 | -16,848 |
| NIFTY, 11 | +14,653 | +11,639 | +10,692 | +947 |
| SENSEX, 10 | -8,725 | -24,857 | -7,062 | -17,795 |

## 4. Staying out (what both sides blind made on the entries left flat)

| Reason | NIFTY | SENSEX |
|---|---|---|
| Cannot read | none | +3,287 (14 positions) |
| Not paid | +1,509 (14) | -894 (2) |
| Contested | -1,363 (28) | -9,384 (34) |
| No lean | **+18,620** (24) | **-13,716** (18) |
| Premium thin | -2,771 (4) | -2,928 (4) |
| All flats | +15,995 | -23,635 |

Lean-aligned side of the entries the rules then dropped: overturned or contested with a lean, NIFTY -3,040 (1), SENSEX -8,029 (4); not paid, NIFTY -1,010 (2); **premium thin, NIFTY +4,410 (2), SENSEX +5,096 (2): four of four won.**

## 5. The positions taken, apart

| | NIFTY | SENSEX |
|---|---|---|
| Call spreads | 8: +10,319, 2 stopped | 8: -1,939, 4 stopped |
| Put spreads | 3: +4,334, 1 stopped | 2: -6,786, 2 stopped |
| Premium RICH | 6: +15,791, 0 stopped | 3: -9,730, 3 stopped |
| Premium UNTESTED | 5: -1,137, 3 stopped | 7: +1,005, 3 stopped |
| Negative gamma | 3: +7,878, 0 stopped | 2: -1,609, 1 stopped |
| One session left at entry | 3: -2,413 | 5: -10,164 |

By month, MERIDIAN: NIFTY Aug -4,513, Sep +3,375, Oct +9,051, Nov +6,739. SENSEX Aug +2,235, Sep -1,230, Oct -2,944, Nov -6,786. Weeks down: NIFTY 1 of 8, SENSEX 5 of 6.

## 6. Against the expectations of addendum 44

1. "MERIDIAN makes more than both sides blind on each index": **held on SENSEX, not held on NIFTY** (+14,653 against +27,635).
2. "On NIFTY it does not beat calls at every entry in rupees; per lakh-day can favour it": **held** (+14,653 against +25,781; +826 against +368).
3. "The four NIFTY call spreads of October are where a loss is most likely": **not held**; October made +9,051.
4. "The flat entries lose on SENSEX": **held** (-23,635). On NIFTY they made +15,995, so staying out cost money there.

## 7. What it does and does not show

- The rules kept every put spread out of September and cut the damage: sum of losses -24,415 against -274,822, largest fall 8,926 against 43,954, worst week -4,513 against -14,847.
- On the same entries, the chosen side beat both blind sides in total, and beat calls-only on NIFTY but not on SENSEX.
- **The stop rate did not improve overall:** 9 of 21 (43 %) against 77 of 184 (42 %). NIFTY 3 of 11; SENSEX 6 of 10.
- **SENSEX lost under every policy,** and per lakh of margin MERIDIAN did worse there than blind (-799 against -362). The smaller SENSEX loss is from trading less, not from choosing better.
- "No lean" entries made +18,620 on NIFTY and lost -13,716 on SENSEX on both sides. The range-bound case is untested, not shown to be bad.
- The premium test shows nothing consistent: RICH was 6 of 6 on NIFTY and 0 of 3 on SENSEX, and the four entries it dropped all won.
- 21 positions in 14 index-weeks. None of the above is established; it is a reason to run the frozen rules forward, not evidence of an edge.
