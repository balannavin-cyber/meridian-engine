<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum116.md -->

# MERIDIAN TRADE experiment register, addendum 116 (Thu 24 Dec 2026, 09:44 IST, read from the clock)

**MP-1P, the managed position with the next sale made on a pull-back: registered, built and tested. Not frozen, not run.**

Operator, 09:32 IST, after the discussion recorded in addendum 115: "If we agree on this, the first hing I would do is re-run the experiment with just this. Dont add more complication. Again, I emphasise that we should be looking to arrive at framework to understand the poitioning and base our additions, rolling, close on this, with spot in mind."

The definition is `meridian_trade_MP1P_pullback_v0.1_FOR_FREEZE_2026-12-24.md`, sha256 `36d80708924d95142b9d01ca03eacb4634942863f155db9bed5c32fa326ddfa8`. The script refuses to run on any other text. It becomes a frozen test only by the operator's word, before the run.

| Field | Entry |
|---|---|
| ID | S110_MP1P |
| Mode | Exploratory, on the thirteen used weeks. File only: `runtime/s1/S1-paths-<INDEX>.json` and the margin lane's `L1_position_days.csv`. No database; no reserved day; no access-register entry is needed |
| Code | `run_mp1p.py` (`MP1P-v1`), `tests/test_mp1p.py` (4 cells, 39 planted faults, all caught on Python 3.10 and 3.13). It imports `run_mp1.py` and changes nothing in it; `tests/test_mp1.py` still passes (32 of 32) |
| Arms | ONE-H50 (the reference, MP-1's arm), PB, NS, PB-NS: the definition, section 3 |
| The pull-back | The definition, section 4. The line, fixed before any result: half of one day's move back from the move's best point since the last sale on that side |
| Output | The printed report; `runtime/s1/MP1P-<INDEX>-ledger.csv` (one row a sale made or not made, by arm), stays on the box |
| Expectations | Eight, in the definition, section 7 |

## Build notes

1. Every position is managed once, by MP-1's own `manage` with the half-credit harvest; the four arms differ only in which of those positions are held. The reference arm is checked position for position against MP-1's own chain, and its totals against the MP-1 log of 23 Dec.
2. The index through an expiry is read from the stored paths of that expiry's positions. A stored path begins at its position's entry, so the series begins at the first entry of the expiry.
3. Dry run on six planted weeks an index: the report runs end to end; the record check and the 92-position check fail on planted data, as they should.
4. The stored files allow one entry a day, at 10:00. The pull-back is therefore judged once a day. A sale at the moment of the pull-back, at strikes chosen then, needs chain quotes from the database and is not part of this run.

## What is not in this run, by the operator's instruction

The straddle as the ruler, the no-loss leg, the other side, and any reading of positioning (addendum 115). One change only.
