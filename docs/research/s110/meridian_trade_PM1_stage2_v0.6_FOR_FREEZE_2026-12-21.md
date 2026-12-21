<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PM1_stage2_v0.6_FOR_FREEZE_2026-12-21.md -->

# PM-1 stage 2: the comparison. v0.6 FOR FREEZE

Engine lane, Mon 21 Dec 2026, 07:13 IST (read from the clock). Replaces draft v0.5. **Not frozen until the operator writes "freeze". No code written, no outcome joined to any reading.** Stage 1 is complete (register addendum 80).

**Changes from draft v0.5:** the list of readings is now closed (section 3); pair (i) uses the previous day's candle level (operator, 21 Dec 07:11 IST: "yes"); pair (iii) is worded exactly; EOS is split by sessions left; a chance reference is added (section 6); expectations are written (section 8).

Exploratory, used weeks. It reads no database: only the six registered stage 1 files (addendum 80) and stage 0's outcomes rebuilt from the stored paths by the stage 0 code. It tests no exit rule and authorises none. The 2 x stop, ENTRY-1, Q1-R and every control are untouched.

## 1. The question

At an observation of an open position, does any reading known at that moment separate the observations after which holding turned out badly from the rest?

## 2. Observations and outcomes

Every stage 0 observation of the 184 baseline positions, NIFTY and SENSEX apart, never pooled. Point types: P25, P50, P75, GB, Z, XD, and EOS split by sessions left at that close (EOS-3, EOS-2, EOS-1), so a position appears at most once in any comparison. An EOS with no fresh quote has no outcome and is left out, counted.

Two outcomes, both always reported:

- **MW share:** the share of observations classed MUCH WORSE by stage 0 (holding on cost 25 points of credit or more).
- **Mean IHV:** the mean incremental holding value, in points of credit.

## 3. The readings (closed list; nothing else is examined)

A reading has two states, A and B. Observations where it has neither are left out of that reading and counted. A number is cut at that index's median for that point type; at the median counts as B.

**Position economics (question 1), from the paths and part 2a's expected move:**

| ID | Reading | A / B |
|---|---|---|
| E1 | Value as a share of the credit | above median / at or below |
| E2 | Change in that share over the preceding 30 minutes | rose / fell or flat |
| E3 | Premium still to be earned over room to the stop | above median / at or below |
| E4 | Index's distance to the sold strike, in expected moves | above median / at or below |
| E5 | A night lies ahead before the exit can come | yes / no |

**Board and market (question 2). "With" means in the position's favour: up for a put spread, down for a call spread.**

| ID | Reading | Source | A / B |
|---|---|---|---|
| R1 | Net gamma sign, V2 | 2a | POS / NEG |
| R2 | Net gamma over gross, V2 | 2a | above median / at or below |
| R3 | Top strike's share of gross gamma, V2 | 2b | above median / at or below |
| R4 | Wall cover of the sold strike | 1 | COVERED / UNCOVERED (AT and WALL_PASSED counted apart) |
| R5 | Position-side wall since entry | 1 | TOWARD spot / SAME or AWAY |
| R6 | Corridor position | 1 | middle / edge or outside |
| R7 | Flip distance, with the position | 1 | spot on the position's safe side of the flip / not |
| R8 | Open interest at the position-side wall since entry | 2b | UP / DOWN |
| R9 | Volatility at the position-side wall since entry | 2b | UP / DOWN |
| R10 | Skew at the sold strike (not on XD) | 2b | above median / at or below |
| R11 | Skew since entry (not on XD) | 2b | rose / fell or flat |
| R12 | Implied against realised | 2a | ABOVE / BELOW |
| R13 | VIX against the previous close | 2a | LOWER / HIGHER |
| R14 | Price against the previous close | 2a | with / against |
| R15 | Five-session return | 2a | with / against |
| R16 | Breadth regime | 2a | with / against (NEUTRAL apart) |
| R17 | Futures, four cases | 2a | with (LONG_BUILD, SHORT_COVER for a put spread; the reverse for a call spread) / against |
| R18 | Basis change | 2a | with (RISING for a put spread) / against |
| R19 | The entry rules' final answer | 2b | SAME SIDE / OTHER SIDE or NO TRADE |
| R20 | The entry rules' final answer | 2b | OTHER SIDE / SAME SIDE or NO TRADE |
| C1 | First 45 minutes of the day | 1 | SUPPORTS / AGAINST |
| C2 | First 45 minutes against the position, strong (body 75 % or more) | 1 | yes / no |
| C3 | Last completed 75-minute candle is a wick candle | 1 | yes / no |
| C4 | Sold strike against the previous day's candle level | 1 | BEYOND / INSIDE |
| C5 | Previous day's candle level traded through | 1 | yes / no |
| C6 | Candle level and position-side wall | 1 | TOGETHER / APART |

