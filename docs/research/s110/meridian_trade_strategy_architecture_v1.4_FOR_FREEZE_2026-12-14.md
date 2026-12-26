# MERIDIAN TRADE — Strategy Architecture v1.4 (for freeze)

**Written:** Mon 14 Dec 2026, 06:58 IST (engine lane, S110). **Replaces:** v1.3 of the same date (kept; superseded).
**Takes in:** the consultant's review of v1.3: the Q1 matched-strike definition; Q5 shown as inactive; the delta convention; the condition that the historical gamma sign and flip be qualified before they filter results (section 4, **which changes the base rule**).
**Status:** not frozen. No build and no P&L run until the operator freezes it. Replay on stored history only; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

**Principles:** the system may conclude that the best trade is no trade; every MERIDIAN parameter is visible and understood, but only parameters with an approved direction and a qualified source vote.

## 1. Architecture (approved)

MERIDIAN market intelligence → market state → position selection → campaign management → portfolio accounting. A campaign is one index and one weekly expiry. A market state gives **eligibility**, not an instruction; premium, risk and strike must each pass on their own.

## 2. Market intelligence inventory

| Dimension | Definition | Stored source | Replay history | Known at decision time by |
|---|---|---|---|---|
| Net gamma sign | **V2 net exposure** (rule v1.2: one gamma per strike, within 5 % of spot, in session) and its share of gross | `gex_run_v2`, `gex_strike_v2` | **25 May to 26 Nov 2026**, 19,224 runs, backfilled and independently checked | see section 4 |
| Flip | Two forms exist; neither is qualified (section 4) | `gamma_metrics.flip_level`; `v_gex_repriced_flip` (latest only) | — | — |
| Walls, corridor | Largest put OI and call OI strikes inside the sigma band (1.5); expiry-day window per ADR-034. Corridor = the pair, with its state | `v_gex_strike_walls`; `gex_cycle_history` | from 5 Oct 2026; from 25 May if rebuilt | row stored-at time |
| Pin | Gross pin, lead, cycles held | rebuilt from `gex_strike_snapshots` | from 25 May 2026 | snapshot stored-at time |
| Max pain | Strike of least option-holder payout | `gex_pin_maxpain_history` | span to be read | row stored-at time |
| OI and its change | Call and put OI per strike | `option_chain_snapshots` | from 24 Aug 2026 | chain row stored-at time |
| DEX | Book: delta × OI × spot ÷ 1e7. Flow: delta × (OI now − OI at the pre-open row) × spot ÷ 1e7 | views newest-session only; rebuildable | from 24 Aug 2026 if rebuilt | chain row stored-at time |
| Zero-delta level, delta drift, gamma's change with time and volatility | Repriced-book quantities | views latest only | to be established (V-DRIFT) | — |
| Volatility | Front ATM IV; put and call skew; front minus next-expiry ATM IV; changes through the cycle; VIX | rebuilt from `option_chain_snapshots`; VIX in `gamma_metrics` | from 24 Aug 2026 | chain row stored-at time |
| Forward, expected move | Forward: median over near-ATM strikes of strike + call mid − put mid. Expected move: (ATM call mid + put mid) ÷ 0.798 | `option_chain_snapshots` quotes | from 24 Aug 2026 | chain row stored-at time |
| Realised volatility, 5-session return | From 5-minute spot bars | `market_spot_snapshots` | long | bar time |
| Futures OI, basis | Official end-of-day OI with the day's price change; annualised basis of one contract | `futures_oi_eod`; futures snapshots | from 1 Sep 2026 | last completed session only for OI |
| Breadth | Advances, declines; share above 10, 20, 40 DMA; alignment | `market_breadth_intraday` | reliability over the window not yet read (V-BRD) | row time |
| Tape | Label at the wall | tape tables | not available for replay | not usable live until V-TAPE |

Caveats that travel with every use are unchanged from v1.3 (vendor delta; OI gaps; SENSEX 25, 28, 29 Sep; the P1 walls test; X3; the two breadth failures). Every rebuilt quantity must match its live view on a free day before use.

## 3. The read sheet

### 3.1 Voting parameters

| Q | Parameter | FOR selling puts | AGAINST | Otherwise |
|---|---|---|---|---|
| Q1 Who is building | Put OI with put IV (3.5) | OI up, IV down | OI up, IV up | UNKNOWN |
| Q1 | Futures price with OI, last completed session | price up, OI up | price down, OI up | UNKNOWN |
| Q1 | Annualised basis, same contract, against the previous completed session's close | rising | falling | UNKNOWN |
| Q2 Damped or amplified | V2 net gamma sign (section 4) | positive | negative | UNKNOWN when near zero |
| Q3 Levels holding | Put wall | stable and below spot | spot below the put wall | UNKNOWN (unstable) |
| Q3 | OI at the put-wall strike against the same strike and expiry at the same time one session earlier | higher | lower | UNKNOWN if the earlier reading is missing |
| Q3 | Corridor | spot inside | — (votes FOR only) | above the call wall: no vote, recorded |
| Q4 Premium | Front ATM IV against 5-session realised volatility | IV above | IV below | — |
| Q4 | VIX against the previous official close | lower | higher | UNKNOWN if unchanged |

