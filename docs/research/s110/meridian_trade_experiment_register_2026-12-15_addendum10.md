# MERIDIAN TRADE — Experiment register, addendum 10 (15 Dec 2026)

**Written:** 15 Dec 2026, 20:40 IST (engine lane, S110). Section 1 records a result. Section 3 is written before its read is run.

## 1. CO-1-D1 result (the by-cycle tabulation registered in addendum 9)

Run on the box 15 Dec 2026, 15:05 UTC, from the two CO-1 result files; output pasted by the operator. Rupees per lot after charges. 0.30-delta puts held (P0); call spreads of P2, each counted once. Exploratory; used weeks.

| Index | Cycles in which the index | Cycles | Puts | Calls |
|---|---|---|---|---|
| NIFTY | rose | 4 | +20,637 | −14,493 |
| NIFTY | fell | 6 | −36,744 | +3,473 |
| NIFTY | was flat | 2 | +10,554 | −9,737 |
| SENSEX | rose | 5 | +22,262 | −30,778 |
| SENSEX | fell | 6 | −74,040 | +13,416 |
| SENSEX | was flat | 1 | +331 | +1,426 |

| # | Stated before the read | Result |
|---|---|---|
| 1 | Puts lose over falling cycles and gain over rising ones | **Met**, both indices |
| 2 | Calls lose over rising cycles and gain, or lose much less, over falling ones | **Met**, both indices. In falling cycles 10 of 13 NIFTY and 9 of 10 SENSEX call spreads were harvested |
| 3 | Direction the same as the cycle before in at least 8 pairs on each index | **Not met.** NIFTY 4 of 8; SENSEX 6 of 9 |
| 4 | Puts entered after a rising cycle do better than puts entered after a falling one | **Met in total** (NIFTY +6,167 on 4 cycles against −13,020 on 6; SENSEX +1,219 on 5 against −30,144 on 6). I had written that this follows only if 3 holds; 3 did not hold on NIFTY. It rests on four to six cycles and is not leaned on |

**What this changes.**

- The engine's statement in addendum 9 that "the direction across weeks tended to carry on" is **withdrawn**. On NIFTY it was a coin toss.
- The first half stands as a description only: in these weeks the side decided the result. A description made afterwards is not a rule. The operator's objection of 20:35 IST ("this is in hindsight… how would we know indices would move 12–15 %?") is correct, and this read supports it: the previous week did not tell us.
- A correction to the engine's own wording: the rise was not spread over seven weeks. On NIFTY nearly all of it came in two cycles (+5.82 % and +6.13 %, expiries 3 and 9 Nov); SENSEX had one cycle of +7.07 %. Moves of that size are not forecast by anything we hold.
- Per campaign, from the CO-1 paired table: the overlay gained about 1,150 (NIFTY) and 1,600 (SENSEX) when the fall continued and cost about 2,850 when the market came back. It therefore needs the direction after the trigger to be right about 71 % and 64 % of the time. Direction is not known to that standard, so the overlay as a reaction cannot pay.

## 2. Where that leaves the question

What is known at the moment of entry: the premium, the maximum loss, and the size of move the premium implies. What is not known: the direction. MERIDIAN's positioning readings (gamma sign and strength, pin, walls, corridor) are by construction statements about the **size** of movement, not its direction. So far they have been used to place a one-sided position and then judged on direction.

## 3. PA-1a step 2: implied move at entry against the move that followed

This is the step carried forward from `claude/meridian_trade_PA1a_ratio_decomposition_result_2026-12-14.md` (its hypothesis (a): was the premium high against the movement that followed). It reads outcomes, which PA-1 did not.

| Field | Entry |
|---|---|
| Inputs | `runtime/x1_put_wall/PA1-NIFTY.jsonl`, `PA1-SENSEX.jsonl` (spot and implied one-standard-deviation move at each 10:00 entry run); the 5-minute spot path from `public.gamma_metrics`, read-only through `replay_situations.psql_json`, 24 Aug 2026 up to but not including the first reserved day of each index (`X1.WINDOW_END`). No reserved day is read. Only the `spot` column is used; it is not built from open interest, so the SENSEX 16–19 Nov open-interest fault does not touch it |
| Per entry | end move, deepest fall and highest rise from the entry run to 14:30 on expiry day, each divided by the implied move at entry; which side was reached at half an implied move (about where a 0.30-delta short strike sits) |
| Benchmarks | a fairly priced random path gives about: end move beyond one implied move 32 %; mean size 0.80; median 0.67; each side reached 62 %; both sides 24 %; neither 1 % |
| Status | exploratory; used weeks; up to four overlapping entries per cycle; 13 cycles per index |

**Three possible readings, and what each would mean, fixed before the read:**

| Reading | Sign | Consequence |
|---|---|---|
| (a) The market moved more than it was priced for in most weeks | end move beyond one implied move in clearly more than 32 % of entries, median well above 0.67 | The period was against sellers as a whole. No selling rule can be judged on it. A longer history comes first |
| (b) Ordinary weeks were about fairly priced and the damage was in a few extreme weeks | median near 0.67, mean above 0.80 | Selling is a fair bet less costs. Profit can only come from knowing when movement will be smaller than priced. The next test is whether MERIDIAN's readings at entry sort entries by size of move |
| (c) The market moved less than priced in most weeks and we still lost | share well below 32 %, median well below 0.67 | Our exits are too tight for ordinary movement. Structure comes first |

**The engine's belief before the read: (b).** No belief is held on how often both sides were reached.

Results are recorded whether or not they agree. Nothing is tuned on them.
