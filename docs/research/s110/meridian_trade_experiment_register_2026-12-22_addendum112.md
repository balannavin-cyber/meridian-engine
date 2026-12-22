<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-22_addendum112.md -->

# MERIDIAN TRADE experiment register — addendum 112 (Tue 22 Dec 2026, 06:50 IST, read from the clock)

**MP-1, the managed position: registered, built and tested. Not frozen, not run.**

Operator, 06:36 IST: "go managed". The definition is `meridian_trade_MP1_managed_position_v0.1_FOR_FREEZE_2026-12-22.md`, sha256 `3fa8a6704e5167ed45a929c38d06e343142501075bc262cc30df0d98cf8d871a`. The script refuses to run on any other text. It becomes a frozen test only by the operator's word, before the run.

| Field | Entry |
|---|---|
| ID | S110_MP1 |
| Mode | Exploratory, on the thirteen used weeks. File only: `runtime/s1/S1-paths-<INDEX>.json` and the margin lane's `L1_position_days.csv`. No database; no reserved day; no access-register entry is needed |
| Code | `run_mp1.py` (`MP1-v1`), `tests/test_mp1.py` (4 cells, 32 planted faults, all caught on Python 3.10) |
| Arms | STACK (the reference), ONE, ONE-H50, ONE-H75, ONE-R, ONE-H50-T, ONE-R-T: the definition, section 3 |
| Carry checks | The definition, section 4. Lines fixed before any result: R under 0.20; sold strike within half a day's move on a day that went half a day's move against it |
| Output | The printed report; `runtime/s1/MP1-<INDEX>-ledger.csv` (one row a held position and arm), stays on the box |
| Expectations | Nine, in the definition, section 8 |

## Build notes

1. Every arm is run through the existing ledger (`harvest.simulate`), so the order of tests and the fills are the ones in use since X1. A failed carry check is passed to it as an exit signal: seen at the check, acted on at the next checkpoint with usable quotes.
2. The run checks itself against the record before its tables may be used: STACK's totals by side, and every position under the base rules against the recorded 2 x stop, 13:30 arm.
3. Dry run on five planted weeks an index: the report runs end to end; in a calm planted week a 0.30-delta spread stands at R 0.51 at the first close and 0.21 at the close before expiry day, so the 0.20 line sits where an untroubled position is the night before expiry.
4. Found in the build: with a harvest at 50 % and the 2 x stop, a held position's premium left is always between half and twice its credit, so check 1 almost never fires beside a 50 % harvest. Check 1 is therefore its own arm (ONE-R), without a fixed harvest: it takes the premium when little is left for the risk, which is the same question asked another way.

## Not in this build

The spread sold one strike beyond the largest open-interest strike (addendum 111) on all thirteen weeks. It needs quotes at strikes that were never stored, so it is a database read outside market hours, to be defined and registered on its own. Section 6 of this run compares the two placements that are stored: 0.30 delta and below the Board's put wall, puts only, from 5 Oct.
