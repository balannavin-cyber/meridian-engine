# MERIDIAN TRADE — Strategy Architecture v1.3 (for freeze review)

**Written:** Mon 14 Dec 2026, 06:40 IST (engine lane, S110). **Replaces:** v1.2 of the same date (kept; superseded).
**Takes in:** the consultant's review of v1.2 (rulings on Q1 to Q5, the non-voting parameters, three definitions, breadth, delta, E1 wording, the voting mechanism, the E3 control, the margin column).
**Status:** not frozen. No build and no P&L run until it is. Replay on stored history only; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

**Two principles carried through:** the system may conclude that the best trade is no trade; and every MERIDIAN parameter is visible and understood, but only parameters with an approved direction vote.

## 1. Architecture (approved)

MERIDIAN market intelligence → market state → position selection → campaign management → portfolio accounting. A campaign is one index and one weekly expiry. A market state gives **eligibility**, not an instruction; premium, risk and strike must each pass on their own.

## 2. Market intelligence inventory

| Dimension | MERIDIAN definition | Stored source | Replay history | Known at decision time by |
|---|---|---|---|---|
| Gamma sign, flip | Net gamma of the front expiry, its share of gross; flip level | `gamma_metrics` | from 24 Aug 2026; earlier to be investigated (section 8) | row stored-at time |
| Walls, corridor | Largest put OI and call OI strikes inside the sigma band (1.5) around spot; expiry-day window per ADR-034. Corridor = the pair, with state inside / above call wall / below put wall / undefined | `v_gex_strike_walls`; kept in `gex_cycle_history` | from 5 Oct 2026; from 25 May if rebuilt | row stored-at time |
| Pin | Gross pin, its lead over the runner-up, cycles held | rebuilt from `gex_strike_snapshots` | from 25 May 2026 | snapshot stored-at time |
| Max pain | Strike of least option-holder payout | `gex_pin_maxpain_history` | span to be read | row stored-at time |
| OI and its change | Call and put OI per strike | `option_chain_snapshots` | from 24 Aug 2026 | chain row stored-at time |
| DEX | Book: delta × OI × spot ÷ 1e7. Flow: delta × (OI now − OI at the pre-open row) × spot ÷ 1e7 | views newest-session only; rebuildable from `option_chain_snapshots` | from 24 Aug 2026 if rebuilt | chain row stored-at time |
| Zero-delta level, delta drift, gamma's change with time and volatility | Repriced-book quantities | views latest only; rebuild to be established | to be established | chain row stored-at time |
| Volatility | Front ATM IV; put skew and call skew (IV about 2 % from the forward minus ATM); front minus next-expiry ATM IV; each one's change through the cycle; VIX | views latest only; rebuilt from `option_chain_snapshots`; VIX in `gamma_metrics` | from 24 Aug 2026 | chain row stored-at time |
| Expected move | (ATM call mid + put mid) ÷ 0.798, to the front expiry | `option_chain_snapshots` | from 24 Aug 2026 | chain row stored-at time |
| Realised volatility, 5-session return | From 5-minute spot bars | `market_spot_snapshots` | long | bar time |
| Futures OI, basis | Official end-of-day OI with the day's price change; annualised basis of one contract | `futures_oi_eod`; futures snapshots | from 1 Sep 2026 | **last completed session only** for OI |
| Breadth | Advances, declines; share of stocks above 10, 20 and 40 DMA; 10 above 20 and 20 above 40 alignment; about 1,380 stocks | `market_breadth_intraday` (every 5 minutes); DMAs from `breadth_indicators_daily` | rows from Feb 2026; **reliability over the replay window not yet read** (section 7, V-BRD) | row time |
| Tape | Label at the wall | tape tables | **not available for replay** | **not usable live until `written_at` and label meaning are verified** |

Caveats that travel with every use: vendor delta fails put-call parity (DEX sign read, size indicative); OI with no delta is a gap, never zero; SENSEX 25, 28, 29 Sep carry inflated DEX; the P1 test found day highs and lows no closer to the walls than to random strikes (n = 85, NIFTY); X3 showed that a wall moving is not by itself a trading signal. Breadth has two recorded failures (a stale reference 27 Mar to 23 Apr 2026, registered as contamination; frozen DMAs from 4 Jun to about 10 Jul 2026) and its daily table was last seen not updated since 4 Dec 2026. Every rebuilt quantity must match its live view on a free day before use.

## 3. The read sheet

### 3.1 Voting parameters (directions ruled by the consultant, 14 Dec)

