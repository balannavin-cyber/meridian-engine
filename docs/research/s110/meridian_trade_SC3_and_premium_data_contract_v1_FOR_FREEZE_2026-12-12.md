<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SC3_and_premium_data_contract_v1_FOR_FREEZE_2026-12-12.md -->
# MERIDIAN TRADE: SC-3 Premium Evolution v1 and Fixed-Leg Premium Data Contract v1

Written Sat 2026-12-12 08:13 IST (read from the clock) by the engine lane. Tags: S0, T1, T3.

**Status: FINAL TEXT FOR FREEZE. Not frozen until the operator's word is recorded at the end of this file.** The consultant recommended the freeze on 12 Dec 2026, subject to three textual clarifications; they are made here (section 2 "Movement test", section 5, and section 2 "Coverage disclosure"). Nothing in this file is built.

**This file is self-contained.** It does not depend on any draft. The drafts it came from (design v0.2 and v0.3 of 11 Dec; freeze candidates 1 and 2 of 12 Dec) are superseded by it for SC-3 and the premium data contract, and stay as history. After the freeze it changes only by a dated amendment at its end, on the operator's word.

**What a freeze of this file authorises: nothing but the design.** It does not authorise a build, a deployment, strategy testing, a backtest or a trade.

## 1. The evidence, and its limits

Unreserved history only: NIFTY 2026-08-24 to 2026-11-26, SENSEX 2026-08-24 to 2026-11-30. Result files: `meridian_trade_m1_coverage_result_2026-12-11.md`, `meridian_trade_m2_coverage_result_2026-12-12.md`, `meridian_trade_s0_reads_result_2026-12-12.md`.

