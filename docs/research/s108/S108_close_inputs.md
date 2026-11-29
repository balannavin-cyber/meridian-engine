<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/S108_close_inputs.md -->
# Engine S108 close inputs (written Sun 2026-11-29 about 22:30 IST on the operator's "prepare the documentation"; next session S109)

S108 ran Thu 2026-11-26 (after the S107 close) to Sun 2026-11-29. Read with `docs/session_notes/CURRENT.md` (the
S108 block), `docs/research/s108/rulings_s108.md`, `docs/registers/intake/I004.md` and
`docs/research/s108/s109_runlist_stage2_and_checks_3_4.md`. This file does not repeat them.

## 1. What this close is, and what it is not

- **Built in a read-only clone and handed over as a git bundle.** The engine chat cannot push and the operator
  runs git (S108-E). Branch `engine/s108-close`, one commit on `origin/main` `b24ff39`: 60 new files under
  `docs/research/s108/`, `docs/registers/intake/I004.md`, `scripts/patch_s108_docclose.py` with its payload, and
  the edits that script makes to 18 register files (every anchor asserted to occur once; end-of-line style
  preserved; the CURRENT roll asserted byte-identical).
- **Tested on the clone:** dry run clean; apply clean; a second run refuses (already applied);
  `merdian_reference.json` parses and only the three version keys and the new addendum differ. **No code is in the
  close**, so no test suite was needed; `tests/test_merdian_compute_contract.py` and
  `tests/test_gamma_v2_selftest.py` were run after the apply as a guard, as scripts, and pass (contract all pass; self-test 28 mutants caught).
- **One evidence file re-encoded:** `step11/R2_view_fingerprint_BEFORE_2026-11-27.json` was saved with Windows
  line endings (sha256 `ff722735…`); it is committed with LF (sha256 `8750674d…`), its 84 entries equal
  when parsed. Tuesday's check compares the entries, not the file's bytes.
- **Not done by this close:** nothing on production. Stage two, checks 3 and 4, and the Tier A and B refresh of
  project knowledge are the operator's, in that order (section 4 and the run list).
- **Session not declared closed by the operator at the time of writing.** He asked for the documentation; the
  close is his word.

## 2. Open at this close (the short list; detail in CURRENT)

1. Stage-one check and stage two, Mon 30 Nov; checks 3 and 4 and the box measurement, Tue 1 Dec (run list).
2. Step 12 design: not approved to build. Expiry day after 15:30 (TD-S108-NEW-4) and the near-zero cut wait on
   the operator.
3. The Mumbai move: the operator's four items, then a weekend.
4. Carried from S107 and not touched: the `script_execution_log` read (TD-S107-NEW-6); the operator's
   market-hours look at the live Board; `data_contracts` rows for the V2 tables (TD-S107-NEW-2); the next Board
   round; the PUBLIC grants; the signal builder.
5. The merge of `engine/s108-close`. Its sha goes into CURRENT at the S109 open.

## 3. Things I got wrong in S108 (so they are not repeated)

- Two percentages written into a result record without being computed (47.6 % and 93.3 %; computed 52.0 % and
  95.2 %). Corrected within the hour. Assumption Register §D.63.7.
- A database move answered when the operator had asked about moving the box. §D.63.9.
- Asked for a freeze the operator had already given. §D.63.9.
- Assumed the backfill script was in the deploy tree (it is in `~/v2-backfill`), and assumed the deploy tree was at
  `main` (it was a week behind). §D.63.1.
- A line-ending setting changed after a clone made about 190 files show as modified in the operator's throwaway
  clone; only the four intended files were staged, by explicit path.
- Instructions the operator called garbled: several alternatives in one message where he wanted numbered steps.
  The session prompt for S109 now says so.
- The first run sheet for stage two said "after 15:40"; the deploy window for a capture-path change is 16:30.
  Corrected in the run list.
- A range quoted from memory ("261 to 1,029" for the IV count; the lowest month-bin is 229). Corrected in the
  record.

Found by reading before anything ran, and worth keeping as practice: the hang case in the hook's caller (§D.63.2);
the foreign key that would have made the futures-OI rollback fail; the contract runner's session window, which
made that lane's freshness figure wrong (§D.63.5).

## 4. PK delta (PK Protocol v1.1, P6 with P4 for the engine folder)

knowledge_size before this file: **1,582,883 / 2,000,000 (79.1 %)** (`project_info`, 29 Nov about 21:55 IST; no
path appears twice). It was 1,563,535 at 16:50 IST the same day, before the session's records were written.
**Step reached: P4 steps 1 and 2; step 3 (commit) is the operator's merge of this close; step 4 was run against
`origin/main` for the paths marked "yes"; step 5 (delete) is the operator's, by his standing instruction that the
engine deletes nothing from PK.**

