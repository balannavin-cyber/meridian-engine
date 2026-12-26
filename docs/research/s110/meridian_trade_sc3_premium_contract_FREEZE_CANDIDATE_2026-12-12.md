<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_sc3_premium_contract_FREEZE_CANDIDATE_2026-12-12.md -->
# MERIDIAN TRADE increment 2: SC-3 Premium Evolution and the fixed-leg premium data contract (FREEZE CANDIDATE)

Written Sat 2026-12-12 07:19 IST (read from the clock) by the engine lane. Tags: S0, T1, T3.
**Status: candidate. Not frozen. It freezes only on the operator's word.** Nothing here is built.

It is one self-contained text: v0.2 sections 5 and 6, as amended by v0.3 section 4, with the two coverage measurements (M1 of 11 Dec, M2 of 12 Dec) written in. Where this file and v0.2 / v0.3 differ, this file is the candidate. The v0.3 freeze order (section 10) lets SC-3 and the premium contract freeze apart from SC-1 and SC-2, once M1 and M2 are in. Both are in.

## 1. The evidence it rests on (unreserved history only: NIFTY 24 Aug to 26 Nov, SENSEX 24 Aug to 30 Nov 2026)

| Measure | Result |
|---|---|
| M1, single legs, usable quote, 09:15 to 15:29 | NIFTY within 3 % of spot: 96 to 100 %. SENSEX within 1 % and up to 3 days to expiry: 99 to 100 %; it thins with distance and with time to expiry (8+ days, 2 to 3 % out: 44 to 61 %) |
| M2, whole structures (two credit spreads and an iron fly, fixed at the day's first cycle), share of 5-minute marks with every leg usable | Front expiry: about 99.4 % on both indices and all three fixtures. No mark with a leg row missing, anywhere |
| M2, weakest parts of the front expiry | Last 30 minutes before the stop: 96.0 % (NIFTY), 96.9 % (SENSEX). NIFTY expiry day: 97.7 % |
| M2, second expiry | NIFTY 99.9 % from October. **SENSEX 90.7 % at 8 or more days to expiry, falling month by month** (November: 101 to 201 unusable marks per fixture, one run of 77 marks). Cause not known |
| M2, history | The second expiry is not in the chain table before late September (formable on 6 of 27 days in the first window, both indices) |

Not shown by either: executable prices, depth, or whether legs could be filled together. A usable quote is a quote that passed a spread rule in a 5-minute snapshot.

## 2. SC-3: Fixed-Instrument Premium Evolution

**What it reports:** how the market price of the same option, or the same defined spread, has moved since an anchor, beside spot, IV and time left. It reports the path. It does not say the move is meaningful and it recommends nothing.

- **Instrument.** Fixed by symbol, expiry, strike and type; a spread fixes every leg, with side and lots. It never rolls to a new strike. A new strike is a new instrument.
- **Anchors: operator-named instruments only in version 1.** No automatic anchors.
  - **Selection anchor:** when the instrument was named.
  - **Price anchor:** the first usable quote at or after selection. If later than selection, both times are stored and the Readout says so. A later price is never shown as the price at selection.
- **Warning at selection (new, from M1 and M2).** When the named instrument is in a low-coverage cell, the record of the selection carries a coverage warning with the measured figure and its date range. Cells that warn in version 1: any leg more than 3 % from spot on SENSEX or more than 5 % on NIFTY; **any SENSEX instrument on the second expiry**; any instrument on a later expiry than the second (not measured). The warning never blocks a selection.
- **Facts stored per cycle:** bid, ask and mid for each leg, all from one chain run; the price-evidence and execution-status values (section 3); spot, IV and time to the contract's stop under the dated session rule; the change since the price anchor in price, spot and IV.
- **Movement test.** A change counts when the move in mid since the last emitted record is larger than the wider of the instrument's spread at that record and its spread now. For a spread, the legs' spreads are summed. It comes from the quote's own resolution; it is not a tuned number.
- **States.**
  - Detected: the price anchor.
  - Developing: each resolvable change in the same direction.
  - Changed: a resolvable change in the opposite direction.
  - `SUSPENDED_NO_QUOTE`: a cycle where any leg has no usable quote, or the chain run is missing. It returns to its earlier state at the next cycle with a usable quote on every leg. The two reasons (run missing; quote unusable) are stored apart.
  - Resolved: only at the contract's stop, the session's end, or the operator withdrawing the instrument.
- **Abstention.** A cycle with no usable quote is stored as itself. Nothing is filled from the last trade or carried forward.
- **Attribution to spot, IV and time:** Depth level only, labelled approximate, with the unexplained remainder shown.
- **Record and as-of rule:** as v0.3 sections 5 and 6 (every record holds only what was available when it was emitted; revised replays are separate records).

## 3. The fixed-leg premium data contract

| Item | Rule |
|---|---|
| Identity | (symbol, expiry date, strike, option type). A position is a fixed list of legs with side and quantity in lots. Lot size per contract and date from the exchange record, never assumed |
| Mark | Per leg, per run: bid, ask, mid, last price (stored, never used for cost), OI, IV, the run's id and timestamp |
| Usable quote | bid above 0; ask at or above bid; spread at most 4 ticks (0.20) or at most 5 % of mid; tick 0.05. A crossed quote or a missing side is not usable. The same rule as the expiry quote study and as M1 and M2 |
| Sides | Opening a short: the bid. Closing a short: the ask. Opening a long: the ask. Closing a long: the bid |
| Multi-leg | Every leg priced from the same run. One unusable leg means no price for the position on that run. The record keeps, per leg: lot size for the date, quantity, side, the bid and ask used, the run id and time, depth at the used level where known, costs, any assumed shortfall. It states that usable quotes on all legs of one snapshot do not show the legs could have been filled together |
| Price evidence | `INDICATIVE_QUOTE` (5-minute chain snapshot); `DEPTH_SUPPORTED` (tape depth covers the lots at the quoted levels); `TRADED_PRINT_ONLY` (history with trades and no quotes; never used for entry or close cost) |
| Execution status | `HYPOTHETICAL`; `RECORDED_FILL` (none exist until a ledger does) |
| Costs | A versioned cost table, read from the official schedules when written, never recalled |
| Session | The dated, contract-specific rule (`expiry_contract_stop`): 15:40 from 2026-08-03 to 2026-12-04; from 2026-12-07 expiring contracts stop at 15:30 and others trade to 15:45 |
| Abstention | A missing or unusable quote is stored as such. No carry-forward |

**Historical cohorts, labelled on every result**

| Cohort | Span | Holds | Permitted use |
|---|---|---|---|
| Q-A front expiry | 2026-08-24 onward, both indices | 5-minute quotes | Indicative-quote economics. Stated limits: last 30 minutes about 96 %; expiry day lower |
| Q-A second expiry, NIFTY | **From October 2026** | 5-minute quotes | Indicative-quote economics |
| Q-A second expiry, SENSEX | From October 2026 | 5-minute quotes, about 91 % complete and falling | **Flagged.** No pre-registered test rests on it until the cause of the unusable quotes is measured |
| Q-B | 2026-03-16 to 2026-06-03 | Quotes at a thinner cadence | As Q-A with the cadence stated. Structure coverage not measured |
| P | 2025-04-01 to 2026-05-07 | One-minute traded prices, no quotes | Price paths only (`TRADED_PRINT_ONLY`) |
| D-Live | From 2026-11-30 | Tick depth in the tape's strike window, front expiry | Depth-supported estimates; most days are reserved for one index until February 2027 |
| D-Archive | 2 Nov to 27 Nov raw recordings | Manifest done by the tape lane (13 Nov absent) | Not used until the depth check and backfill on free index-days is done |
| Reserved | Expiry days and their two control days, 2026-11-27 (NIFTY) / 2026-12-01 (SENSEX) to 2027-01-29 | — | Excluded from development |

## 4. What the operator is asked to decide

1. **Freeze sections 2 and 3 as SC-3 version 1 and the premium data contract version 1.**
2. **SENSEX second expiry:** allowed with the warning and flagged as a cohort (proposed), or excluded from version 1.
3. **The last 30 minutes and expiry day:** no special rule beyond abstention and the stated figures (proposed).
4. Optional, not a condition of the freeze: one counts-only read splitting the SENSEX second-expiry unusable marks into "no bid" and "spread too wide".

## 5. What a freeze does not do

It approves no build and no deployment. SC-1 and SC-2 freeze separately, after the parity check (M6), the wall-encounter counts (M5) and the as-of read. The consultant has not seen M2 or this candidate.
