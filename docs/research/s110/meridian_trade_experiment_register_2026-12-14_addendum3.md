# MERIDIAN TRADE — experiment register, addendum 3 (PA-1a: what explains the premium ratio)

**Written:** Mon 14 Dec 2026, 08:12 IST (engine lane, S110). Follows addendum 2. Registered before its first run.
**Asked by:** the operator, 14 Dec 08:12 IST ("We should study both. What the conditions were when 4 and when 49. what can we learn. Can we build on these?"), with the consultant's note of the same hour (study both extremes; all wall observations; Premium Opportunity Map v0.1; bounded; no new framework).

## PA-1a, step 1: decomposition from the PA-1 result files (no database read)

| Field | Entry |
|---|---|
| Question | How much of the spread in credit ÷ maximum loss (3.7 % to 48.6 % for the wall method) is explained by where the short strike sits, and how much is left for the market state to explain? |
| Input | `runtime/x1_put_wall/PA1-NIFTY.jsonl`, `PA1-SENSEX.jsonl` only. Unreserved days. No new query, no outcome |
| Output | Every wall-method entry with day, sessions left, spot, wall, short strike, own delta, distance in per cent and in expected moves, ratio, and the same entry's DELTA-0.30 ratio. Then, over every priced method and entry: the ratio grouped by own-delta band |
| Why this first | A fixed-width spread's credit share is mostly a function of how far the short strike is in expected moves (its delta). If that explains the wall's 4-to-49 range, the range is geometry, not a property of the market state. What the market state could explain is the remainder: how much the ratio varies **at the same delta** |

**Stated before the run:**
1. Across wall entries, the ratio rises with the short strike's own delta: rank correlation above 0.8 on each index.
2. The highest wall ratio (48.6 %) has an own delta of 0.40 or more; the lowest (3.7 %) has 0.10 or less.
3. Within an own-delta band of 0.05, the ratio's range is under a third of its range across all entries.

Each is reported as met or not met.

## PA-1a, step 2 (not yet built): the state at each entry point

The read sheet of Strategy Architecture v1.4 section 3, reconstructed as known at each PA-1 decision run, joined to the ladder: V2 net gamma sign and dominance; wall, stability, OI at the wall; pin; ATM IV against 5-session realised volatility; skew; front against next expiry; VIX; basis; last-session futures OI; DEX (descriptive); tape UNAVAILABLE. This is the same reconstruction E4 needs; it is built once. Its target variable for "richness" is fixed here, before any state is read: **the DELTA-0.30 ratio** (premium at a constant delta), not the wall ratio.

Output: Premium Opportunity Map v0.1 as a descriptive table. Classes A (unattractive), B (attractive, supportive) and C (rich, dangerous) are hypotheses. The sample is 46 entry points per index, up to four per week and not independent; the two extremes are single cases. No model is fitted.
