<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PM1_stages1-2_v0.3_DRAFT_2026-12-19.md -->

# PM-1 stages 1 and 2: the Board's evidence at each observation, and the comparison. v0.3 DRAFT

Engine lane, Sat 19 Dec 2026, 17:47 IST. **Draft. Not for freeze yet. No database access is authorised by this text.** v0.2 with four additions after stage 0's result (register addendum 58) and the operator's questions of 17:25 to 17:46 IST, which he asked to be added before the consultant's review: the wall's cover of the sold strike; the pin as the week's centre; a continuous index series; and the entry read at the 50 % and 75 % moments, for a re-entry study (RE-1). Stage 1 is frozen and authorised separately after its read list is reviewed; stage 2 is frozen only after stage 1's coverage is on record.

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

**Added in v0.3:**

| Reading | What it is | Source and limit |
|---|---|---|
| **Wall cover of the sold strike** | Where the position's sold strike sits against the wall on its own side: behind the wall (the wall is between price and the strike), at it, or in front of it; and the distance between them. The strike is still set by delta; this is a check on it, not a way of choosing it | `gex_cycle_history` walls with the position's own strike; from 5 Oct |
| **That wall's change since entry** | Open interest at the wall strike up or down; its implied volatility up or down (adding with volatility falling against adding with volatility rising); whether the wall strike has moved toward or away from price | `gex_cycle_history`, `option_chain_snapshots`; from 5 Oct; SENSEX frozen open interest on registered days |
| **Corridor against the expected move** | Width between the walls over the expected move to expiry; where price sits inside it (near the middle, at an edge, outside) | as above |
| **The pin as the week's centre** | Distance of price from the net-peak strike; whether that strike has been the same over the last three closes (stable); the top strike's share of gross gamma (concentrated); its drift since the week began; all read together with the sign of net gamma | `gex_cycle_history`, `gex_strike_v2`; net peak from 5 Oct; the gross pin only from late November |
| **Continuous index level** | One 5-minute series per index across every session, to redo stage 0's calendar-matched comparison, which had 14 of 26 intervals not comparable | `market_spot_snapshots` |
| **The entry read at the moment** | Everything the frozen ENTRY-1 rules use (the three families, the 09:50-style check against the previous close and the session's first price, implied against realised, the credit of a fresh 0.30-delta spread on each side), formed at the checkpoint of each P50 and P75 observation and each end of session, exactly as the rules form it at 09:50 | the ENTRY-1 read code, unchanged, pointed at another time of day |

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

## 3. RE-1: re-entry under the same entry criteria (registered by name; its own definition and freeze)

The operator's question (17:39 IST): having a way to start a position, why not use the same criteria to start another during the week, closer or from the other side, and not blindly. Today each entry is judged as if nothing else were open, once a day at 09:50, and nothing is re-entered. Stage 0 found that once a position was up 75 % of its credit it had about 500 rupees still to earn against about 5,000 of room to the stop, and holding from there added about 280 rupees a position on NIFTY and 65 on SENSEX.

**Outline, to be written out and frozen separately:** at the first moment a position is up 75 % (and, apart, 50 %), apply the frozen ENTRY-1 rules as they read at that moment. Same side: close and sell the 0.30-delta spread at that moment's strikes. Other side: close and sell that. Nothing: close and stay out, or hold, as two separate arms. Each new position carries the same 2 x stop and 13:30 expiry-day close. Compare each week's result with holding the first position to its end. Charges are paid again on every re-entry. Entries with one session left are reported apart (they lost in ENTRY-1).

**What RE-1 needs beyond stage 1's readings:** the quote paths of the re-entry spreads from their moment to expiry (`option_chain_snapshots`, same dates, same refusal of any later day). This is a larger read than stage 1's and is to be authorised with RE-1's own freeze, not with stage 1.

RE-1 simulates new positions, which PM-1 does not. It is exploratory on used weeks and authorises nothing.

## 4. Expectations (carried from v0.1; restated at each freeze)

**Revised after stage 0:** stage 0 did not support the engine's belief that a position's own state marks the ones to drop: the same path events preceded opposite outcomes in the two indices. The engine therefore no longer expects position economics to out-separate the Board, and states no expectation either way until stage 1's coverage is known. Still expected: no Board reading will be a lead in both indices at P25; walls and net peak will be present at under half the observations; the wall's cover of the sold strike will be the reading most worth having and the one with the thinnest history. Original text: Position economics will separate the outcomes better than Board readings on these weeks; no Board reading will be a lead in both indices at P25; walls and net peak will be present at under half the observations. If the Board adds something once the economics are known, the engine is wrong, and that is the result the programme is looking for.
