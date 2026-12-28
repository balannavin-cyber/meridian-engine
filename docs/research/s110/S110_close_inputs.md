<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/S110_close_inputs.md -->

# S110 close inputs (engine lane, the hub)

Written Mon 28 Dec 2026, 10:27 IST (clock read), on the operator's instruction of 10:24 IST: "read doc protocol and EOS close. Create, update docs as per protocol".

**The operator has not said that the session closes.** This is the documentation of S110 to a stated cut-off, by Doc Protocol v5.1 Rule 3 and the `doc-close` skill's order. Work after the cut-off is added before the close branch is merged, or is closed under S111 (v5.1, session numbering).

## 1. Cut-off, and how far this close can be trusted

| Item | Value |
|---|---|
| Session | S110, Mon 7 Dec 2026 to the cut-off |
| Cut-off | `meridian-engine` `main` at **`3eaa9cb`** (PR #175), Mon 28 Dec 2026 10:24 IST |
| Merges in the session | **155** merge commits after the S109 close `3291737`: PR #19 to PR #175 (counted from `git log --merges`) |
| Files added in the session | 819 paths (`git log --since=2026-12-06 --diff-filter=A`), of which 42 top-level `run_*.py` and 84 `tests/test_*` |
| Built from | The four hand-over files of 21 and 23 Dec (which this file replaces as the entry point but does not restate); the 126 register addenda and 38 access addenda in git; the lanes' files in git; the engine's working record of 24 to 28 Dec |
| **Not re-read** | The chat of 7 to 19 Dec (the hand-over's own caveat stands: its sections for those days are "from summary"). Marketview's live commit and bundle. The box's deploy commit after `608a53e` (read 08:21 IST 28 Dec). The order-flow lane's OFL10 close inputs and the retail lane's S14 close (intake I-006 §3) |

A register row in this close is a pointer to its home document. A fact that could not be checked against a file is marked "from summary" or left out.

## 2. What S110 was

1. **MERIDIAN TRADE research**, registered experiment by experiment (126 addenda; index `S110_experiment_register_DIGEST.md`): stops and harvest (X1, PA-1, CO-1, CARRY-1, PIN-1, LIFE-1, S1, S2), entry rules (ENTRY-1, RAND-1, SX-DIAG), position management (PM-1 stages 0 to 2), the index's own candles (SPOT-1, SPOT-1b), the first 45 minutes as an entry side (OPEN-1, OPEN-1R, OPEN-1X: MIXED on the unseen year), gamma sign and the Open Read (OPEN-1G, OPEN-READ-1: MIXED), READ-2, the managed position and pull-back tests (MP-1, MP-1P, MP-1PM), the entry-time map (ET-1), and **DIM-1**: every reading MERIDIAN held at the sale against the stops. **DIM-1 found one lead among 66 readings: the index's place in its ten-session range (P9).** Nothing from gamma, open interest, the Board, volatility, futures or breadth passed (addendum 125). **DIM-1R** (P9 on four lines) is built and on `main`; **not frozen, not run** (addendum 126).
2. **Hub work.** ADR-034 accepted (10 Dec); the wall-window switches ruled for 15 and 17 Dec; the morning automation (Kite callback, readiness cron); the margin lane opened and made dormant (MG1); the fix lane opened (19 Dec) and its scope ruled (26 Dec); the data lane opened (24 Dec) and nine gates ruled on; the `/tape` operator view (20 Dec); PK Protocol v1.2 adopted (26 Dec) and the PK prune (1,301,728 of 2,000,000, 65.1 %, read 28 Dec 10:26 IST).
3. **Q1-R held throughout.** No reserved index-day was read for research. 38 access entries (index `S110_q1r_access_record_DIGEST.md`).

## 3. Findings the registers now carry

| Finding | Home |
|---|---|
| The vendor's gamma is solved on spot plus about 10 % a year, not on the forward the prices imply. The stored V2 net is tilted by 2.7 to 4.4 % of gross, and its sign is not reliable under about 8 % of gross | `docs/research/data/DATA_register.md` TD-DATA1-NEW-13, -14; AR D.65.18 |
| Fyers fills quiet minutes with a copy of the last bar (42.6 % of pulled bars have no volume) | TD-DATA1-NEW-8; AR D.65.19 |
| Gamma rows are stored about five minutes after the quotes of the same run | register addendum 75; TD-S110-NEW-5 |
| The index is not captured from 15:15 to 15:30 | addendum 71; TD-S110-NEW-3; ENH-155 |
| On random data of the same size about 27 of 279 cells earn a one-index lead | addendum 81 |
| An in-sample effect found among many cells was six to eight times larger per entry than on unseen data | addendum 94; AR D.65.11 |
| A Dhan `401` can mean a lapsed data-API subscription, not a bad token; chain capture failed 08:30 to 09:10 IST on 28 Dec | access addendum 38; TD-S110-NEW-10; AR D.65.21, D.65.22 |

## 4. State at the cut-off

| Item | State |
|---|---|
| `main` | `3eaa9cb`. This close is on branch `engine/s110-close`, cut from it; **no code is in the close** |
| Box | Deploy tree at `608a53e` when last read (28 Dec 08:21 IST). Nothing of the engine's is running |
| Waiting on the operator | The DIM-1R box test after 15:40, then his "freeze"; the data lane's table (`DATA1_step5_table_PROPOSED.sql`) after 15:40 |
| Waiting on lanes | Data: June 2025 build twice, checks A1, A2, A4, B, C, D, then W1. Fix: afternoon FX-12 window after 15:42; `box_x5.sh`; the seeder; Muhurat 2027; FX-24; FX-65 material. Order-flow: FX-01 box gate and install after 16:10; then the FX-38 pull request. Futures: first live verdict with unanswered minutes this evening; the docstring's "17" |
| Owed by the engine after this close | FX-65 ruling; FX-22 SENSEX 27 and 30 Nov V2 backfill (dry-run output not yet received); the proposal that MERIDIAN computes its own gamma on its own forward (ENH-158); DIM-2; the P9 test on the older year; the margin readings of 29 and 31 Dec (TD-MG1-NEW-1); FX-03 and FX-16 are with the operator |

## 5. What this close files

| Step (`doc-close` order) | Filed |
|---|---|
| 0 Intake | `docs/registers/intake/I006.md`: MG1, FOI3, FOI4 taken; OFL10 and retail S14 named and **not read** |
| 1 ADR, Decision Index | ADR-034 indexed (ACCEPTED 2026-12-10); next free `ADR-035+`. No new ADR |
| 2 `tech_debt.md` | TD-S110-NEW-1 to -13; TD-MG1-NEW-1 to -6 and TD-FOI3-NEW-1 as pointer rows; TD-S109-NEW-14 closed |
| 3 Assumption Register | §D.65, 24 rows |
| 4 Enhancement Register | ENH-153 to ENH-158 minted; next free ENH-159 |
| 5 `CURRENT.md` | S109's block moved to `CURRENT_history.md` byte for byte; S110's block written |
| 6 `session_log.md` | One entry; the S100 entry rolled to history |
| 7 `merdian_reference.json` | `_s110_addendum`; v87 to v88 |
| 8 `CLAUDE.md` | Footer v1.82 to v1.83; **no rule changed** |
| After | `STREAMS.md` v0.9; System Map and Data Inventory §S110 notes; `runbook_update_dhan_token.md`; three digests |

## 6. For the next session's prompt

1. Read `CLAUDE.md`, `CURRENT.md`, this file, then register addenda 125 and 126 and access addendum 38.
2. All standing rules of the hand-over file, section 8, apply unchanged. Added on 28 Dec: nothing that can be run is put before the operator unless it is meant to be run; an alert the operator says he has not seen before is treated as a fault until a read shows otherwise.
3. First action: whatever section 4 shows as due.

## 7. Project knowledge (step 10; done after the merge, from merged `main`)

`knowledge_size` 1,301,728 of 2,000,000 (65.1 %), 132 documents, read 28 Dec 10:26 IST. Under the 85 % prune line.

- **Upload after the merge** (delete the old copy first where the path exists): `CURRENT.md`, `claude/session_log.md`, `tech_debt_LATEST.md`, `MERDIAN_Assumption_Register.md`, `MERDIAN_Enhancement_Register_LATEST.md`, `MERDIAN_Decision_Index.md`, `merdian_reference_LATEST.json`, `CLAUDE.md`, `CLAUDE_history.md`, `STREAMS.md`, `MERDIAN_System_Map.md`, `MERDIAN_Data_Inventory.md`; new at `claude/`: this file, the three digests.
- **May leave PK once this close is on `main`** (each is in git; the standing approval of 26 Dec covers the engine's own files): the four hand-over files; register addenda 114, 119, 122, 123; access addendum 37; the 15 rulings files of 10 to 16 Dec (the digest replaces them; v5.1 Rule 15(b) keeps the current session's rulings, so they go at the S111 close unless the operator says sooner).
- **Stay:** the pointer `claude/PK_INDEX_engine.md` (to be updated with every move), the PK protocol, DIM-1 and DIM-1R definitions, CTX-1, the strategy architecture v1.4 with A1, the governing framework, ADR-034.

## 8. Proposed, not made: lines for `CLAUDE.md` (the operator rules)

1. Anti-pattern: a column aliased `t` in a query passed to `replay_situations.psql_json` returns text (TD-S110-NEW-2).
2. Anti-pattern: calling an alert routine from a reading of the code, when the operator has not seen it before (AR D.65.21).
3. Rule 0, a fifth clause: a stamp in a record is read from the clock (AR D.65.3).
