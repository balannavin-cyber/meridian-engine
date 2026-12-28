<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_DIM1R_p9_recheck_v0.1_FOR_FREEZE_2026-12-28.md -->

# DIM-1R: does DIM-1's one lead, P9, stand against the engine's own two doubts? v0.1 FOR FREEZE

Engine lane, Mon 28 Dec 2026, 09:43 IST (clock read). Operator, 09:37 IST: "go". **Not frozen until the operator writes "freeze". Built and tested; not run.**

**Exploratory. It grades one reading that is already named, so it cannot find a new lead. It can leave P9 standing or weaken it.** The thirteen used weeks. It reads the four files DIM-1 read and nothing else. No database, no reserved day. It authorises no trade and changes no rule or result.

## 1. Why

DIM-1 (register addendum 125) found one lead among 66 readings: **P9, the index's place in its ten-session range, seen from the sold strike's side.** D was -29.0 on NIFTY and -25.8 on SENSEX; no deal of 1,000 matched it. The engine recorded two doubts with the result (addendum 125, section 5):

1. **The deal may flatter a slow reading.** P9 hardly moves inside a day and neighbouring days share nine of their ten sessions. DIM-1's deal moves single days.
2. **P9 may only be sorting put sales from call sales.** If the thirteen weeks trended, the index stood high in its range on most days, so put sales fall in P9's upper half and call sales in its lower. P9 would then say only "puts were stopped less than calls in this stretch".

DIM-1R asks both, and two plain questions of steadiness.

## 2. What is read

The same four files as DIM-1, by the same sha256 (`run_dim1.INPUTS`), and `run_dim1.py` itself by its registered sha256 `ebe5ef0b3f58ea24beacb4544bf67af3ef46422513d3ae3899516962d6a4f2ae`. The script refuses to run if any of them, or this text, is not the registered one.

P9, its join, its high-and-low split (inside the same sessions-left and the same half hour) and D are **DIM-1's own functions, called, not copied**. A check confirms that P9 alone reads as DIM-1 printed it: -29.0 and -25.8.

## 3. The four lines, fixed before the run

| Line | What is done | P9 holds the line if |
|---|---|---|
| **L1 Weeks dealt** | The deal moves **whole calendar weeks**, not single days. Inside the week dealt to it, a day takes the outcomes of the day with its own sessions-left on both indices; a day with no such partner is left out of that deal. One deal moves the same weeks on both indices. 1,000 deals, seed 20261228. Strength as in DIM-1: the smaller of the two D when they agree in sign | Alone: **at most 10 of 1,000** deals are as strong (DIM-1's own line) |
| **L2 Each side alone** | P9 is graded inside **put sales only** and inside **call sales only**, on each index: high and low are told apart among that side's own sales | **All four D are below zero, and each is 5 points or more** (DIM-1's size for a lead) |
| **L3 Thirds of the window** | Each index's days, in date order, are cut in three. D is formed in each third, with the labels of the whole window | **All six D are below zero** |
| **L4 A week left out** | Every calendar week is left out in turn. D is formed on the rest, with the labels of the whole window | **In every row D is below zero on both indices and the strength is 5 points or more** |

A D whose upper or lower half draws on fewer than 4 days is "not formed" and does not hold its line.

**Verdict.** "P9 STANDS on the four lines", or "P9 IS WEAKENED: fails ..." with the lines named. No line is moved after the run.

**Why these numbers.** L1 and the 5 points are DIM-1's own, so P9 is held to the standard it was found by. L3 and L4 ask for sign only (L4 also for size on the whole less one week) because a third of 46 days is about 15 days, too few to ask a size of. Four days a side is the least on which a share of days means anything; DIM-1's eight would rule out every third.

**Shown, not judged:** the week deal beside direction; how many days a deal leaves out; the share of put sales in P9's upper half on each index.

## 4. What this pass cannot say

1. **A week is a short block.** P9 looks back ten sessions, which is two weeks. Dealing weeks keeps the days of a week together but not two weeks together. Thirteen weeks are too few to deal in pairs.
2. It is still the same thirteen weeks. Passing all four lines does not make P9 a rule. Only other data does (the older year, registered separately).
3. Failing L2 would not show P9 is false. It would show that, in these weeks, P9 cannot be told apart from the side sold.

## 5. Expectations, written before the run

1. **L1 fails.** P9 stays stronger than most week deals, but more than 10 of 1,000 match it. The engine puts this at a little better than even.
2. **L2 holds.** All four are below zero and 5 points or more; the call side is the weaker on both indices. If P9 were only sorting the sides, the thirds in DIM-1 would not fall so evenly.
3. **L3 holds**, with SENSEX's late third the nearest to zero (DIM-1's late half there was -10.7).
4. **L4 holds.**
5. **Put sales are more than 60 % of P9's upper half on both indices**, which is the trend the second doubt describes.
6. **Verdict: weakened, on L1 alone.**

## 6. The run

`run_dim1r.py` (`DIM1R-v1`), `tests/test_dim1r.py`: 4 cells on five made-up worlds, each world made to fail one line for the reason that line names, and 24 planted faults. Files only; a few seconds of processor time; the full-size dry run on made-up data took about one second in the engine's sandbox under `ulimit -v 700000`. It prints the four lines, the verdict and four checks (P9 alone reads as DIM-1 printed it; D with no day moved equals D from the sales; every deal moves whole weeks and a day takes only a day of its own class; no label moves when every outcome is turned over). If a check fails the lines are not to be used.
