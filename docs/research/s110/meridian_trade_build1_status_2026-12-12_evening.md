# MERIDIAN TRADE build 1: state at Sat 12 Dec 2026, evening

Engine lane. Stamp from the operator's last paste: box clock 13:51 UTC (19:21 IST). `main` at `e9437ca` on origin, Local and the production box.

## 1. Stages

| Stage | State | Evidence |
|---|---|---|
| 1 Pure module and tests | Closed | PR #41; box `SITUATIONS PREMIUM PASS`; `IMPORT PURITY ALL PASS` |
| 2 Database objects, lot sizes, charges | Closed | Operator read-backs: 7 objects; service_role limited by file 1b; 2 lot rows; 9 charge rows |
| 3 Replay, 10 index-days | Closed | PRs #42, #43; `claude/meridian_trade_build1_stage3_replay_result_2026-12-12.md` |
| 3 Independent check (consultant's condition, ruling S110-C4) | Passed | PR #44; 20 of 20 files `all_match: true`, `rc=0` |
| 4 Live emitter, wired off | Closed as built | PR #45; box: six suites pass; runner line 87 `SITUATIONS_EMITTER_ENABLED: bool = False` |
| 4b Emitter switched on | Not started | Operator's word; a Q1-R free day; an instrument the operator names |
| 5 Five sessions of monitoring | Not started | |
| 6 Board page | Not started | Separately approved |

## 2. Independent check, figures (computed from the pasted output)

- 1,520 cycles compared (20 files of 76). Mismatches: 0 on leg row present, bid and ask, run identity, usable-quote rule, net mid, spread, state label, reference.
- Leg rows stored after their grid point: lowest 6.4 s, highest 18.7 s across the 20 files; medians 7.6 to 8.1 s. Cycles whose rows were stored at or after the next grid point: 0. Rows stored before their own timestamp: 0.
- What the check cannot see: a wrong value stored by the capture itself.

## 3. What the emitter has not been shown to do

It has never read or written the real database. Its reads (chain head, instruments, stored rows, stop row, chain window) and its insert run for the first time when it is called on the box. The tests drive `plan()` against a fake table only.

## 4. Open items

| # | Item | Owner |
|---|---|---|
| 1 | Name the first instrument and the switch-on day (engine recommends NIFTY, Wed 16 Dec) | Operator |
| 2 | Confirm NIFTY 16 Dec and SENSEX 14 Dec are Q1-R free (added to the guard list in PR #45) | Operator |
| 3 | Test-only patch: Readout cell C17 fails cleanly (sha256 `74abdc9b874d14ec8c250ba313dbbcd1bbb7bb3c9a667fdc4f0c05465842b954`) | Operator applies |
| 4 | A verifier for LIVE rows (the replay verifier reads a file; the live one must read the table) | Engine, before switch-on |
| 5 | Rule cards for `situation_records` | Engine, with switch-on |
| 6 | Coverage rows (`premium_coverage_cells`) from this morning's M2 read | Engine |
| 7 | SENSEX lot 20 to 25 for January 2027 expiries: exchange circular not seen | Engine to verify |
| 8 | Consultant's answers on readings I-1 to I-4, the side rule and the cost table | Consultant |

## 5. For the session-close register (not yet in git)

1. New database objects must revoke `service_role` by name; the scratch rehearsal must carry the platform's default grants (found at stage 2).
2. The box runs Python 3.10.12; patches are run on the oldest interpreter available and syntax-checked against 3.10 before delivery (found at stage 3).
3. `.gitignore` `_*.py` swallows package markers; negate by path (found at stage 1).
4. A cell that crashes hides which named cell a mutant breaks; cells use `find`, not `index` (found at stage 4).
5. The ten replay index-days (19, 20, 23, 25, 26 Nov 2026, both indices) are "seen" for SC-3 movement behaviour and may not be the test set of a later significance rule (ruling S110-C3).