| Measure | Result |
|---|---|
| M1, single legs with a usable quote, 09:15 to 15:29 | NIFTY within 3 % of spot: 96 to 100 %. SENSEX within 1 % and up to 3 days to expiry: 99 to 100 %; thinner with distance and with days to expiry |
| M2, fixed structures (two credit spreads, one iron fly; fixed at the day's first cycle), share of 5-minute marks with every leg usable from one chain run | Front expiry: NIFTY 99.4 to 99.5 %, SENSEX 99.4 to 99.6 % of formed marks. No mark with a leg row missing |
| M2, days with every scheduled mark complete (front expiry) | NIFTY 47 to 49 of 63; SENSEX 46 to 52 of 65, by fixture |
| M2, last 30 minutes before the stop (front expiry) | NIFTY 96.0 %, SENSEX 96.9 % |
| M2, second expiry | NIFTY 99.9 % of formed marks (from October). SENSEX 8 or more days to expiry: 7,122 of 7,854 formed marks (90.7 %); longest run without a complete mark 77 |
| SENSEX second-expiry diagnostic, 212,344 leg rows within 2 % of spot, 21 Sep to 30 Nov | Usable 91.0 % (Sep), 92.2 % (Oct), 92.8 % (Nov). The standing cause of unusable rows is the spread rule on legs 1 to 2 % from spot (14.1 %, 4.4 %, 10.9 %). A separate no-bid episode in October (20 % of rows with 11 or more days to expiry) is not yet traced to days or runs |
| History | The second expiry is absent from the chain table before late September 2026 |

**What this does not establish:**
- Quote coverage is not execution pricing. A usable quote passed a spread rule in a 5-minute snapshot. Nothing shows the legs could be filled, or filled together.
- The whole measured period ran under the 15:40 stop. It does not validate premium behaviour under the 15:30 expiry-contract stop in force from 2026-12-07.
- About a quarter of days have at least one incomplete mark. A historical lifecycle keeps its gaps and never interpolates through them.
- These measurements support Operator observation. They do not authorise strategy testing.

## 2. SC-3: Fixed-Instrument Premium Evolution v1

**What it reports:** how the market price of the same option, or the same defined spread, has moved since an anchor, beside spot, IV and time left. It reports the path. It does not say the move is meaningful, and it recommends nothing.

**Instrument.** Fixed by symbol, expiry, strike and type. A spread fixes every leg, with side and lots. It never rolls. A new strike is a new instrument.

**Anchors: operator-named instruments only.**
- **Selection anchor:** when the instrument was named.
- **Price anchor:** the first usable quote on every leg at or after selection. If it is later than selection, both times are stored and the Readout says so. A later price is never shown as the price at selection.

**Coverage disclosure at selection.** A description made after measurement. It never blocks a selection, and it is not a research eligibility rule.
- It is shown when the instrument falls in one of these cells: a leg more than 3 % from spot on SENSEX, or more than 5 % on NIFTY; any SENSEX second-expiry instrument; any expiry later than the second.
- **Where the cell was measured**, the disclosure states four things, taken from a versioned coverage table built from the stored M1 and M2 outputs and never restated from memory: the cell as measured (index, expiry rank, days-to-expiry group, distance group, and whether it is a single-leg or a fixed-structure figure); the sample period; the denominator (leg rows or formed marks); and the observed share. Example of the form: "SENSEX, second expiry, 8 or more days to expiry, fixed structures: 7,122 of 7,854 formed marks complete (90.7 %), 2026-08-24 to 2026-11-30."
- **Where the cell was not measured** (any expiry later than the second; any distance, period or session rule outside section 1), the disclosure says **"coverage unmeasured"** and gives no figure and no estimate. Figures from a neighbouring cell are not offered in its place.
- Every disclosure carries the line that the figures were measured under the 15:40 stop.

**Facts stored per cycle:** bid, ask and mid for each leg, all from one chain run; price evidence and execution status (section 3); spot, IV and time to the contract's stop under the dated session rule; the change in price, spot and IV since the price anchor.

**Session.** Marks are recorded up to the contract's actual stop under the dated, contract-specific rule. A stopped contract produces no further mark. There is no blanket suppression of the last 30 minutes or of expiry day: the suppression of pin and corridor interpretations late on expiry day (ADR-034) does not apply to recording valid option quotes.

**Movement test.**
- A change counts when the move in mid is larger than the wider of two spreads: the instrument's spread at the reference record, and its spread now. For a spread instrument, the legs' spreads are summed.
- **The reference record is the last emitted record that holds a valid price on every leg.** A `SUSPENDED_NO_QUOTE` record holds no price and is never the reference.
- **When one or more cycles without a valid price lie between the reference record and now, the new record stores the gap:** the number of cycles, the first and last cycle of the gap, and for each whether the chain run was missing or a quote was unusable. The Readout states the gap. **A change across a gap is described as a difference between two observations, never as a continuously observed move or trend,** and it does not extend a run of Developing records: the first valid record after a gap is marked `AFTER_GAP`.

**States.**
- Detected: the price anchor.
- Developing: each resolvable change in the same direction as the last, with no gap between.
- Changed: a resolvable change in the opposite direction.
- `SUSPENDED_NO_QUOTE`: a cycle where any leg has no usable quote, or the chain run is missing. The two reasons are stored apart. The situation returns to its earlier state at the next cycle with a usable quote on every leg.
- Resolved: only at the contract's stop, the session's end, or the operator withdrawing the instrument. Never by hindsight.

**Abstention.** A cycle with no usable quote is stored as itself. Nothing is filled from the last trade, carried forward or interpolated.

**Attribution to spot, IV and time:** Depth level only, labelled approximate, with the unexplained remainder shown.

## 3. Fixed-Leg Premium Data Contract v1

| Item | Rule |
|---|---|
| Identity | (symbol, expiry date, strike, option type). A position is a fixed list of legs with side and quantity in lots. Lot size per contract and date from the exchange record, never assumed |
| Mark | Per leg, per run: bid, ask, mid, last price (stored, never used for cost), OI, IV, the run's id, its observation time and its write time |
| Usable quote | bid above 0; ask at or above bid; spread at most 4 ticks (0.20) or at most 5 % of mid; tick 0.05. A crossed quote or a missing side is not usable. The rule is not loosened to improve coverage |
| Sides | Opening a short: the bid. Closing a short: the ask. Opening a long: the ask. Closing a long: the bid |
| Multi-leg | Every leg priced from the same run. One unusable leg means no price for the position on that run. Per leg the record keeps: lot size for the date, quantity, side, the bid and ask used, the run id and times, depth at the used level where known, costs, any assumed shortfall. The record states that usable quotes on all legs of one snapshot do not show the legs could have been filled together |
| Price evidence | `INDICATIVE_QUOTE` (5-minute chain snapshot); `DEPTH_SUPPORTED` (tape depth covers the lots at the quoted levels); `TRADED_PRINT_ONLY` (trades and no quotes; never used for entry or close cost) |
| Execution status | `HYPOTHETICAL`; `RECORDED_FILL` (none exist until a ledger does). A fill is a different kind of evidence, not a better quote |
| Costs | A versioned cost table, read from the official schedules when written, never recalled |
| Session | The dated rule table `expiry_contract_stop`: 15:40 from 2026-08-03 to 2026-12-04; from 2026-12-07 expiring contracts stop at 15:30 and other contracts trade to 15:45 |
| Abstention | A missing or unusable quote is stored as such. No carry-forward, no interpolation |

## 4. Historical cohorts, labelled on every result

Membership of the default research cohort is a statement about the data. It is not an authorisation to test.

| Cohort | Span | Operator observation | Default research cohort |
|---|---|---|---|
| Q-A front expiry, both indices | 2026-08-24 onward | Yes | Yes, with gaps kept and the old-stop limit stated |
| Q-A second expiry, NIFTY | From October 2026 | Yes | Yes |
| Q-A second expiry, SENSEX | From October 2026 | Yes, with the coverage disclosure | **No**, until its quote quality is understood |
| Q-B | 2026-03-16 to 2026-06-03, thinner cadence | History only | Not until its structure coverage is measured |
| P | 2025-04-01 to 2026-05-07, traded prices only | History only | Price paths only (`TRADED_PRINT_ONLY`) |
| D-Live | Tick depth from 2026-11-30, tape strike window, front expiry | Yes, where depth exists | Few unreserved days before February 2027 |
| D-Archive | Raw recordings 2026-11-02 to 2026-11-27 (13 Nov absent) | — | Not until the tape lane's depth check and backfill on free index-days |
| Reserved | Expiry days and their two control days, from 2026-11-27 (NIFTY) and 2026-12-01 (SENSEX) to 2027-01-29 | Live observation is not a study read | Excluded from development |

**Named data-integrity items, kept as gaps and never filled:**
1. **2026-10-21:** a trading day (the exchange's 2026 holiday list does not include it) with no chain, per-strike gamma or per-cycle history rows for either index. Cause not yet read.
2. **October 2026, SENSEX second expiry:** an episode of rows with no bid at 11 or more days to expiry. Days and runs not yet identified.

## 5. The record, the as-of rule and the quality tests (normative; stated here in full)

**5.1 The record.** One append-only table. A row is never updated or deleted. Abstentions and suspensions are rows too. Each row holds:
- identity: situation id; contract name and version (`SC-3 v1`); symbol; expiry; the instrument's legs;
- state and link: the state; the previous record of the same situation; the reference record used by the movement test;
- clock and lineage: emission time; the chain run id, its observation time and its write time; the versions of the rules used (usable-quote rule, session rule row, cost table, coverage table); the code version;
- facts: the stored figures of section 2, unrounded, including any gap;
- evidence status: for each optional source, one of present, absent, stale;
- Readout: text made from the stored facts by a fixed, versioned template. No generated commentary in version 1.

**5.2 The as-of rule.** Every emitted record contains only evidence that was available when it was emitted, and a replay keeps the same boundary.
- Each input carries two times where they differ: when it was observed, and when it became available (the row's write time). Measured 12 Dec 2026: the chain table carries a write time (`created_at`).
- A record stores the source run ids, the rule versions and the input figures actually used.
- A recomputed input never replaces what was seen. If a later recalculation of a past day differs, it is written as a separately identified **revised replay**, linked to the original. The original is untouched.
- A replay of history made before a write time existed, or under an assumed delay, says so in every record it writes and is never presented as the original as-seen record.

**5.3 The quality tests.** Fixed before any evaluation:
1. Every stored fact reproduces from the stored inputs.
2. No record was emitted on a stale or missing essential input.
3. Every abstention and suspension has a reason.
4. A replay of a past day yields the same records.
5. Temporal causality: no record uses an input whose availability time is after the record's emission time.
6. Source consistency: every input of one record comes from the same chain run, or the difference is stored.
7. Idempotence: running the engine twice over the same inputs writes no second record and changes none.
8. Honest missing data: a missing cycle, a missing leg or an unusable quote appears as itself; it is never filled, carried forward or dropped.

## 6. Out of scope for version 1

Automatic anchors; rolling instruments; generated commentary; any indicator, dashboard, recommender, strategy or trade automation; any use of SENSEX second expiry in a default research cohort; any test on reserved days.

## Freeze record

Not frozen. (The operator's word, with date and time read from the clock, is entered here.)

## Amendments

None.
