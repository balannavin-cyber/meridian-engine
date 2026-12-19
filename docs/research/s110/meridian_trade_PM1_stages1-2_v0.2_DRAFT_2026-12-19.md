<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PM1_stages1-2_v0.2_DRAFT_2026-12-19.md -->

# PM-1 stages 1 and 2: the Board's evidence at each observation, and the comparison. v0.2 DRAFT

Engine lane, Sat 19 Dec 2026, 16:18 IST. **Draft. Not for freeze yet. No database access is authorised by this text.** v0.1 with amendments 9 to 12 of the review relayed at 16:16 IST. Stage 1 is frozen and authorised separately after its read list is reviewed; stage 2 is frozen only after stage 1's coverage is on record. Stage 0 is its own frozen file and does not wait for this one.

## 1. Stage 1: the evidence, coverage only

**At every stage 0 observation**, read at the observation's own checkpoint, using only rows stored by then.

**Four views of each reading, where the stored rows support them:** its state now; its change since the entry read; its change since the session's first reading; its change over the preceding 30 minutes.

**Readings already built and used in ENTRY-1:** net gamma sign (V2); breadth score and regime; basis change; VIX; implied against realised; put-side open interest with IV; futures, four cases (prior session); walls and corridor (from 5 Oct).

**Additional readings, to be assessed for historical availability before any is used** (amendment 9). For each, stage 1 reports from which date it exists per cycle, by which calculation, and whether that calculation is the one live today:

| Reading | Likely source | Known limit |
|---|---|---|
| Net gamma size against gross (not only its sign) | `gex_run_v2` | V2 history is a backfill; consistency with live V2 to be shown |
| Concentration: the top strike's share of gross gamma | `gex_strike_v2` | two concentration numbers exist under one name (defect FX-41) |
| Distance from spot to the gamma flip level | `gamma_metrics`, `gex_cycle_history` | history from 5 Oct |
| Net-peak strike and whether it moved | `gex_cycle_history` | from 5 Oct |
| Wall strikes, wall open interest, whether a wall moved or thinned | `gex_cycle_history`; open interest from `option_chain_snapshots` | walls from 5 Oct; SENSEX frozen open interest on registered days |
| Skew: the sold strike's implied volatility against the at-the-money one | solved from `option_chain_snapshots` quotes | own solve; needs a usable quote on both |
| Exposure by expiry (front against next) | `gex_strike_v2` | to be assessed |
| Delta exposure | stored vendor deltas | **not proposed**: known to swing on flat open interest (defect FX-46) |

**Not available for these weeks, not rebuilt:** tape; minute-level futures open interest; since-morning flow; the gross pin before late November.

**Stage 1 reports only:** per reading, view and index: observations covered, age at the observation, unusable and why, the mix of states, and the calculation-consistency result. **Nothing from stage 0's "what followed" is joined in stage 1.** A reading missing at more than half an index's observations of a point type is dropped from stage 2 for that index and point type, and listed.

**Database access, to be authorised separately:** the production box, outside 08:30 to 15:55 IST on trading days, under `ulimit -v 700000`, read-only role. Dates 24 Aug 2026 to the day before each index's first Q1-R reserved day (NIFTY to 26 Nov, SENSEX to 30 Nov); the code refuses any later day; **no Q1-R day is read**; an access-register entry records that. Tables: `option_chain_snapshots`, `gex_run_v2`, `gex_strike_v2`, `gamma_metrics`, `gex_cycle_history`, `market_spot_snapshots`, `market_breadth_intraday`, `index_futures_snapshots`, `futures_oi_eod`, `india_vix_history`, `trading_calendar`, `expiry_contract_stop`, `data_contamination_ranges`. Output stays in files on the box; only coverage tables are pasted.

## 2. Stage 2: the comparison (proposed; fixed at its own freeze)

**Two outcomes, both evaluated** (amendment 12): the share of observations that were MUCH WORSE after the observation (stage 0, section 5), and the mean incremental holding value in points of credit.

**Three questions, in this order** (amendment 11):

1. **Position economics alone** (from the paths: value, its 30-minute change, premium still to be earned against room to the stop, distance to the sold strike in expected moves, the bought leg against the sold leg, time and nights left).
2. **Board evidence alone.**
3. **What the Board adds once the economics are known:** the observations are split into two halves by the economics item that separated best in question 1; a Board reading "adds" only if it separates the outcomes inside **both** halves, in the same direction.

**Labels** (amendment 10), each with the number of observations, of distinct positions and of distinct expiry weeks behind it:

| Label | Meaning |
|---|---|
| **Lead, both indices** | the reading's two states differ by 20 points or more in the share MUCH WORSE, or by 25 points of credit or more in mean incremental holding value; 8 or more distinct positions in each state; the same direction in NIFTY and SENSEX; still so with any one expiry week left out |
| **Lead, one index** | the same in one index, with the other "no lead" or "insufficient" |
| **Insufficient evidence** | fewer than 8 distinct positions in a state, or the reading dropped for coverage |
| **No lead** | otherwise |

A number is cut at that index's median for that point type, taken over all its observations. There are many readings, views, point types and two indices: some will cross a line by chance. A lead is a reason to test forward; it is not a finding.

**Accounting beside every lead, each position counted once** (amendment 12): if every position in the lead's adverse state had been closed at that observation: losses avoided on those that then lost, profit given up on those that then won, and the net. For EOS the accounting is done per close (by sessions left), never summed across a position's several closes. For a position with more than one kind of point, each kind is its own comparison.

## 3. Expectations (carried from v0.1; restated at each freeze)

Position economics will separate the outcomes better than Board readings on these weeks; no Board reading will be a lead in both indices at P25; walls and net peak will be present at under half the observations. If the Board adds something once the economics are known, the engine is wrong, and that is the result the programme is looking for.
