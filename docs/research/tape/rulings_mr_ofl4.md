# Rulings, MR-OFL4 (flow-vs-book per wall; opened Fri 2026-11-06, updated Sat 2026-11-07)

Spec: `tape_live_flow_vs_book_spec_v0.1.md` (sha256 `d9e8222838bcd53c7336109273de1f3cf87972767471d56b34eafa5d9e8493e1`). Pre-registration v0.4 binding. Display only, never scored.

## Rulings (defaults applied until the operator says otherwise)

| ID | Ruling | Status |
|---|---|---|
| R-A | The live labeller joins tape rows to the live chain run, for display only. The scorer never reads `tape_live_*`. The v0.4 "scorer is the only join" rule governs evidence, not display. | Default applied; operator has not objected |
| R-B | HIT = CONC and THIN-ask at the wall (strike, leg); ABSORBED = CONC without THIN-ask; THINNING = THIN-ask without CONC; QUIET = neither, both measured. | Default applied |
| R-C | Lookback window (T-15 min, T] (cycles T-10, T-5, T). | Default applied |
| R-D | Writer host = production box, niced, `MemoryMax` set; needs an explicit ruling on the "no production-box test runs 08:30-15:40" rule before any L2 run during those hours. | **OPEN, needed before L2** |
| O-5 | `thin_evaluable` uses cycle-table columns only: sum of `minutes_present_5` over rows T-25..T (six bins, trailing 30 min) >= 20. `conc_evaluable` = at least 12 prior rows. No minute-level depth on the page. | Approved at the L0 plan |
| O-1..O-8 | Applied as approved at the L0 plan (see `docs/tape/L0_plan.md` on `tape/live-l0`). | Applied |
| O-9 | `services/tape_live/__init__.py` is not committed: `.gitignore:107` (`_*.py`) ignores it. Package loads without it. Fix owed: add `!__init__.py` after line 107, in a session allowed to edit `.gitignore`. | Operator will rule later |

## Results on record (L0, Local Windows, not the production box)

- Branch `tape/live-l0`, head `0a1c681` on `tape-staging` (per CC; `ls-remote` line not yet seen).
- Guards 12/12. Mutants 22/22 x5 with controls 12/12 x5 on the pre-final cli; final-code rerun stopped by host memory after 3 full reps and part of rep 4, 0 misses; **full 5 reps still owed**.
- Real-day gate PASS on 2026-11-04, 11-05, 11-06: replay byte-equal to offline, labels 300/300 per day, 0 differences, no `partial_cycle`. Peak working set 425 MB (11-05), 451 MB (11-06).
- `tests/run_offline.sh` 40 -> 42 steps; full suite owed on Linux after 15:45 IST.
- Rebuild cost: the 11-06 14:35 rebuild took 239 s here and may exceed one 5-minute cycle on the t3.small. Decision for L2 (options: extend token map in place via a `replay.py` change; label from pre-rebuild state; background rebuild while old state serves).

## Page (L1)

Lovable change set (`07665bd..4ea845f`): `src/pages/Tape.tsx`, `src/pages/TapeFlowBook.tsx`, `src/lib/tapeLabels.ts`, `tapeLabels.selfcheck.ts`, `tapeLabels.vectors.json` (17 cases), `tapeClient.ts`, `src/App.tsx` (lazy `/tape` route), `.lovable/north-star/north-star.md`. No dependency change. Page picks nearest expiry for wall matching (writer uses front expiry): **verify on real days**. Staging acceptance counts (page vs CC's L0 table): 11-05 SENSEX 7/5/27/87, 11-05 NIFTY 0/0/1/62, 11-06 SENSEX 0/0/30/72 (HIT/ABSORBED/THINNING/QUIET), NO_READ the remainder of 300.

## Discipline

Do not tune rules by what price did afterwards on days from 2026-11-05. Improvement this month is definition and legibility only; outcome-based changes are v0.5, tested after the scored sample.