| Q | Parameter | FOR selling puts | AGAINST | Otherwise |
|---|---|---|---|---|
| Q1 Who is building | Put OI with put IV | OI up, IV down | OI up, IV up | UNKNOWN |
| Q1 | Futures price with OI, last completed session | price up, OI up | price down, OI up | UNKNOWN |
| Q1 | Annualised basis, same contract, against the previous completed session's close | rising | falling | UNKNOWN |
| Q2 Damped or amplified | Net gamma | positive | negative | — |
| Q2 | Spot against flip | above | below | — |
| Q3 Levels holding | Put wall | stable and below spot | spot below the put wall | UNKNOWN (unstable) |
| Q3 | OI at the put-wall strike against the same strike and expiry at the same time one session earlier | higher | lower | UNKNOWN if the earlier reading is missing |
| Q3 | Corridor | spot inside | spot below the put wall | above the call wall: **no vote**, recorded as its own condition |
| Q4 Premium | Front ATM IV against 5-session realised volatility | IV above | IV below | — |
| Q4 | VIX against the previous official close | lower | higher | UNKNOWN if unchanged |

"Put OI up with put IV down" is consistent with put supply. It does not prove who holds the short side.

### 3.2 Recorded, no vote

| Parameter | Why no vote |
|---|---|
| DEX flow and book | See 3.4: by construction it does not show buying pressure |
| Tape labels | Deferred until write time and label meaning are verified. Intended later: ABSORBED at the put wall potentially supportive; THINNING against; HIT unknown; QUIET none |
| Pin (position, lead, cycles held), max pain | Proximity, stability and persistence matter; a position above spot is not a direction |
| Front against next-expiry IV | Can mean rich near-term premium or a priced near-term risk |
| Put skew level and change | Richness and downside risk point opposite ways |
| Delta drift per day and per volatility point | A change in book delta does not say what dealers must trade. **Q5 returns UNKNOWN in this version** |
| Zero-delta level | Construction and reading need validation |
| Gamma's change with time and with volatility | Risk characteristics, not directions |
| Gross gamma concentration | Read jointly with gamma sign and location only |
| Call wall distance | Partly in the corridor; no direction for a put seller |
| Net gamma as a share of gross | Strength of the Q2 regime, printed beside it; not a second vote |
| Spot minus flip in expected moves | Printed beside Q2 |
| 5-session spot return | Context for trend |
| Breadth | Context, pending V-BRD |

### 3.3 How a question votes