| PK path | Action | Mirror path | In git | Note |
|---|---|---|---|---|
| `claude/rulings_s108.md` | ADDED, then REPLACED from the git file | `meridian-engine:docs/research/s108/rulings_s108.md` | with this close | byte-equal |
| `claude/S109_session_prompt.md` | ADDED | `…/s108/S109_session_prompt.md` | with this close | byte-equal |
| `claude/S108_close_inputs.md` | ADDED | `…/s108/S108_close_inputs.md` | with this close | this file |
| `claude/s109_runlist_stage2_and_checks_3_4.md` | ADDED | `…/s108/` same name | with this close | leaves PK at the S109 close |
| `claude/engine_result_vendor_greeks_2026-11-29.md`, `claude/engine_result_guard_sensitivity_2026-11-29.md` | ADDED, then REPLACED from the git files | `…/s108/` same names | with this close | byte-equal |
| `claude/engine_prereg_vendor_greeks_FROZEN_2026-11-27.md`, `claude/engine_prereg_guard_sensitivity_FROZEN_2026-11-29.md` | ADDED | `…/s108/` same names | with this close | byte-equal; hashes in the result records |
| `claude/engine_note_box_upsize_t3medium_2026-11-28.md` | ADDED, then REPLACED | `…/s108/` same name | with this close | other lanes read it until their prompts carry S108-J |
| `claude/engine_to_pin_LATEST.md` | REPLACED (rewritten short) | `…/s108/engine_to_pin_LATEST.md` | with this close | the 26 Nov version stays at `docs/research/s107/` |
| `claude/engine_answers_pin_three_items_2026-11-27.md` | ADDED | `…/s108/` same name | with this close | the old note's section 0, moved unchanged |
| `claude/rulings_s107.md` | KEPT | `docs/research/s107/rulings_s107.md` | yes | previous session's rulings |
| `claude/engine_note_board_pin_switch_for_ofl_2026-11-26.md` | KEPT | `docs/research/s107/` same name | yes | until OFL10 has read it |
| `claude/S108_session_prompt.md` | **CAN GO** | `docs/research/s107/S108_session_prompt.md` | yes | superseded by the S109 prompt |
| `claude/S107_close_inputs.md` | **CAN GO** | `docs/research/s107/S107_close_inputs.md` | yes | superseded by this file |
| `claude/engine_study_vendor_greeks_convention_DRAFT_2026-11-19.md` | **CAN GO** | `docs/research/s106/` same name | yes | superseded by the frozen pre-registration and its result |
| `claude/engine_note_pin_basis_and_vendor_greeks_2026-11-18.md` | **CAN GO** | `docs/research/s106/` same name | yes | background to a study now reported |
| `claude/intake/engine_intake_I001_2026-11-21.md` | CARRIED | `docs/registers/intake/I001.md` (different name) | by content, not compared | as at S107 |
| the 22 engine files carried at S107 (transition T3, T4) | CARRIED | — | **no** | unchanged: no route from this chat to place a PK file's bytes in git |

Not in PK and not needed there (in git with this close): the gate document and the saved view fingerprint
(`docs/research/s108/step11/`), the box move plan, the engine's review reply to the futures-OI lane, the two
studies' statements, scripts and outputs.

**Tier A and B refresh (P6 steps 2 and 3), the operator's upload after the merge, from the `pk_extract` output and
not the whole registers** (§D.63.10). Changed in git by this close: `CLAUDE.md`, `CLAUDE_history.md`,
`tech_debt`, `MERDIAN_Enhancement_Register`, `merdian_reference`, `MERDIAN_Assumption_Register.md`,
`MERDIAN_System_Map.md`, `MERDIAN_Deployment_Topology.md`, `MERDIAN_Data_Inventory.md`,
`MERDIAN_Decision_Index.md`, `agentic_layer_roadmap_S90.md`, `CURRENT.md`, `STREAMS.md`, `session_log.md`,
`ADR-033`, `MERDIAN_PK_Protocol_v1.md`. Their growth in git is 41,925 bytes, so the refresh should leave
project knowledge near 1.63 M (about 82 %): above the 80 % target, under the 85 % prune line. Delete each PK copy
before uploading its replacement (P3.3). The four "CAN GO" files above free about 30,000.

**Whole-PK audit (P6 step 5), from `project_info`:**

| Check | Result |
|---|---|
| (a) duplicate paths | none |
| (b) files at the PK root outside Tier A/B | none found |
| (c) lane folders against their last PK delta | **OFL:** the order-flow files at `claude/` root are still there (`MR_OFL1`–`9` prompts and close inputs, `rulings_mr_ofl*`, `tape_*`, `cc_prompt_tape_*`, `lovable_prompt_tape_*`, `2b_writer_plan`, `Q1_upsert_gate_plan`); OFL10 has not closed. **Retail:** `claude/retail_scope_draft_2026-10-25.md` still sits at the engine root. **Pin:** the three superseded drafts named at S107 are still there; PIN4 has not closed. **FOI:** in session; executed CC prompts will leave at its close |
| (d) budget | 79.1 % now; about 82 % after the Tier A and B refresh |

Requests to other lanes (also STREAMS §3): unchanged from S107 for OFL10, MR-S14 and MR-PIN4; none new.