R7's "safe side": above the flip for a put spread, below it for a call spread. Not used: the sold strike against the last 75-minute level (97 % one state); exposure by expiry (not formed); skew on the expiry day (unstable).

## 4. The four questions

1. **Economics alone:** E1 to E5.
2. **Board and market alone:** R1 to R20, C1 to C6.
3. **What a reading adds once the economics are known.** Observations are split at that index's median of E4 for the point type. A reading of question 2 "adds" only if it earns the lead threshold inside **both** halves in the same direction. Reported as "separates within both halves of a pre-set split", never as independent confirmation.
4. **Three pairs, two-by-two, both outcomes:** (i) R4 x C4; (ii) the entry's lean x the first 45 minutes of the entry day (AGREE / OPPOSE), one row a position, at each point type; (iii) R4 x C6. A pair "adds" only if its both-A cell earns a lead against the rest **and** neither reading earns it alone.

## 5. Labels

Each with its observations, distinct positions and distinct expiry weeks.

| Label | Meaning |
|---|---|
| **Lead, both indices** | A and B differ by 20 points or more in MW share, or by 25 points of credit or more in mean IHV; 8 or more distinct positions in each state; the same direction in NIFTY and SENSEX; still so with any one expiry week left out |
| **Lead, one index** | the same in one index; the other "no lead" or "insufficient" |
| **Insufficient** | fewer than 8 distinct positions in a state |
| **No lead** | otherwise |

Beside every lead, each position counted once: had every position in the adverse state been closed at that observation, the losses avoided, the profit given up, and the net, in rupees.

## 6. The chance reference

There are 31 readings, 9 point types and two indices. Some cells will cross the line by chance. So the whole of questions 1 and 2 is run again 200 times with the outcomes shuffled among the observations of the same index and point type (fixed seed 20261221), and the count of "lead, both indices" labels is reported beside the median and the 95th-percentile count of the shuffles. A real count at or below the shuffles' 95th percentile is reported as **"no more than chance"**, whatever the individual labels say.

## 7. What a lead is

A reason to test forward on weeks not yet used. It is not a finding and not a rule.

## 8. Expectations, written before any outcome is joined

1. The count of both-index leads is small (five or fewer of 279 cells) and I do not know whether it will exceed the shuffles' 95th percentile.
2. E4 (distance in expected moves) earns a lead in at least one index at EOS-1, the night before expiry.
3. R4: UNCOVERED has the higher MW share in both indices at P50, whether or not it reaches the threshold.
4. R19: SAME SIDE has the lower MW share in both indices at P25 and P50, whether or not it reaches the threshold.
5. No candle reading (C1 to C6) earns a both-index lead.

## 9. Limits

Thirteen used weeks; 92 positions an index. Walls and flip from 5 Oct only, so R4 to R9 and C6 rest on about half the observations. Observations of one position at different point types are not independent. The entry rules were written for 09:50. Stage 0's outcomes are known only in hindsight.
