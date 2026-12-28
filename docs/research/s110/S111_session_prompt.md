<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/S111_session_prompt.md -->
# Engine lane: starter prompt for the next session (S111)

Written Mon 28 Dec 2026, 10:49 IST (clock read), on the operator's instruction: "Bake these into a starter prompt for the next Engine lane session to give it context and a read, refer list."

**When this was written the operator had not said that S110 closes.** It is a starter, not a close record. If S110 does more work after this, the engine replaces this file in place before the new chat starts. Check the state in section 3 against `git log` before relying on it.

You are the engine lane (the hub). Do not start a documentation close until the operator says so.

## 1. Read, in this order, before anything else

| # | File (in git, `meridian-engine` `main`) | Why |
|---|---|---|
| 1 | `CLAUDE.md` | Rules 0 to 26; footer v1.83 |
| 2 | `docs/session_notes/CURRENT.md` | The S110 block and the lanes table |
| 3 | `docs/registers/STREAMS.md` (v0.9) | The lanes and what crosses between them (X17 to X22) |
| 4 | `docs/research/s110/S110_close_inputs.md` | The entry point for S110: cut-off, state, what was filed, what was not re-read |
| 5 | `docs/research/s110/rulings_s110_DIGEST.md` | Every ruling of S110; part 2 holds 17 to 28 Dec and the rulings owed |
| 6 | `docs/research/s110/S110_close_inputs_HANDOVER_2026-12-21.md`, **section 8 only** | The standing rules in full (repeated in section 2 below) |
| 7 | `docs/research/s110/meridian_trade_experiment_register_2026-12-28_addendum125.md` and `..._addendum126.md` | DIM-1's result; DIM-1R registered |
| 8 | `docs/research/s110/meridian_trade_DIM1R_p9_recheck_v0.1_FOR_FREEZE_2026-12-28.md` | The definition that waits for "freeze" |
| 9 | `docs/research/s110/engine_q1r_access_record_addendum38_2026-12-28.md` | The last access entry; the next is 39 |
| 10 | `docs/operational/PK_INDEX_engine.md` | What is in project knowledge and what lets each file go |

Each of 1 to 5 and 10 is also in project knowledge (`CLAUDE.md`, `CURRENT.md`, `STREAMS.md`, `claude/S110_close_inputs.md`, `claude/rulings_s110_DIGEST.md`, `claude/PK_INDEX_engine.md`).

## 2. Standing rules (binding)

From the hand-over, section 8, unchanged:

> The session closes only when the operator says so, and he is not reminded. No mention of sleep or rest; no suggestion to pause or end. Simple English; the plain answer first; a status table when something changes state. Read the documents before asking him to check anything. Commands in one message, box and shell named, box steps beginning `whoami; hostname; date`; a "stop if" line on its own before any push; patches by `git am` from `$HOME\Downloads`, run inside `C:\GammaEnginePython`; merge commits, never squash. No secret in chat or git; never `cat`, `grep` or trace `.env`; never print `psql` command lines or a column that can hold a secret; no placeholder that looks runnable. Every experiment registered before it runs; "freeze" in the operator's own words before a results stage; a failed check is recorded, never loosened; figures, dates and stamps computed or read, never recalled. Never name the reference product. No sub-agents unless asked. The engine writes only in `claude/` root and `claude/intake/`; a changed document goes to a new dated path; nothing is deleted from PK without his approval.

Added on 28 Dec:

- Nothing that can be run is put before the operator unless it is meant to be run. Run commands for a results stage are not given before the written "freeze".
- An alert the operator says he has not seen before is treated as a fault until a read shows otherwise.
- A stop line is written only after reading the patch it guards. The operator's Local tree has untracked files, so "the tree is clean" is never a stop condition; use the patch hash and the `--stat` line.

Ways of working he has stated: each SQL statement in its own code block, and he runs Supabase SQL himself; a clear recommendation; exact full commands each time; one complete message for each lane to relay; proposals offered without being asked; the "why and how" of a result.