For every entry the ledger records, per question: parameters FOR, AGAINST, UNKNOWN, and coverage (FOR + AGAINST as a share of the question's voting parameters). A question votes only at coverage of 50 % or more; the vote is the majority; a tie is UNKNOWN. Equal weight across questions. The overall read is shown as "questions for / against / unknown" with coverage. **No composite score is made from incomplete readings.**

Two points for the consultant:
- **Denominator.** Engine's reading: the denominator is the parameters in 3.1. DEX and tape are listed in 3.2 as pending and are not in it. If they were counted, Q1 could never exceed 60 % and would return UNKNOWN whenever any one of its three inputs was missing.
- **One fact counted twice.** "Spot below the put wall" is the AGAINST reading of both the put-wall line and the corridor line in Q3. Engine's proposal: the corridor line votes FOR only (spot inside), and the AGAINST belongs to the put-wall line alone.

### 3.4 DEX: what the flow is (answer to the consultant's question, from the view's own SQL)

`v_dex_flow_vs_book` computes flow per leg as delta × (OI now − OI at the pre-open row) × spot ÷ 1e7. It is therefore **a change in the aggregate option-book delta caused by a change in open interest**. It is not buying pressure: one added put contract makes the same negative flow whether it was opened by a buyer or a writer, because OI does not say who holds which side. The Board states the same ("does not say who bought or wrote"). So DEX flow cannot vote on direction, and it rests on the same OI change as the first line of Q1. It stays recorded. A later validated use would need a side-aware input (tape).

### 3.5 Definitions

- **Realised volatility:** annualised, from 5-minute log returns over the last five completed sessions, including each close-to-open gap. Compared with annualised front ATM IV.
- **Put OI and put IV change (Q1):** engine's proposal, to confirm: total front-expiry put OI at strikes below spot, and the IV of the strike about 2 % below the forward, each against the previous completed session's last cycle.
- **OI at the wall:** the current wall strike against that same strike and expiry at the same time one trading session earlier. Never across strikes. Missing gives UNKNOWN.
- **VIX:** current available reading against the previous official close.
- **Basis:** same futures contract, annualised for time to expiry, against the previous completed session's close.
- **Stable wall:** the same put-wall strike on six consecutive scheduled 5-minute observations; all six valid; a missing one resets the count; the latest stored by the decision time.

## 4. Market state (first study: mutually exclusive, in this order)

| Order | State | Rule | Effect |
|---|---|---|---|
| 1 | Unknown | a base-rule read missing, stale, or not stored by the decision time | not eligible |
| 2 | Supported | **base rule:** spot above flip; net gamma positive; put wall valid, below spot, stable | put-credit-spread candidate |
| 3 | Unsupported | base-rule reads present, at least one condition false | no short-put candidate |
| — | Neutral / contained | reserved for the later condor study | — |

An unstable wall means only that Supported is not met. The rest of the read sheet is tested on top of the base rule (E4) and enters eligibility only on evidence.

## 5. Position selection

Put credit spread, front expiry, one lot. Width fixed at 1 % of spot in this study only.

| Method | Primary | Sensitivity only |
|---|---|---|
| Distance below spot | 1.0 % | 0.5 %, 1.5 % |
| Absolute own put delta | **0.30** | 0.35, 0.40 |
| Wall | first listed strike below the put wall | — |

**Own delta, conventions:** Black-Scholes put delta, taken as its absolute value. Underlying: spot. Rate: the futures-basis-implied rate of the front future at the decision cycle (it carries dividends, so no separate dividend term). Time: calendar time to the contract's stop time, in years on a 365-day basis. Volatility: that strike's own stored put IV. If the rate or the IV is unavailable the delta is UNKNOWN; no default is substituted. The short strike is the listed strike whose absolute own delta is nearest the target. The vendor delta prints beside it. A higher delta is not treated as better because it collects more: the extra credit must pay for the extra chance and size of loss.

**Ladder for every candidate:** credit; credit as a share of maximum loss; own and vendor delta; distance from spot, from the wall, and in expected moves; maximum loss; expected move to expiry.

**Minimum credit:** set after PA-1 and before any P&L run.

## 6. Sequence of work (each registered before it runs)

| Step | Question | Scope |
|---|---|---|
| PA-1 | Distribution of credit ÷ maximum loss by sessions remaining and strike method | counts only |
| E1 | How does the premium opportunity change through the cycle? | entry with **four, three, two and one sessions remaining after the entry session**, each inside the same 10:00 to 10:30 window; three distances |
| E2 | Does delta selection improve on distance? | 0.30 delta against 1 % distance, same four entries |
| E3 | Does the wall improve strike selection? | **paired, same session:** same index, expiry, entry time and width; one position just below the put wall, one at 1 % below spot. Where both pick the same strike the pair is recorded as identical and kept |
| E4 | Does the MERIDIAN read improve results? | (a) base rule against unfiltered; (b) Q1, Q4 and the rest of Q2 and Q3 added one at a time; (c) the count of questions for and against, with coverage |

E1 to E4 hold to the planned close with the existing 2x risk exit. This is an **entry-selection** study; it does not validate campaign management. No winner is declared on highest P&L; all results are kept. A parameter that does not separate good entries from bad stays on the Board as description.

**Honest size:** about 13 weekly cycles per index; entries inside a week are not independent. E4's results are leads to confirm on new weeks.

## 7. Validation and checks owed (none is a P&L run)

| Id | What | State |
|---|---|---|
| V-DEX | What DEX flow measures | **Answered in 3.4** from the view's SQL; for the consultant's confirmation |
| V-DRIFT | Mathematical definition and reading of delta drift, zero-delta level and the gamma sensitivities | Owed; Q5 stays UNKNOWN until done |
| V-BRD | Breadth over the replay window: rows per day, days with no rows, days where the DMA input was stale, overlap with registered contamination; whether a point-in-time read is possible | Owed; counts only |
| V-TAPE | Tape write time and label meaning | With the order-flow lane; first `written_at` read is due after today's close |

## 8. History extension (approved, two conditions)

Rebuild walls from `gex_strike_snapshots` back to 25 May 2026, matching the Board calculation where both exist and using only rows stored by each decision time; establish whether gamma sign and flip can be rebuilt before 24 Aug. 5-minute bid/ask quotes start 24 Aug 2026, so P&L history does not lengthen either way.

## 9. Accounting

Result per lot; result per unit of maximum loss; and return on the December 2026 margin snapshot in its own column, always with the note "margin is a December 2026 snapshot applied to earlier months; rough, not measured". That column is never used in a headline conclusion. Historical exchange margin and broker add-ons remain the margin lane's task.

## 10. After the entry study

One complete put-credit-spread campaign end to end, including an independent reassessment for a different structure or direction when conditions change, and the option of no trade. Condor and the near-pin threshold: a separate later study.

## 11. For the freeze

1. Consultant: the two points in 3.3; the answer in 3.4; the Q1 change definition in 3.5.
2. Operator: the word to freeze, once the consultant has answered.
