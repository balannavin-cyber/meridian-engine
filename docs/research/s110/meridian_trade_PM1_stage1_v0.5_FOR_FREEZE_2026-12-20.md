<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md -->

# PM-1 stage 1: what the Board showed at each observation. Coverage only. v0.5 FOR FREEZE

Engine lane, Sun 20 Dec 2026, 07:45 IST. Replaces v0.4 (never frozen). **One change: section 4 F, spot candles, added on the operator's word of 20 Dec 07:35 IST ("yes"), with one line each in sections 5, 6, 7 and 8. Everything else is v0.4 word for word.** **Not frozen until the operator writes "freeze". The database read in section 6 needs the operator's separate word. No code written, nothing read.** The stage 1 part of draft v0.3 with the consultant's ruling of 17:54 IST. Stage 2 and RE-1 are separate drafts and are not frozen or authorised by this file.

**Stage 1 collects evidence and reports its coverage. It joins no outcome.** Nothing from stage 0's "what followed" (final outcome, incremental holding value, the four classes) is read, printed or used in this stage. Exploratory, used weeks. The 2 x stop, ENTRY-1, Q1-R and every existing control are untouched.

## 1. The moments

Every stage 0 observation of all 184 baseline positions: P25, P50, P75, GB, Z, EOS and XD, as frozen in the stage 0 text. They are rebuilt from the stored paths by the stage 0 code, unchanged. A "moment" is (index, expiry week, checkpoint time); positions sharing a moment share its market readings.

## 2. The rule for time

