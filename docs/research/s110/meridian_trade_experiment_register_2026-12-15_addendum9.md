# MERIDIAN TRADE — Experiment register, addendum 9 (15 Dec 2026)

**Written:** 15 Dec 2026, 20:31 IST (engine lane, S110), before the read below is run. Adds to addendum 8.

## 1. A correction to the CO-1 result note

Reading 2 of `claude/meridian_trade_CO1_call_overlay_result_2026-12-15.md` says "the trigger tends to fire near a low". That was over-read. The X1 result records that the index rose from about 22,600 to 25,300 (NIFTY) and 72,300 to 83,100 (SENSEX) between the 13 Oct and late-November weeks, after falling through September. In a market that rises that far, most points are followed by a higher level whether or not a trigger fired there. "Rebound was the most common path" is therefore not yet evidence about the trigger. It may be the drift of the sample.

## 2. The engine's working explanation (a hypothesis, stated before the read)

One statement is offered for the five results so far (X1, X3, X4, PA-1b, CO-1):

> Over these 13 weeks the result of a short spread was decided first by whether it stood on the side the index was moving away from during that week. Every rule that reacted to a move inside the week (harvest at half, wall-drop exit, warning-sign exit, exit at 1.5 ×, call overlay) cost money, because moves inside the week were often undone while the direction across weeks tended to carry on.

Supporting arithmetic, known without data: for a fairly priced spread, a harvest at half the credit and a stop at twice the credit is reached harvest-first two times in three, and the expected result is zero before costs. No exit or overlay rule that depends only on the option's own price can add expected profit; it reshapes the result and adds orders. Profit has to come from information about side or about the size of the move.

## 3. CO-1-D1: a by-cycle tabulation of the CO-1 result files

| Field | Entry |
|---|---|
| What | One read of `runtime/x1_put_wall/CO1-NIFTY.jsonl` and `CO1-SENSEX.jsonl` on the box. No database read, no new replay, no reserved day |
| Per weekly cycle | the 0.30-delta puts held (P0): count, winners, risk exits, rupees; the call spreads of P2 (primary trigger, floor on), each counted once; paths A/B/C; the index move during the cycle |
| Index move | change in the 0.30-delta short put strike of the first entry of one cycle to the first entry of the next. This is a stand-in for the index level, good to about a third of a per cent. A move smaller than 0.3 % either way is called flat. The last cycle has no move |
| Status | exploratory; used weeks; 13 cycles per index, and the two indices move together |

**Stated before the read:**

1. **Puts by side.** The held 0.30-delta puts lose in total over the cycles in which the index fell and gain over those in which it rose, on both indices. (Close to mechanical; a failure would mean the files are not what I think they are.)
2. **Calls by side.** The call spreads lose in total over rising cycles and gain, or lose much less per cycle, over falling cycles. If they lose about as much in falling cycles, the problem is the call rule itself (its timing and its harvest-and-stop shape), not the side, and the explanation in section 2 is wrong about calls.
3. **Direction carried from one cycle to the next.** Among pairs of consecutive cycles that are both not flat, the direction is the same in at least 8 of at most 12 on each index. I do not know the answer. If it is near half, "the direction across weeks tended to carry on" has no support in this sample, and a rule that picks the side from the previous week has no basis here.
4. **The simplest price-only side rule.** Puts entered after a rising cycle do better in total than puts entered after a falling cycle, on both indices. This follows only if 3 holds.

Results are recorded whether or not they agree. Nothing is tuned on them.
