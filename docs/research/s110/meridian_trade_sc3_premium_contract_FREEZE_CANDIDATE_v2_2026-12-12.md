<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_sc3_premium_contract_FREEZE_CANDIDATE_v2_2026-12-12.md -->
# MERIDIAN TRADE increment 2: SC-3 Premium Evolution and the fixed-leg premium data contract (FREEZE CANDIDATE v2)

Written Sat 2026-12-12 07:33 IST (read from the clock) by the engine lane. Tags: S0, T1, T3.
**Status: candidate for the consultant's final text review and the operator's word. Not frozen. Nothing here is built.**

It replaces the first candidate of 07:19 IST the same day (the operator deletes that file). Changes from it, all from the consultant's decision of 12 Dec: section 1 adds what the measurements do not establish; the selection warning is a descriptive disclosure, not an eligibility rule; SENSEX second expiry is observed but outside the default research cohort; no blanket suppression late in the session; gaps are kept, never interpolated; the freeze waits for one bounded diagnostic (section 5).

## 1. The evidence, and its limits (unreserved history: NIFTY 24 Aug to 26 Nov, SENSEX 24 Aug to 30 Nov 2026)

| Measure | Result |
|---|---|
| M1, single legs with a usable quote, 09:15 to 15:29 | NIFTY within 3 % of spot: 96 to 100 %. SENSEX within 1 % and up to 3 days to expiry: 99 to 100 %; thinner with distance and with days to expiry |
| M2, fixed structures (two credit spreads, one iron fly; fixed at the day's first cycle), share of 5-minute marks with every leg usable from one chain run | Front expiry: NIFTY 99.4 to 99.5 %, SENSEX 99.4 to 99.6 %. No mark with a leg row missing |
| M2, days with every scheduled mark complete (front expiry) | NIFTY 47 to 49 of 63; SENSEX 46 to 52 of 65, by fixture |
| M2, last 30 minutes before the stop (front expiry) | NIFTY 96.0 %, SENSEX 96.9 % |
| M2, second expiry | NIFTY 99.9 % from October. SENSEX 90.7 % at 8 or more days to expiry, worse each month; longest run without a complete mark 77 |
| M2, history | The second expiry is absent from the chain table before late September |

**What this does not establish:**
- Quote coverage is not execution pricing. A usable quote passed a spread rule in a 5-minute snapshot; nothing shows the legs could be filled, or filled together.
- **The whole measured period ran under the 15:40 stop. It does not validate premium behaviour under the 15:30 expiry-contract stop in force from 2026-12-07.**
- A quarter of days have at least one incomplete mark. **A historical lifecycle keeps its gaps; it never interpolates through them.**
- These measurements authorise observation. **They do not authorise strategy testing.**

## 2. SC-3: Fixed-Instrument Premium Evolution

**What it reports:** how the market price of the same option, or the same defined spread, has moved since an anchor, beside spot, IV and time left. It reports the path. It does not say the move is meaningful and it recommends nothing.

- **Instrument.** Fixed by symbol, expiry, strike and type; a spread fixes every leg, with side and lots. It never rolls. A new strike is a new instrument.
- **Anchors: operator-named instruments only in version 1.**
  - **Selection anchor:** when the instrument was named.
  - **Price anchor:** the first usable quote at or after selection. If later than selection, both times are stored and the Readout says so. A later price is never shown as the price at selection.
- **Coverage disclosure at selection.** The selection record carries the measured coverage of the instrument's cell, with the measurement's date range, when that cell is one of: a leg more than 3 % from spot on SENSEX or more than 5 % on NIFTY; any SENSEX second-expiry instrument; any expiry later than the second (unmeasured, stated as unmeasured). It is a description made after measurement. It never blocks a selection, and it is not a research eligibility rule.
- **Facts stored per cycle:** bid, ask and mid for each leg, all from one chain run; price evidence and execution status (section 3); spot, IV and time to the contract's stop under the dated session rule; the change since the price anchor in price, spot and IV.
- **Session.** Marks are recorded up to the contract's actual stop under the dated, contract-specific rule. A stopped contract produces no further mark. **There is no blanket suppression of the last 30 minutes or of expiry day:** the suppression of pin and corridor interpretations late on expiry day (ADR-034) does not apply to recording valid option quotes.
- **Movement test.** A change counts when the move in mid since the last emitted record is larger than the wider of the instrument's spread at that record and its spread now. For a spread, the legs' spreads are summed.
- **States.**
  - Detected: the price anchor.
  - Developing: each resolvable change in the same direction.
  - Changed: a resolvable change in the opposite direction.
  - `SUSPENDED_NO_QUOTE`: a cycle where any leg has no usable quote, or the chain run is missing; the two reasons are stored apart. It returns to its earlier state at the next cycle with a usable quote on every leg.
  - Resolved: only at the contract's stop, the session's end, or the operator withdrawing the instrument.
- **Abstention.** A cycle with no usable quote is stored as itself. Nothing is filled from the last trade, carried forward or interpolated.
- **Attribution to spot, IV and time:** Depth level only, labelled approximate, with the unexplained remainder shown.
- **Record, as-of rule and quality rubric:** v0.3 sections 5 and 6 (a record holds only what was available when it was emitted; a revised replay is a separate, linked record). Measured 12 Dec: the chain table carries a write time (`created_at`).

## 3. The fixed-leg premium data contract

| Item | Rule |
|---|---|
| Identity | (symbol, expiry date, strike, option type). A position is a fixed list of legs with side and quantity in lots. Lot size per contract and date from the exchange record, never assumed |
| Mark | Per leg, per run: bid, ask, mid, last price (stored, never used for cost), OI, IV, the run's id, its timestamp and its write time |
| Usable quote | bid above 0; ask at or above bid; spread at most 4 ticks (0.20) or at most 5 % of mid; tick 0.05. A crossed quote or a missing side is not usable. **The rule is not loosened to improve coverage** |
| Sides | Opening a short: the bid. Closing a short: the ask. Opening a long: the ask. Closing a long: the bid |
| Multi-leg | Every leg priced from the same run. One unusable leg means no price for the position on that run. Per leg the record keeps: lot size for the date, quantity, side, the bid and ask used, the run id and time, depth at the used level where known, costs, any assumed shortfall. It states that usable quotes on all legs of one snapshot do not show the legs could have been filled together |
| Price evidence | `INDICATIVE_QUOTE` (5-minute chain snapshot); `DEPTH_SUPPORTED` (tape depth covers the lots at the quoted levels); `TRADED_PRINT_ONLY` (trades and no quotes; never used for entry or close cost) |
| Execution status | `HYPOTHETICAL`; `RECORDED_FILL` (none exist until a ledger does) |
| Costs | A versioned cost table, read from the official schedules when written, never recalled |
| Session | `expiry_contract_stop`: 15:40 from 2026-08-03 to 2026-12-04; from 2026-12-07 expiring contracts stop at 15:30 and others trade to 15:45 |
| Abstention | A missing or unusable quote is stored as such. No carry-forward, no interpolation |

## 4. Historical cohorts, labelled on every result

| Cohort | Span | Operator observation | Default research cohort |
|---|---|---|---|
| Q-A front expiry, both indices | 2026-08-24 onward | Yes | Yes, with the gaps kept and the old-stop limit stated |
| Q-A second expiry, NIFTY | From October 2026 | Yes | Yes |
| Q-A second expiry, SENSEX | From October 2026 | **Yes, with the coverage disclosure** | **No.** Excluded until its quote-quality deterioration is investigated |
| Q-B | 2026-03-16 to 2026-06-03, thinner cadence | Not applicable (history) | Not until its structure coverage is measured |
| P | 2025-04-01 to 2026-05-07, traded prices only | Not applicable | Price paths only (`TRADED_PRINT_ONLY`) |
| D-Live | Tick depth from 2026-11-30, tape strike window, front expiry | Yes, where depth exists | Few unreserved days before February 2027 |
| D-Archive | Raw recordings 2 Nov to 27 Nov (13 Nov absent) | — | Not until the tape lane's depth check and backfill on free index-days |
| Reserved | Expiry days and their two control days, from 2026-11-27 (NIFTY) and 2026-12-01 (SENSEX) to 2027-01-29 | Live observation is not a study read | Excluded from development |
| Named gap | **2026-10-21**: marked open in the calendar; no per-cycle history. Kept as a named gap; not classed as a holiday, not filled | — | Excluded as a gap |

Membership of the default research cohort is a statement about data, not an authorisation to test.

## 5. Before the freeze

1. **One bounded, counts-only diagnostic of the SENSEX second expiry:** unusable leg rows split into no bid, no ask, crossed, and spread too wide, by month and days to expiry. Query written and rehearsed; not yet run. Its purpose is diagnosis. No threshold, fixture or cohort rule changes on its result; if the cause stays unresolved, the disclosure and the exclusion stand.
2. The consultant's review of this text.
3. The operator's word.

A freeze approves no build and no deployment. SC-1 and SC-2 are separate.
