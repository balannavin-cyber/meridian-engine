# MERIDIAN TRADE — Experiment register, addendum 13 (15 Dec 2026)

**Written:** 15 Dec 2026, 21:27 IST (engine lane, S110).

## 1. READ-1 frozen and registered

| Field | Entry |
|---|---|
| Ruling | S110-15-9: the operator's word "freeze", 15 Dec 2026, 21:26 IST |
| Frozen text | `claude/meridian_trade_READ1_information_value_study_v1.1_FOR_FREEZE_2026-12-15.md`, as written at 21:23 IST. The 21:09 text is superseded |
| Consultant | approved with four amendments (relayed 21:22 IST); all four are in v1.1 |
| Scope approved to run | **stage 0 only**, NIFTY first. No outcome is read in stage 0 |
| Standing | exploratory; used weeks; no trading rule can be validated by it; Q1-R reserved days untouched |
| Order | ahead of E1 to E4 and of any further put, call or hedge trigger. CO-1 closed as a failed mechanical overlay; its trigger is not retuned |

## 2. Stage 0, first step: the inputs as they are stored

Before any reading is coded, the engine reads the stored shape of each input instead of assuming it: the column names of the tables READ-1 uses, and the first and last date of each input (frozen text section 6, check 5). Read-only, through `bin/roq.sh`; column names, dates and counts only; every dated read stops before the index's first reserved day (NIFTY 27 Nov, SENSEX 1 Dec). No reserved day is read, so no access-record entry is needed.

Then, in order: the read-sheet module and its tests; the observation builder with decision times; the stage-0 runner; the one-row-per-hypothesis table, recorded here before stage 1.