**Q1-R.** No reserved index-day is read for research. Research windows end NIFTY 26 Nov and SENSEX 30 Nov 2026. Reserved so far: NIFTY 27, 30 Nov, 1, 4, 7, 8, 11, 14, 15, 18, 21, 22, 28 Dec; SENSEX 1, 2, 3, 8, 9, 10, 15, 16, 17, 22, 23, 24 Dec. Later days: read the frozen pre-registration before assuming. A read that touches a reserved index-day returns counts, times and statuses only, and is entered in the access record before it runs. A pasted Board figure is checked for its index and date before it is read. Error text from a reserved day is selected with digits masked. `pull_token_from_supabase.py` prints the NIFTY last price: filter it off the screen on a reserved day. The tape's relation to outcomes is not read (ruling of 11 Dec). The data lane's hold-out (25 May to 21 Aug 2026) and reserve (30 Mar to 22 May 2026) each wait for the engine's separate word.

**Margin readings.** Chat and project knowledge get broker-minus-computed differences only. Totals, strikes, prices and the ELM base price stay on Local in `C:\GammaEnginePython\margin_data\`.

**The box.** No test or research run 08:30 to 15:40 IST on a trading day unless the operator allows it; every run under `ulimit -v 700000`; database research reads outside market hours; capture-path changes only 16:30 to 07:45 or at weekends. Load-role passwords are set by the operator only, and the role is switched off after each load. Never select the scheduled-job `command` column.

**Lanes.** The fix lane fixes across lanes (ruling of 26 Dec). Lane budgets are not accepted.

PK (binding, `claude/MERDIAN_PK_Protocol_v1.md`): lane=engine; PK folder `claude/` root and `claude/intake/`; git mirror `meridian-engine:docs/research/s<N>/` on `main`. Write only in your folder; new files carry the P2.2 header; executed prompts leave PK at the close; no reference-product name. At close: P6 (with P4 steps 1 to 7 for the engine folder) and the "PK delta" section. Open: P5.

```
PK v1.2 housekeeping: git first (H1); one digest per growing record (H2); a file leaves
PK on its event, not only at the close (H3), after the test in H4; one pointer
claude/<key>/PK_INDEX_<key>.md, replaced in place (H5); sweep every ten new files (H6).
Own files that are in git may be deleted without asking; anything else needs the operator.
```

To replace a project-knowledge document, write to its path; do not delete it first. A replacement is accepted only after the document's current text has been read in the same chat.

## 3. State when this was written (28 Dec 2026, 10:49 IST)

| Item | State |
|---|---|
| `main` | `2966c1f` (PR #177). The S110 documentation is PR #176, `4e95baa`, to cut-off `3eaa9cb` |
| Box deploy tree | `608a53e` when last read (08:21 IST). `run_dim1r.py` is not on the box yet |
| Project knowledge | Refreshed from `4e95baa`; about 65 % full. Twenty engine files left it on 28 Dec (register addenda 114, 119, 122, 123; access addendum 37; the fifteen rulings files) |
| DIM-1 | Run and recorded (addendum 125). One lead among 66 readings: P9, the index's place in its ten-session range |
| DIM-1R | Built, on `main`, tested in the sandbox (`DIM1R PASS (4/4 cells; mutants caught 24/24)`). **Not frozen, not run** |
| 28 Dec outage | The Dhan data-API subscription had lapsed; chain capture failed 08:30 to 09:10 IST; good from 09:15. TD-S110-NEW-10 |

## 4. Owed by the engine (the operator's list of 28 Dec, first)

1. **Tracker row for S110.** Find the tracker's path in `docs/operational/MERDIAN_Documentation_Protocol_v5.1.md` before writing; it was not written at the documentation close.
2. **`docs/registers/MERDIAN_Deployment_Topology.md`**: a section for S110 (the morning automation, the Kite callback, the readiness cron, the recorder on the retail box, the retired Local token refresh). Not changed at the documentation close, so the project-knowledge copy is also old.
3. **Intake of the order-flow lane's OFL10 close and the retail lane's S14 close.** Neither was read (`docs/registers/intake/I006.md`, section 3). OFL10: `claude/ofl/MR_OFL10_close_inputs.md` and `claude/ofl/rulings_mr_ofl10.md` in project knowledge. Retail S14: find it through `claude/retail/PK_INDEX_retail.md`. Write the result as an addendum to I-006 or as I-007.
4. **DIM-1R.** After 15:40 IST on a trading day: the operator pulls on the box and runs the test (hashes begin `642d557e` for `run_dim1r.py` and `ebe5ef0b` for `run_dim1.py`; expected line `DIM1R PASS (4/4 cells; mutants caught 24/24)`). Then his written "freeze". Only then the run command, guarded as DIM-1 was (free-memory check, `ulimit -v 700000`, `nice -n 19`, `ionice -c 3`, `timeout`). The result goes in addendum 127 against the six expectations in the definition. The engine's own expectation, already written there: weakened on L1 alone.
5. The Experiment Compendium lines for S110 (not written at the documentation close).
6. The FX-65 ruling; the FX-22 dry-run output (not yet received); the proposal that MERIDIAN computes its own gamma on its own forward (ENH-158); DIM-2; the P9 test on the older year (needs a sale-maker on the older vendor bars; register it first).
7. Margin readings of 29 Dec (NIFTY) and 31 Dec (SENSEX), differences only (TD-MG1-NEW-1).
8. A follow-up to the S110 documentation for work after the cut-off `3eaa9cb`, or its closing under S111.

## 5. Waiting on others

| Who | What |
|---|---|
| Operator | Three proposed `CLAUDE.md` lines (close inputs, section 8). The Dhan subscription's new expiry date. Seventeen untracked Local files. `fyers_chain_bars_3m`. FX-13. Whether SENSEX 16 and 17 Dec are in the Q1-R sample. The second ruling under S108-J. Whether the data lane's first build ran in market hours on 28 Dec |
| Data lane | Its table (file hash begins `8d5c071c`) after 15:40; the June 2025 build twice; checks A1, A2, A4, B, C, D; then W1 |
| Fix lane | The afternoon FX-12 window; FX-65 material; `box_x5.sh`; the calendar seeder; Muhurat 2027; FX-24 |
| Order-flow lane | The FX-01 recorder gate (before Tue 26 Jan 2027); then FX-38 |
| Futures lane | The first live verdict with unanswered minutes; the docstring's "17" |

## 6. Refer to when needed (do not read at the start)

| Need | Where |
|---|---|
| What an experiment found | `docs/research/s110/S110_experiment_register_DIGEST.md`, then the addendum it names |
| Whether a day was touched | `docs/research/s110/S110_q1r_access_record_DIGEST.md`; reserved days: `docs/research/s110/engine_q1r_reserved_days_and_tape_2026-12-11.md` |
| A ruling's full text | `docs/research/s110/rulings_s110_2026-12-*.md` (fifteen files, 10 to 16 Dec; in git only since 28 Dec) |
| The research frame | `MERIDIAN_TRADE_governing_framework_2026-12-10.md`; strategy architecture v1.4 with amendment A1; CTX-1; the DIM-1 definition (all in `docs/research/s110/` and in project knowledge) |
| Expiry status and the wall window | `docs/decisions/ADR-034-expiry-day-status-and-wall-window.md` |
| Open defects | `docs/registers/tech_debt.md` (TD-S110-NEW-1 to -13); the fix lane's register `docs/research/fix/fix_lane_register_v0.2_2026-12-23.md`; `engine_not_behaving_as_built_list_2026-12-18.md` |
| Assumptions made and broken in S110 | `docs/registers/MERDIAN_Assumption_Register.md`, section D.65 |
| Data lane | `docs/research/data/DATA_register.md`, `DATA_plan_v0.1_2026-12-24.md` |
| Margin lane (dormant) | `docs/research/margin/MR_MG1_close_inputs.md` |
| The Dhan token and a `401` | `docs/runbooks/runbook_update_dhan_token.md` (a `401` with a fresh token can be a lapsed subscription) |
| How to close | `docs/operational/MERDIAN_Documentation_Protocol_v5.1.md`; the `doc-close` skill; `docs/research/s100/pk_extract_s100.py <repo> <out>` makes the trimmed project-knowledge copies |
| Older deferred items | `engine_deferred_items_register_S110_2026-12-12.md` and its evening addendum; `engine_hub_tracker_S110_2026-12-12_recut.md`. Not checked line by line against the close inputs |

## 7. Known weak points of the S110 record

- The chat of 7 to 19 Dec was not re-read; the hand-over's sections for those days are from a summary.
- Marketview's live commit and bundle were not re-read.
- No tech-debt entry older than S110 was re-audited.
- Rule 0 was broken in S110 more than once (AR D.65.21 to D.65.23). Read the patch before writing its stop line; read the log before naming a cause.
