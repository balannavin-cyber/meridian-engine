<!-- pk: lane=engine; git=meridian-engine:docs/operational/PK_INDEX_engine.md -->

# Engine lane: pointer (what is in project knowledge, and where everything else is)

One file, replaced in place. Last sweep: Mon 28 Dec 2026 (sweep 5), checked against `origin/main` `2966c1f` (PR #177); sweep 4 the same day against `4e95baa` (PR #176, the S110 documentation close). Earlier sweeps: Sat 26 Dec 2026; section 5 added that day. It replaces the three index notes of 26 Nov, 16 Dec and 26 Dec, which are in git at `docs/operational/PK_moved_to_git_INDEX*.md`.

Repository: `https://github.com/balannavin-cyber/meridian-engine`. Read a moved file with `git show origin/main:<path>`.

## 1. The rule

An engine file `claude/<name>` lives in git at `docs/research/s110/<name>`, with the same file name. Exceptions are in section 3.

## 2. What has left project knowledge (S110)

| Group | In git at |
|---|---|
| Experiment register: the first register of 13 Dec, its v2, and addenda 1 to 126 (114, 119, 122 and 123 left on 28 Dec; 124 to 126 are not held here) | `docs/research/s110/` |
| Q1-R access register: addenda 2 to 38 (37 left on 28 Dec; the base record and its first addendum of 5 Dec are in `docs/research/s109/`) | `docs/research/s110/` |
| Experiment definitions and drafts: X1, H1, PA-1, CO-1, READ-1, CARRY-1, PIN-1, S1, S2a, ENTRY-1, RAND-1, SXDIAG, PM-1, RE-1, SPOT-1, SPOT-1b, OPEN-1, OPEN-1X, OPEN-1G, OPEN-READ-1, OPEN-READ-2F, READ-2, MP-1, MP-1P, MP-1PM, ET-1 | `docs/research/s110/` |
| Results: X1, X4/X3/R3/DIAG-1, PA-1, PA-1a, PA-1b, CO-1, build 1, M1, M2, S0 reads | `docs/research/s110/` |
| Strategy architecture v1 to v1.3; SC-1, SC-2, SC-3 texts and candidates; increment-2 design | `docs/research/s110/` |
| SENSEX open-interest audit and its three addenda; day records of 14 and 15 Dec | `docs/research/s110/` |
| Notes to and reviews for other lanes (order flow, futures, retail, margin, expiry, consultant), 8 to 18 Dec | `docs/research/s110/` |
| Hub tracker of 12 Dec (first cut); Kite cut-over and login records; box reboot record; wall-window switch steps; morning automation plan; H1b acceptance package | `docs/research/s110/` |
| FX-23 review; Q1-R reserved days and tape note | `docs/research/s110/` |
| Rulings of S110: the fifteen dated files `rulings_s110_2026-12-10.md` to `rulings_s110_2026-12-16_part2.md` (left on 28 Dec on the operator's word, "remove the rulings"); the digest stays in project knowledge | `docs/research/s110/` |

The row-by-row ledger is in git: `docs/operational/pk_ledger/engine.md`.

## 3. Exceptions to the rule

| File | In git at |
|---|---|
| `ADR-034-expiry-day-status-and-wall-window.md` | `docs/decisions/` |
| `engine_to_expiry_LATEST.md`, `engine_answer_expiry_section4_2026-12-03.md`, `S110_session_prompt.md` | `docs/research/s109/` |
| `anon_*_S104.md`, `brief_marketview_anon_key_exposure.md`, `adr032_sweep_*` | `docs/research/s104/` |
| `board_accuracy_log_2026-11-19.md` | `docs/research/s106/` |
| `retail_scope_draft_2026-10-25.md`, `marketview_user_manual_v04_DRAFT.md`, `pk_extract_s100.py` | `docs/research/s100/` |
| `paper_trades_SENSEX_*`, `ref_2026-10-01_SENSEX_0DTE.md` | `docs/research/s89/` |
| `target_read_implications_S88.md` | `docs/research/s88/` |
| `parity_eval/*` | `docs/research/parity_eval/` |
| `MR_FIX1_brief_and_session_prompt_2026-12-19.md`, `fix_lane_register_v0.1_2026-12-19.md` | `docs/research/fix/` |
| `session_log.md` | `docs/session_notes/` |
| `MERDIAN_PK_Protocol_v1.md` (v1.2) and the amendment text as put for ruling; this pointer; the three older index notes | `docs/operational/` |

## 4. Held in project knowledge now, and what lets each go

| File | Why it is held | Leaves when |
|---|---|---|
| `S110_session_prompt.md`, the hand-over of 21 Dec and its addenda 1 to 3 | The session's standing rules and state | S110 closes and S111's prompt exists |
| `S111_session_prompt.md` (a starter, written 28 Dec while S110 was open; replaced in place if S110 does more) | The next engine chat starts from it | S111 closes |
| `rulings_s111.md` (from `docs/research/s111/`) | The rulings of the open S111 chat | S111 closes; its digest replaces it |
| `S110_close_inputs.md`, `S110_experiment_register_DIGEST.md`, `S110_q1r_access_record_DIGEST.md`, `rulings_s110_DIGEST.md` (added 28 Dec from `4e95baa`) | The close record and the three digests; a chat that needs a result starts here | Replaced from git when they change; the digests stay while S110 results are in use |
| `meridian_trade_CTX1_context_framework_v0.1_DESIGN_2026-12-24.md`, `meridian_trade_DIM1_readings_against_stops_v0.1_FOR_FREEZE_2026-12-24.md` | Live designs; DIM-1's result is recorded (addendum 125) but DIM-1R re-checks it | DIM-1R's result is recorded; CTX-1 is superseded |
| `MERIDIAN_TRADE_governing_framework_2026-12-10.md`, strategy architecture v1.4 and amendment A1, `ADR-034-*` | In force | Superseded |
| `engine_deferred_items_register_S110_*` (2), `engine_hub_tracker_S110_2026-12-12_recut.md`, `engine_not_behaving_as_built_list_2026-12-18.md` | Open-item lists | Carried into the close inputs |
| `MR_DATA1_brief_and_session_prompt_2026-12-24.md`, `engine_decision_note_FX23b_*` | Briefs other lanes are working from | Those lanes report done |
| `board_accuracy_log_2026-11-19.md`, `marketview_user_manual_v04_DRAFT.md` | Operator's ruling D8 of 21 Nov: held while the work is live | The operator says |
| `session_log.md`, `MERDIAN_PK_Protocol_v1.md` | Reference | Replaced from git |

## 5. Put in git on 26 Dec with the reference product's name replaced

The git copy differs from the old project copy only where the name stood. The count is the number of places changed.

| File | In git at | Places changed |
|---|---|---|
| `target_read_Mar-Oct2026.md` | `docs/research/s88/` | 7 (the author's name, his account name, and three file names; the source PDF in project files keeps its own name) |
| `parity_dovetail_and_post_parity_plan_S89.md` | `docs/research/s89/` | 1 (a file name, now `MERDIAN_Parity_Target_Spec.md`, as in git) |
| `board_accuracy_discrepancies_2026-11-19.md` | `docs/research/s106/` | 1 |
| `intake/engine_intake_I001_2026-11-21.md` | `docs/registers/intake/` (the draft and analysis; the applied spec is `I001.md` beside it) | 4 (file names) |

Also moved on 26 Dec: `muhurat_2026-11-08_checklist.md`, an order-flow lane checklist for the special session of 8 Nov that sat in the root. It is in git at `docs/research/tape/`. The three `parity_eval` files left project knowledge on the operator's approval of 26 Dec; they are at `docs/research/parity_eval/`.

## 6. Digests (PK Protocol v1.2, rule H2)

Written at the S110 documentation close and held in project knowledge since 28 Dec 2026: the experiment-register digest, the access-register digest and the rulings digest, each at `docs/research/s110/` in git. Nothing is owed under H2. Work after the close's cut-off (`3eaa9cb`) is not in the digests; read its addendum from git: from addendum 127 (experiments) and addendum 40 (Q1-R access) the files are in `docs/research/s111/`.

## 7. Refreshed from git on 28 Dec 2026 (`4e95baa`)

Replaced in place, not moved: `CURRENT.md`, `CLAUDE.md`, `CLAUDE_history.md`, `claude/session_log.md`, `tech_debt_LATEST.md`, `MERDIAN_Assumption_Register.md`, `MERDIAN_Enhancement_Register_LATEST.md`, `MERDIAN_Decision_Index.md`, `merdian_reference_LATEST.json`, `STREAMS.md`, `MERDIAN_System_Map.md`, `MERDIAN_Data_Inventory.md`. The trimmed copies are made by `docs/research/s100/pk_extract_s100.py`. `MERDIAN_Deployment_Topology.md` was not changed by the close and was not refreshed.
