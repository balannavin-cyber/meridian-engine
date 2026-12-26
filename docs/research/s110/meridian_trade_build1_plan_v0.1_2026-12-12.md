<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_build1_plan_v0.1_2026-12-12.md -->
# MERIDIAN TRADE, first build: the situation record and the Premium Evolution engine (PLAN v0.1)

Written Sat 2026-12-12 17:31 IST (read from the clock) by the engine lane. Tag: T1 (Operator understanding), with S0 parts.

**Status: a plan for the operator's approval. Nothing is built. No stage starts without the operator's word.** It implements only what is frozen: SC-3 Premium Evolution v1 and the Fixed-Leg Premium Data Contract v1 (document id `e44d7316-75a3-4b84-b81b-2a6944479ebb`, frozen 12 Dec 2026 08:23 IST). It also builds the append-only record that SC-1 and SC-2 will later write to, because the frozen text defines that record. SC-1 and SC-2 engines are **not** in this build.

Basis: the engine repository at `main` `083fcfe`, read on 12 Dec.

## 1. What the operator gets at the end of this build

- He names an option or a defined spread (one SQL call). From the next 5-minute cycle the system writes one record per cycle for it: the quotes of every leg from one chain run, the state (Detected, Developing, Changed, `SUSPENDED_NO_QUOTE`, Resolved), any gap, and a fixed-template Readout sentence.
- One view shows the latest record and the day's history for each named instrument.
- The same code replays any past unreserved day and yields the same records.
- **Not in this build:** a Board page (stage 6, separately approved); automatic anchors; costs and position economics beyond what the record must hold; SC-1; SC-2; any strategy test.

## 2. The pieces

| # | Piece | Where | Notes |
|---|---|---|---|
| P1 | **Pure state machine**: usable-quote rule, mark assembly for a fixed list of legs, movement test with the reference record and gaps, states, Readout templates (versioned) | New package `merdian_compute/situations/` (`record.py`, `premium.py`, `readout.py`) | Standard library only, no environment, no network, like the rest of `merdian_compute`. The same functions serve live emission and replay, so there is one implementation of each rule |
| P2 | **Database objects** | New `sql/` files, each reproducing its object in full, with COMMENT and GRANT as live statements | Listed in section 3 |
| P3 | **Emitter**: `emit_situations_local.py <run_id>` | Repository root, beside the other per-cycle writers | Reads the active instruments of the run's index, the chain rows of the legs (by `run_id`, strike and type: an indexed read of a few rows), runs P1, appends records. Wired into the runner as one non-fatal step per index after the chain run, behind a flag that is off by default, as the per-cycle history writer was. `ExecutionLog` with an exact expected count: one record per active instrument per cycle |
| P4 | **Replay**: `replay_situations.py --day … --instrument …` | Repository root | Reads history through `merdian_ro`, runs P1, writes to files, never to the live table. A comparison mode checks stored records against a replay |
| P5 | **Operator's handle**: SQL functions to name and to withdraw an instrument, and a read view | Database | Section 3 |
| P6 | **Coverage table** for the disclosure at selection | Database, versioned | Built from the stored M1 and M2 outputs. Register item D3 |
| P7 | **Tests**: cells and mutants in the repository's existing form | `tests/test_situations_premium.py` and a mutants list | Section 5 |

## 3. Database objects (all new; none alters an existing table)

| Object | Purpose | Key points |
|---|---|---|
| `situation_instruments` | One row per named instrument: index, the fixed list of legs (expiry, strike, type, side, lots), selection time, who named it, withdrawal time | Rows are never edited; a withdrawal sets one column once. The selection anchor of the contract |
| `situation_records` | The append-only record of section 5.1 of the frozen text | **A trigger refuses UPDATE and DELETE for every role.** One unique key (situation, cycle, record kind) makes a second run of the same cycle write nothing (idempotence). Columns for identity, state, links (previous record; reference record), clocks (emission time; run id, run time and write time of the chain run), rule versions, code version; facts and gap as JSON; evidence status; Readout text. `written_at` set by the database |
| `premium_coverage_cells` | The versioned coverage table: cell, period, denominator, observed share, source measurement | Filled once from the M1 and M2 result files; a cell that was not measured has no row, and the disclosure then says "coverage unmeasured" |
| `contract_lot_sizes` | Lot size per index and date range, from the exchange record | Decision 4 below |
| `situation_select_instrument(…)`, `situation_withdraw_instrument(…)` | The only way rows enter `situation_instruments` | Validate the legs against the strike grid of the latest run; write the coverage disclosure into the first record |
| `v_situation_latest`, `v_situation_day` | Latest record per active instrument; today's records in order | Read-only views for the operator and, later, the Board |
| Four rule cards in `data_contracts` | Presence and freshness of `situation_records` per index, judged only when an instrument is active | A table with no active instrument must read as not expected, never as missing |

Access: row-level security on every table; `anon` and `authenticated` revoked by name; select for `merdian_ro` and the Board's read role only; insert by the service role through the emitter and the two functions. Stated in each file and read back after each apply.

## 4. How the frozen rules map to checks (each is a test cell; what would make it fail is the rule being broken)

