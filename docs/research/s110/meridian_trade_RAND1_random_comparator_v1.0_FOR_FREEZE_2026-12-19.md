<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_RAND1_random_comparator_v1.0_FOR_FREEZE_2026-12-19.md -->

# RAND-1: is ENTRY-1's result better than random choices of the same size? v1.0 FOR FREEZE

Engine lane, Sat 19 Dec 2026, 12:10 IST. **Not frozen until the operator writes "freeze". Not run.** Asked for by the operator at 12:07 IST. Exploratory: the same used weeks as ENTRY-1; it can show that a result is ordinary, it cannot prove an edge. It changes no ENTRY-1 rule.

## 1. Question

ENTRY-1 held 21 of 184 baseline positions and made +5,928 where the blind baseline lost 20,857. How much of that would any 21 positions have given?

## 2. Inputs (file only; nothing new is read from the database)

The registered ENTRY-1 classification (hashes in addendum 44; any other file is refused) and the baseline results already joined in addendum 45: per index 46 entries, a put spread and a call spread at each, every one managed alike (2 x stop, 13:30 expiry-day close), with each position's own margin by day.

## 3. Three separate comparisons, per index and for both together

| | What is random | What is held equal to MERIDIAN | It answers |
|---|---|---|---|
| **A. Random participation** | Which positions: any entry, any side | The number of positions (NIFTY 11, SENSEX 10) | Is the result just from trading less? |
| **B. Matched entries** | Which entries | At each sessions-left, the same number of call spreads and put spreads; never both sides of one entry | Did the read pick better entries, given the same shape of exposure? |
| **C. Side selection** | Which of MERIDIAN's own entries get the puts | The entries themselves and the number of calls and puts | Did the read pick the better side? |

- A and B: 20,000 random draws per index, seed 20261219, without replacement inside a draw. For both indices together, draw i of NIFTY is paired with draw i of SENSEX.
- C: every possible deal is counted, none sampled (165 for NIFTY, 45 for SENSEX; every pair for both together).

## 4. Measures

Rupees; sum of losses; largest fall from a peak (per index only); rupees per lakh of margin per day; positions stopped. For each, MERIDIAN's **place**: the per cent of random outcomes it strictly beat, with the random 5th percentile, median and 95th.

## 5. Reading lines (fixed now)

| Place | Reading |
|---|---|
| 95 or more | above random |
| 80 to under 95 | above most random draws |
| under 80 | not told apart from random |

These label the table. They are not a significance test: the draws treat positions as independent, and positions of one expiry week move together, so the true spread of random outcomes is wider than shown. Fifteen places are printed for each of three scopes; some will read high by chance.

## 6. Expectations, written before the run

1. **A, NIFTY, rupees:** place between 80 and 95. **A, SENSEX, rupees:** below 50 (MERIDIAN lost more per position there than the average position).
2. **A, sum of losses:** NIFTY above 50; SENSEX near 50.
3. **C, rupees:** NIFTY 75 or more; SENSEX below 50, because both SENSEX put spreads were stopped.
4. **B, rupees:** NIFTY above 50 but under 95; SENSEX below 50.
5. **Both indices, A, rupees:** between 60 and 90. No rupee measure for both indices reaches 95.

In plain words: the engine expects RAND-1 to say that on these weeks the read is above an average random choice on NIFTY, not on SENSEX, and not clearly apart from random overall.

## 7. What follows from it

Nothing is changed in ENTRY-1 whatever the result. A high place is not evidence of an edge on used weeks. A low place means the ENTRY-1 gain is not told apart from trading less, and that is recorded as the result.