"Put OI up with put IV down" is consistent with put supply. It is an imperfect indicator and does not prove who holds the short side.

### 3.2 Recorded, no vote

DEX flow and book (3.4); tape labels (until V-TAPE); **flip, both forms (section 4)**; pin and max pain; front against next-expiry IV; put skew level and change; delta drift; zero-delta level; gamma's change with time and volatility; gross gamma concentration (read with gamma sign only); call wall distance; net gamma as a share of gross (strength of Q2, printed beside it); 5-session spot return; breadth (pending V-BRD).

### 3.3 How a question votes

Per entry and per question the ledger records FOR, AGAINST, UNKNOWN and coverage. **The denominator is the parameters in 3.1 only.** A question votes at coverage of 50 % or more; majority decides; a tie is UNKNOWN. Equal weight across active questions. No composite score from incomplete readings.

**Q5 (what pushes the market if nothing new happens) is INACTIVE / NOT YET QUALIFIED.** It is printed on the sheet with that label and is not counted. The overall read is stated as "of 4 active questions: n for, n against, n unknown".

### 3.4 DEX (accepted)

Flow is delta × change in open interest × spot: a change in the aggregate option-book delta. It does not show participant buying or selling. DEX stays descriptive.

### 3.5 Definitions

- **Put OI and put IV change (Q1), as ruled.** At the decision cycle, fix the basket: front-expiry put strikes below the current spot. Compare total OI **at those same strikes and that same expiry** with the previous completed session's last cycle. For IV: the strike nearest 2 % below the current forward; its IV now against its IV at the previous completed session's last cycle, **at that same strike**. The change in that strike's moneyness between the two times is recorded as context. A missing earlier quote gives UNKNOWN.
- **Realised volatility:** annualised, from 5-minute log returns over the last five completed sessions, including each close-to-open gap.
- **OI at the wall:** the current wall strike against that same strike and expiry at the same time one trading session earlier.
- **VIX:** current available reading against the previous official close.
- **Basis:** same futures contract, annualised for time to expiry, against the previous completed session's close.
- **Stable wall:** the same put-wall strike on six consecutive scheduled 5-minute observations; all six valid; a missing one resets the count; the latest stored by the decision time.

## 4. Gamma sign and flip: what is qualified (the consultant's condition)

Read from the records (ADR-033 and its section 10; tech debt TD-S79-NEW-15 and -17; rulings S108-G, -L, -M).

| Quantity | Standing | Evidence |
|---|---|---|
| V1 net gamma (`gamma_metrics.net_gex`) | **Not qualified.** Named legacy by ADR-033: per-strike exposure on each leg's own vendor gamma is wrong where the two disagree or one is missing | ADR-033 section 1 |
| **V2 net gamma (`gex_run_v2`)** | **Qualified, with stated limits.** Accepted by the operator 29 Nov as the method for net exposure within 5 % of spot, in session, as a stopgap. Arithmetic independently checked on the backfilled history; guard study on 19,224 runs found no robust sign flip | ADR-033 section 10; S108-G, S108-L |
| Shipped flip (`gamma_metrics.flip_level`) | **Not qualified.** It pools two different constructions. Against the sign of net gamma it carried negative information in June and July 2026 and essentially none in August and September (within 2 points of independence, NIFTY) | TD-S79-NEW-15, TD-S79-NEW-17 |
| Repriced flip (`v_gex_repriced_flip`) | **Well-posed but not an independent condition.** "Spot above this flip" is by construction the same statement as "repriced net gamma at spot is positive" (identical on 42 of 42 NIFTY and 41 of 42 SENSEX runs). It has no kept history and is not computed on expiry day. No test shows price behaves differently either side of it | TD-S79-NEW-15 |
| V2 flip | Does not exist, by ruling (R6: no V2 flip of any kind) | ADR-033 D3 |

**Consequences for this study.**

1. The gamma condition uses **V2 net gamma sign**. V1 is not used to decide eligibility.
2. **Near zero is UNKNOWN**: when |net| ÷ sum of |strike net| is below 0.05 (the cut used in the guard study; about one in-session run in six). The cut is proposed, not yet ruled (S108-M).
3. **"Spot above flip" is removed from the base rule and from Q2's vote.** No qualified historical flip exists; the one well-posed form repeats the gamma-sign condition. Both forms are recorded on every entry, labelled, with no vote. A flip can return as a voting condition only after an outcome test qualifies one.
4. V2's limits are carried with every result: within 5 % of spot; in session; a stopgap pending the own-solve comparison (R9); expiry day after 15:30 outside its audited scope.
5. **Known at decision time:** the V2 history is a backfill, written in November. It is taken as known at a decision cycle when its input rows (`gex_strike_snapshots` of that run) were stored by that cycle. To be confirmed in the registration of E4 by a counts-only read.
6. Gain: the V2 history starts 25 May 2026, so gamma sign and (rebuilt) walls both reach back to May. Quotes still start 24 Aug 2026.

