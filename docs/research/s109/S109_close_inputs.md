<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/S109_close_inputs.md -->
# Engine S109 close inputs (written Sat 2026-12-05 about 10:50 IST, after the operator's "Lets EOS document as per protocol"; next session S110)

S109 ran Mon 2026-11-30 to Sat 2026-12-05. Read with `docs/session_notes/CURRENT.md` (the S109 block),
`docs/research/s109/rulings_s109.md`, `docs/registers/intake/I005.md`, and the consultant note
`docs/research/s109/engine_note_consultant_s109_close_2026-12-05.md`. This file does not repeat them.

## 1. What this close is, and what it is not

- **Built in a read-only clone and handed over as a git bundle** (the engine chat cannot push; the operator runs
  git). Branch `engine/s109-close`. New files under `docs/research/s109/`, `docs/lovable_prompts/s109/`, the 11
  `sql/2026-12-0[45]_s109_*.sql` files, `docs/registers/intake/I005.md`, `scripts/patch_s109_docclose.py` with its
  payload, and the edits that script makes to the register files (every anchor asserted to occur once; end-of-line
  style preserved; the CURRENT roll asserted byte-identical).
- **No code is in this close.** The history-writer patch and its script merged earlier through PR #17 (`c5ec3c7`).
- **Built from a partial re-read.** The session ran to about 276 turns; after a context break this close was
  assembled from a summary and a re-read of about 45 of them. Statements that rested on that and are **not
  re-verified**: the V2 daily run counts (87 / 87 / 84; 4 Dec not counted); the crontab details (72 lines, line 35
  held, line 37 without `--auto-correct`); TD-S109-NEW-12 (six views unread, marked `[VERIFY]`); the date of the
  first live V2 cycle. The operator should have the S110 engine check these against the logs, not against this file.
- **Not done by this close:** nothing on production; `docs/registers/aws_crontab.txt` is not updated (the live
  crontab is the record until it is).
- **Session closed by the operator's word** at 10:26 IST on 5 Dec.

## 2. Open at this close (detail in CURRENT, NEXT SESSION PICKS UP)

1. H1-B is built, applied and **switched off** (no `wall.move_to_stop.enabled.*` row). Its write path into
   `gex_cycle_history` is proved only on Monday's first cycle (SENSEX rows only).
2. Q1-R is running under its frozen pre-registration; nothing from 1 Dec is read for acceptance. 8 Dec NIFTY:
   execution check only.
3. SENSEX switch decision: the operator's, Thu 10 Dec at the earliest, on a final acceptance package.
4. Owed: ADR-034 (H1-A/H1-B), the ADR-022 amendment, step 12 design (not approved), the `p3b2` job (not approved).
5. The consultant's close review was pasted, not ruled.
6. The merge of `engine/s109-close`; its sha goes into CURRENT at the S110 open.

## 3. Things I got wrong in S109 (so they are not repeated)

- Dates and counts written from memory, then corrected: the V2 gap ("26/27 Nov" for 27 and 30 Nov); a stamp
  written ahead of the clock; a line count ("495 to 498", printed 496 to 499).
- Q1-R reads taken without checking section 7 first (listed in the access record and its addendum).
- An explanation for the empty `fetch_walls` read (swept rows) stated before it was checked; the view is
  latest-run scoped (AR D.64.14).
- A `git add` that named a file that did not exist in the operator's tree; an empty commit and push followed.
- The default-grants leak on new objects (platform grants `anon`/`authenticated` by name; `REVOKE FROM PUBLIC`
  does not remove them). TD-S109-NEW-9.
- Several scope slips, listed in `rulings_s109.md`.

Worth keeping as practice: a stability test asks whether an answer moves, not whether it is right (AR D.64.7).

## 4. PK delta (PK Protocol v1.1, P6 with P4 for the engine folder)

knowledge_size now: **1,845,751 / 2,000,000 (92.3 %)** (`project_info`, 5 Dec 10:47 IST; no path appears twice).
**This is above the 90 % hard stop (P7).** Step reached: P4 steps 1 and 2 for the files written this session; step 3
(commit) is the operator's merge of this close; step 5 (delete) is the operator's by his standing instruction that
the engine deletes nothing from PK.