A reading at a moment is taken from the latest stored run at or before the moment's checkpoint **whose rows were all stored by that checkpoint's time**. If the run at the checkpoint was stored late, the read steps back one checkpoint at a time, at most three. If none qualifies the reading is **LATE** and unusable. Every reading carries its age (checkpoint time less the run's time). Nothing stored after the moment is used.

## 3. Four views of each reading, where the rows support them

Now; change since the position's entry read (09:50 on its entry day, already stored); change since the session's first usable run; change over the preceding 30 minutes (the run at or before 30 minutes earlier, same time rule). A view that cannot be formed is reported as unavailable with its reason; it is never filled in.

## 4. The readings

**A. As used by ENTRY-1 (same code, pointed at the moment):** net gamma sign (V2); breadth score and regime; basis change; VIX and its change; implied against realised; put-side open interest with IV; futures, four cases (the last completed session); the expected move; price against the previous close and against the session's first price; the five-session return and the place in the 10-session range.

**B. Gamma and structure:**

| Reading | Definition | Source; from |
|---|---|---|
| Net gamma against gross | net over gross, V2 | `gex_run_v2`; 24 Aug |
| Concentration | the top strike's share of gross gamma, V2, front expiry | `gex_strike_v2`; 24 Aug |
| Flip distance | spot less the gamma flip level, as a per cent of spot | `gex_cycle_history`; 5 Oct |
| **Net-peak strike** | the strike of the largest net gamma, as stored per cycle | `gex_cycle_history`; 5 Oct |
| **Gross pin** | the gross-pin strike of the live rule | **absent for these weeks** (the rule is live from late November). Reported as absent. Never replaced by the net peak |
| Net peak as the week's centre | spot's distance from the net-peak strike; whether that strike was the same at the last three closes; its drift since the week's first run; read with the sign of net gamma | as above; 5 Oct |
| Walls | put and call wall strikes; open interest and implied volatility at each wall strike | `gex_cycle_history`, `option_chain_snapshots`; 5 Oct |
| Corridor | width between the walls over the expected move; where spot sits: middle, edge (within a fifth of the width from a wall), outside | as above |
| Exposure by expiry | front expiry's share of gross gamma over front plus next | `gex_strike_v2`; to be found |

**C. Per position (uses the position's own strikes):**

| Reading | Definition |
|---|---|
| Wall cover of the sold strike | the wall on the position's side is between spot and the sold strike (COVERED), at the sold strike (AT), or further from spot than the sold strike (UNCOVERED); and the gap in per cent of spot. The strike is set by delta; this only describes it |
| That wall since entry | its strike moved toward spot, away, or not; open interest at the wall strike up or down; implied volatility there up or down |
| Skew on the threatened side | the sold strike's implied volatility less the at-the-money one, by the engine's own solve from usable quotes; and its change in each view |

**D. The frozen entry rules' own answer at the moment (the consultant's addition).** For every P25, P50, P75 and EOS moment: the ENTRY-1 rules v0.3, unchanged, formed at that checkpoint exactly as they are formed at 09:50, giving **PUT, CALL or NO TRADE with its reason** (cannot read, not paid, contested, no lean, premium thin), the three family votes, and the premium test.

- The premium test compares a fresh 0.30-delta spread's credit over width at the moment with the median of **the baseline's 09:50 entries** earlier than the moment with the same number of sessions left: the rules' own reference set, unchanged.
- "Sessions left" is that of the moment's day. On expiry day the rules have no reference and were never applied: XD moments get no entry answer.
- GB and Z moments also get the answer; they are reported apart.

**E. A continuous index level** for both indices at 5-minute steps over the window (`market_spot_snapshots`), and with it stage 0's calendar-matched comparison redone on all 52 late-put intervals. This is a stage 0 measure completed, with no Board reading and no outcome.

**F. Spot candles (new in v0.5).** SPOT-1 and SPOT-1b (register addenda 64, 67) found that candles alone add nothing beyond distance; whether they add **together with** the Board is not tested. Stage 1 only collects them. Candles are built from the one-minute index snapshots as in SPOT-1 (75-minute candles at 09:15, 10:30, 11:45, 13:00, 14:15; the first 45 minutes, 09:15 to 10:00; the daily candle; six body bands). **Only a candle whose last bar is complete at the moment's checkpoint is used.**

| Reading | Definition |
|---|---|
| First 45 minutes of the moment's day | colour and body band; from 10:00 only. With the position's side: SUPPORTS (green for a put spread, red for a call spread), AGAINST, or not yet formed |
| First 45 minutes of the entry day against the entry lean | the stored ENTRY-1 lean of that entry and the candle's colour: AGREE, OPPOSE, or no lean. Known at the 10:00 entry, not at the 09:50 read |
| Last completed 75-minute candle | colour, body band, and whether it is a **wick candle** (body under 25 %) |
| The candle level on the threatened side | the low (put spread) or high (call spread) of (i) the last completed 75-minute candle, (ii) the previous session's daily candle. For each: its distance from spot in expected moves, and whether it has been traded through between forming and the moment |
| Sold strike against the candle level | BEYOND (the level is between spot and the sold strike), INSIDE (the sold strike is nearer spot than the level), and the gap in expected moves |
| Candle level with a wall | the position-side wall strike is within one strike interval of the candle level (50 points NIFTY, 100 SENSEX): TOGETHER or APART. From 5 Oct only |

Two states are **named here in advance** because SPOT-1b showed them only as unregistered observations: a strong first 45 minutes (body 75 % and over), and a wick candle's far end. Naming them fixes what stage 2 may look at; it claims nothing.

**Not proposed:** delta exposure (stored vendor deltas swing on flat open interest; defect FX-46). **Not available, not rebuilt:** tape; minute-level futures open interest; since-morning flow.

## 5. What stage 1 reports, and nothing else

1. Moments: how many, by kind and index; how many distinct.
2. For every reading and view, per index and per kind of moment: moments covered; age (median, largest); unusable, by reason (MISSING, UNKNOWN, LATE, defect day, before the reading's first date); the mix of states or the median and range of a number.
3. For section D: the count of PUT, CALL and each NO TRADE reason, by kind of moment and index; and how often the answer is the same side as the open position, the other side, or NO TRADE.
4. Calculation consistency, where two stored sources exist for one quantity: the share of moments on which they agree (net gamma sign: V2 against the earlier stored figure; wall strikes: per-cycle history against the chain's largest open interest).
5. Section E's comparison.
5a. Section F: for each reading, moments covered and the mix of states, per index and kind of moment; how many moments have a candle level and a wall TOGETHER.
6. **The evidence file's sha256.** Stage 2 and RE-1 may use only the file with the registered hash.

A reading missing at more than half an index's moments of a kind is marked "thin" for that index and kind. Stage 2's freeze decides what is done with thin readings; stage 1 drops nothing.

## 6. Database access (needs the operator's separate word)

| Item | Scope |
|---|---|
| Where and when | The production box, read-only role, under `ulimit -v 700000`, outside 08:30 to 15:55 IST on trading days. Expected to take several hours; run detached, on a closed day or overnight |
| Dates | 24 Aug 2026 to the day before each index's first Q1-R reserved day: NIFTY to 26 Nov, SENSEX to 30 Nov. The code refuses any later day. **No Q1-R day is read.** The engine enters that fact in the Q1-R access register before the run |
| Tables | `option_chain_snapshots`, `gex_run_v2`, `gex_strike_v2`, `gamma_metrics`, `gex_cycle_history`, `market_spot_snapshots`, `market_breadth_intraday`, `index_futures_snapshots`, `futures_oi_eod`, `india_vix_history`, `trading_calendar`, `expiry_contract_stop`, `data_contamination_ranges`, `active_breadth_universe` |
| What leaves the box | The coverage tables of section 5 and the hash. The evidence file stays on the box |
| Section F | The same `market_spot_snapshots` rows as section E, read at one-minute density so that candle highs and lows can be formed. No extra table |
| Defect days | Moments on registered defect days are read, marked, and reported apart |

## 7. Expectations, written before any stage 1 read

1. Walls, corridor, net peak and flip distance are present at under half the moments of each index (they begin 5 Oct).
2. Net gamma, concentration, breadth and skew are present at over four in five moments.
3. Fewer than one moment in twenty is LATE.
4. Section D: at P50 and P75 moments the rules answer NO TRADE more than half the time, and where they do answer, the same side as the open position more often than the other side.
5. Wall cover: of the moments that have walls, the sold strike is UNCOVERED (in front of its wall) at more than half.
6. Section E: with a continuous series, SENSEX fell more than NIFTY on between 40 % and 60 % of SENSEX's late-put intervals.

7. Section F: a candle level and a wall are TOGETHER at fewer than one in five of the moments that have walls; the sold strike is BEYOND the last 75-minute candle level at more than half of all moments.

## 8. Limits

Thirteen weeks. Readings are modelled from open interest and do not show who traded. Walls, net peak and flip level from 5 Oct only; no gross pin; no tape. V2 gamma history is a backfill. The entry rules at a moment other than 09:50 are the same rules read at another hour; they were written for 09:50 and their behaviour intraday is itself something stage 1 will show. Candle highs and lows come from one-minute snapshots, not from every trade, so an extreme can be understated; the candle readings cover these thirteen weeks only, which SPOT-1 did not cover.