| Frozen rule | Check |
|---|---|
| Every leg priced from the same run | A cell where one leg's row comes from another run must yield no price |
| Usable quote: bid above 0; ask at or above bid; spread at most 0.20 or 5 % of mid | Boundary cells on each side of each limit; crossed and missing sides |
| Price anchor is the first usable quote at or after selection; both times stored | A selection during a suspension: the anchor is later, and the Readout says so |
| Movement test against the wider of two spreads; the reference is the last record with a valid price | Cells at the threshold; a suspension record is never the reference |
| A change across a gap is `AFTER_GAP`, never Developing | A run of suspensions between two valid marks |
| `SUSPENDED_NO_QUOTE` keeps "run missing" apart from "quote unusable" | One cell each |
| Resolved only at the stop, the session end or withdrawal | A day ending in suspensions does not resolve early |
| The dated session rule | Expiry-day instrument stops at the contract's stop; a non-expiring one continues to the session end; both regimes (15:40 and 15:30 / 15:45) |
| Nothing filled, carried or interpolated | A property test: no price in any record that is not in its source rows |
| **As-of / temporal causality** | **Prefix test: the records for cycles 1 to n are identical whether or not cycles after n exist in the input.** This is the lookahead control of rule 0a, written as an assertion, not a comment |
| Idempotence | Running a cycle twice writes no second record |
| Reproducibility | A replay of a stored day equals the stored records |
| Honest missing data | A missing cycle and a missing leg each appear as themselves |

Each rule above has at least one mutant (the rule deliberately broken in the source) that its cell must catch.

## 5. Stages; each returns to the operator before the next starts

| Stage | Work | Where it runs | Done when |
|---|---|---|---|
| 1 | P1 and P7: the pure module, cells and mutants | Local only; no database, no box | The suite passes on Local **and** on the box's Python (the 12 Dec encoding failure is the reason for both); PR merged |
| 2 | P2, P5, P6: DDL, functions, views, coverage rows | Rehearsed on a scratch Postgres by the engine; applied by the operator | Read-backs equal the rehearsed ones; a refused UPDATE and DELETE shown; rule 26 grants read back |
| 3 | P4: replay of five unreserved days, two fixed structures and two single options per index, chosen by a rule written before the run | Local, through `merdian_ro`; no live write | The eight quality tests of the frozen text pass. **Prediction written before the run:** the share of suspended marks for the front-expiry structures falls within the M2 range (0.4 to 0.6 % of marks, more in the last 30 minutes). A result outside it is reported, not adjusted |
| 4 | P3: the emitter, flag off; then on for one instrument named by the operator | Box, installed after 16:30 IST on a weekday or at a weekend (capture-path rule); `ulimit` applied to any suite | One full live session: one record per cycle, zero step failures, cycle time of the step measured; the day replayed and equal to what was stored |
| 5 | Five live sessions of monitoring | Box | No missed cycle unexplained; the rule cards read correctly on days with and without an active instrument |
| 6 | Board: Readout, Detail, Depth for Premium Evolution | Staging first | **Separately approved; not part of this plan's approval** |

Rollback at every stage from 4: the runner flag off (the step is skipped; nothing else changes). The tables stay; records already written are kept.

## 6. Reserved days (Q1-R)

The emitter runs on every trading day, reserved or not: the frozen cohort table says live observation is not a study read. **The engine's own verification reads** of `situation_records` return counts, states and times only on a reserved index-day, and values only on a free one; each is entered in the access register first. Stage 3's replay uses unreserved days only. Stage 4's first live session is chosen to be a free day for the instrument's index.

## 7. Decisions the plan needs from the operator

1. **Approve the plan**, or return it with changes.
2. **When stage 1 starts.** The framework allows two active increments. Increment 1 (morning automation) closes after five clean mornings, Fri 18 Dec at the earliest; increment 2 closes when SC-1, SC-2 and the readiness matrix are frozen, Wed 16 Dec at the earliest. The engine's proposal: this build is **increment 3** and stage 1 starts when the first of those two closes. Stage 1 touches no production system, so the operator may instead rule that it starts now; that is his call, not the engine's.
3. **Costs.** The frozen contract names a versioned cost table. For observation the record needs only quotes; costs matter for position economics, which is a later slice. Proposal: the table is created empty in stage 2 and records say "costs: not provided"; the cost schedule is read from the official sources when the Lab slice is planned.
4. **Lot sizes.** They must come from the exchange record, per date. Proposal: the engine reads the current NSE and BSE contract specifications from the exchanges' own pages at stage 2, shows the operator the source and the values, and he confirms before they are stored.
5. **Who may name an instrument:** the operator only, through the function, in version 1 (proposed).

## 8. Items from the deferred register that this plan takes up

| Register item | Here |
|---|---|
| D3 coverage table | P6 and stage 2. The first NIFTY M2 piece is re-run to a file before the table is filled |
| D7, D8 the two named data gaps | The replay's day list excludes 21 Oct; the October SENSEX second-expiry days are not used |
| D1, D2 (label expiry column; visibility check) | Not here: they belong to the SC-2 plan |
| D24 (gross-pin history) | Not here: SC-1 plan |

## 9. What this plan does not establish

- That one chain run per cycle is always complete for a second-expiry leg (the second expiry has its own run id; the emitter finds it by index and cycle time, and a missing run is a suspension with its reason).
- The step's cost on the box in a live cycle. The read is a few indexed rows per instrument; it is measured in stage 4, not assumed.
- Anything about executable prices. The record holds indicative quotes, labelled so.
- Documentation: each stage's close updates the System Map, the Topology and the reference file, with the System Map correction already owed (register item D18).