| PK path | Action | Mirror path | In git |
|---|---|---|---|
| `claude/engine_note_consultant_s109_close_2026-12-05.md` | ADDED | `meridian-engine:docs/research/s109/` same name | with this close |
| `claude/engine_q1r_access_record_addendum_2026-12-05.md` | ADDED | same | with this close |
| `claude/engine_q1r_access_record_2026-12-05.md` | ADDED | same | with this close |
| `claude/engine_h1b_build_spec_FROZEN_2026-12-05.md` | ADDED | same | with this close |
| `claude/engine_h1b_replay_record_2026-12-05.md`, `claude/engine_note_consultant_h1b_replay_2026-12-05.md`, `claude/engine_note_consultant_h1b_2026-12-05.md` | ADDED | same | with this close |
| `claude/engine_h1b_build_spec_DRAFT_2026-12-05.md` | ADDED; **CAN GO after the merge** | same | with this close; superseded by FROZEN |
| `claude/engine_answer_expiry_section4_2026-12-03.md`, `claude/engine_to_expiry_LATEST.md` | CARRIED | not compared | engine replies to the expiry lane; the expiry lane's close decides |

**The eight engine PK files already in git that can go now** (checked with `git ls-files --error-unmatch` on the
clone): `claude/s109_runlist_stage2_and_checks_3_4.md`, `claude/S109_session_prompt.md`, `claude/S108_close_inputs.md`,
`claude/rulings_s107.md`, `claude/engine_prereg_vendor_greeks_FROZEN_2026-11-27.md`,
`claude/engine_prereg_guard_sensitivity_FROZEN_2026-11-29.md`, `claude/engine_result_vendor_greeks_2026-11-29.md`,
`claude/engine_result_guard_sensitivity_2026-11-29.md` (git mirrors in `docs/research/s107/` and `s108/`).
`claude/rulings_s108.md` and `claude/engine_to_pin_LATEST.md` stay until the S110 open has read them.
Their size was **not measured**; eight files will not by themselves bring PK under 85 % (it needs about 146,000 bytes
freed to reach 1,700,000).

**Where the rest of the prune is** (other lanes; the engine lists, does not delete): `claude/` root still holds the
order-flow files (`MR_OFL1`–`9` prompts and close inputs, `rulings_mr_ofl*`, `tape_*`, `cc_prompt_tape_*`,
`lovable_prompt_tape_*`, `2b_writer_plan`, `Q1_upsert_gate_plan`), `claude/retail_scope_draft_2026-10-25.md`, the
`claude/pin/` drafts and prompts, and `claude/futoi/` executed CC prompts. Those lanes' own closes decide. Request to
OFL, PIN and FOI lanes: prune executed prompts and superseded drafts at your next close; PK is over the hard stop.

**Tier A and B refresh (P6 steps 2 and 3), after the merge**, from the `pk_extract` output and not the whole
registers: `CLAUDE.md`, `CLAUDE_history.md`, `tech_debt_LATEST.md`, `MERDIAN_Enhancement_Register_LATEST.md`,
`merdian_reference_LATEST.json`, `MERDIAN_Assumption_Register.md`, `MERDIAN_System_Map.md`,
`MERDIAN_Deployment_Topology.md`, `MERDIAN_Data_Inventory.md`, `MERDIAN_Decision_Index.md`, `STREAMS.md`,
`CURRENT.md`, `session_log` (PK copy at `claude/session_log.md`). Delete each PK copy before uploading its
replacement (P3.3). **Do the deletes first: refreshing before pruning pushes PK further past the stop.**

**Whole-PK audit (P6 step 5), from `project_info`:**

| Check | Result |
|---|---|
| (a) duplicate paths | none |
| (b) files at the PK root outside Tier A/B | `SKILL.md`, `README.md`, `research.md`, `inventory.md`, `registers.md`, `sql-views.md`, `ops-shell.md`, `schedulers.md`, `data-access.md`, `python-writers.md` at the root are older than Tier A/B naming; not examined this session |
| (c) lane folders against their last PK delta | OFL, PIN, FOI, expiry and retail folders carry executed prompts and drafts; not examined file by file here |
| (d) budget | **92.3 %**; hard stop exceeded |

Requests to other lanes (also STREAMS): see `I005.md` section 3.