## 5. Market state (first study: mutually exclusive, in this order)

| Order | State | Rule | Effect |
|---|---|---|---|
| 1 | Unknown | a base-rule read missing, stale, near zero, or not stored by the decision time | not eligible |
| 2 | Supported | **base rule:** V2 net gamma positive; put wall valid, below spot, stable | put-credit-spread candidate |
| 3 | Unsupported | base-rule reads present, at least one condition false | no short-put candidate |
| — | Neutral / contained | reserved for the later condor study | — |

An unstable wall means only that Supported is not met.

## 6. Position selection

Put credit spread, front expiry, one lot. Width fixed at 1 % of spot in this study only.

| Method | Primary | Sensitivity only |
|---|---|---|
| Distance below spot | 1.0 % | 0.5 %, 1.5 % |
| Absolute own put delta | **0.30** | 0.35, 0.40 |
| Wall | first listed strike below the put wall | — |

**Own delta: the calculation contract.**
- **Convention: forward delta, undiscounted**, on the Black (1976) model. Absolute put delta = N(−d1), with d1 = [ln(F ÷ K) + σ²T ÷ 2] ÷ (σ√T).
- **F:** the forward for that expiry from the chain itself, as in section 2 (put-call parity on mids over near-ATM strikes). No interest rate or dividend is assumed; the futures basis is **not** used as a rate.
- **T:** calendar time from the decision cycle to the contract's stop time, in years on a 365-day basis.
- **σ:** implied from that put's own mid quote under the same model and the same F, so price, volatility and delta are consistent. The vendor's IV and delta print beside ours.
- If F cannot be formed or the put has no usable quote, the delta is UNKNOWN; nothing is substituted.
- The short strike is the listed strike whose absolute own delta is nearest the target.

**Ladder for every candidate:** credit; credit as a share of maximum loss; own and vendor delta; distance from spot, from the wall, and in expected moves; maximum loss; expected move to expiry.

**Minimum credit:** set after PA-1 and before any P&L run.

## 7. Sequence of work (each registered before it runs)

| Step | Question | Scope |
|---|---|---|
| PA-1 | Distribution of credit ÷ maximum loss by sessions remaining and strike method | counts only; no outcomes read |
| — | Freeze the minimum credit | operator |
| E1 | How does the premium opportunity change through the cycle? | entry with four, three, two and one sessions remaining after the entry session, each inside the same 10:00 to 10:30 window; three distances |
| E2 | Does delta selection improve on distance? | 0.30 delta against 1 % distance, same four entries |
| E3 | Does the wall improve strike selection? | paired, same session: same index, expiry, entry time and width; just below the put wall against 1 % below spot; identical-strike pairs kept. **Reported with each pair's difference in distance, delta, credit and maximum loss.** It compares two selection policies; it does not by itself isolate an information advantage of the wall |
| E4 | Does the MERIDIAN read improve results? | (a) base rule against unfiltered; (b) Q1, Q4 and the rest of Q3 added one at a time; (c) the count of active questions for and against, with coverage |

E1 to E4 hold to the planned close with the existing 2x risk exit. An **entry-selection** study; it does not validate campaign management. No winner on highest P&L; all results kept.

**Honest size:** about 13 weekly cycles per index; entries inside a week are not independent. E4's results are leads to confirm on new weeks.

## 8. Independent work (does not hold the entry study)

| Id | What | State |
|---|---|---|
| V-DRIFT | Definition and reading of delta drift, zero-delta level, gamma sensitivities | owed; Q5 inactive until done |
| V-BRD | Breadth over the replay window; point-in-time read | owed; counts only |
| V-TAPE | Tape write time and label meaning | with the order-flow lane |
| Walls to 25 May | Rebuild matching the Board, point-in-time | approved; separate registered build |
| Margin | Historical exchange margin and add-ons | margin lane |

## 9. Accounting

Result per lot; result per unit of maximum loss; return on the December 2026 margin snapshot in its own column, always with the note "margin is a December 2026 snapshot applied to earlier months; rough, not measured". Never used in a headline conclusion.

## 10. After the entry study

One complete put-credit-spread campaign end to end, including an independent reassessment for a different structure or direction, and the option of no trade.

## 11. For the freeze

1. **Operator and consultant: section 4.** The base rule is now "V2 net gamma positive, and a stable put wall below spot". The flip no longer decides eligibility. This is a change to what both have read so far.
2. Operator: the near-zero cut of 0.05.
3. Operator: the word to freeze.
