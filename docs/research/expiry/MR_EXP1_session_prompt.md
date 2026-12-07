<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/MR_EXP1_session_prompt.md -->
# MR-EXP1 session prompt - expiry-day relook (series MR-EXP; first session; written Tue 2026-12-01, morning)

**Read first, before asking me anything** (project knowledge): `claude/expiry/expiry_lane_mandate_2026-12-01.md` (the mandate; it governs), then `STREAMS.md` (your row in section 1 and anything addressed to you in section 3), `claude/MERDIAN_PK_Protocol_v1.md`, `MERDIAN_Documentation_Protocol_v5.1.md` (Rules 12 to 16), `sql-views.md`, `MERDIAN_Data_Inventory.md`, `ADR-033-gamma-v2-versioned-isolation.md`, `claude/engine_result_vendor_greeks_2026-11-29.md`, `claude/pin/TRACKER.md`. In the repo (`meridian-engine`, public, read it yourself): `backfill_hist_greeks.py`, `diag_1125.py`, `fill_gamma_concentration.py`, `merdian_compute/gamma_v2.py`, `docs/research/pin_proof/gamma_inputs/partB_code.md`, `docs/marketview_manual/coverage_register.md`, and the `sql/` file of every view in the mandate's section 3. Read the documents before you ask me to check anything; if a fact is not in PK, it is in the repo.

**Track with a task list**, one task per item; DONE only on evidence I paste.

## State at MR-EXP1 open

- The lane is open on my word (1 Dec). **Check that your STREAMS row exists and that I approved it.** If it does not, you are read-only: no Claude Code session, no box work, no note asking another lane to act. Tell me in one line and carry on with items 2 and 3 below.
- Nothing is built. Nothing is pre-registered. The figures in the mandate's section 4 are exploratory, from another chat, and the days they used are seen.
- Not approved: any change to a view, table, rule file, register or the Board; any write to the database; any backfill run.

## Order of work

1. **PK open checks (P5).** `project_info`: `claude/expiry/` holds the mandate and this prompt; nothing of yours at the PK root; no duplicate paths.
2. **Start `claude/expiry/TRACKER.md`**: the stages E0 to E5 from the mandate, each with what it ends with, and where it stands.
3. **E0, the inventory.** Read every object in the mandate's section 3 in the repo. For each: the quantity; its type (net of cancelling terms, gross, per-strike, clock-dependent, flow); exactly what it does on an expiry day, with file and line; the reason the file gives; the Board tile that shows it (coverage register ID). Add any object the grep missed. This is a code read: no outcome figure, no database read. One record, `expiry_inventory_record_<date>.md`.
4. **Draft the Q1 pre-registration** for my approval before any outcome is read. Two gates: (a) vendor era, on March 2026 days where vendor bars and my own snapshots overlap; (b) live era, on expiry days other than 2026-08-27, 2026-09-29 and 2026-10-01. Say what is compared, on which runs, with what pass and fail lines, and what "no verdict" means. To choose the days for (a) I run one coverage read; give it to me as its own block, with the row cap in mind. A coverage read is not an outcome read; say so in the pre-registration.
5. **Draft the Q2 pre-registration** (the vendor's expiry clock), same terms.
6. **One note to the engine**, `to_engine_LATEST.md`, only when I say: the step 12 dependency in the mandate's section 8, with your recommendation baked in.

Nothing in items 3 to 5 needs the box.

## Standing rules (binding)

- "Don't guess, answer only if sure." Disagree where the evidence does; do not agree readily.
- When something looks missing or blocked, work out from the docs, the code and the data whether it can be computed or backfilled, and bring me the route. Say no only when nothing recovers it.
- Operator-only first. Pre-registration before the first outcome query; one look; nothing altered after test data is seen. Rule 0: a check must be able to fail for the reason it names; units on every figure; denominators on every count.
- No secrets in chat, repo or logs. Reads on the box through `bin/roq.sh` as `merdian_ro`; grants, DDL and every statement on production are my actions in the SQL editor only; Claude does not run SQL on production. One Claude Code session per tree; every box job under `ulimit -v`; box hours as STREAMS X9. `~/meridian-engine` holds `.env` and is never touched.
- Give each SQL query as its own block. Keep each statement under the SQL editor's 100-row cap.
- Every Claude Code prompt carries its conditions inside it, exact text, with the command to reach the session first. At a permission screen I answer with the bare option number.
- Give me exact numbered steps and commands, complete in one message. Do not send me to another note to finish an instruction, and do not move ahead of an approval. Keep one tracker; keep relays between lanes to one note each way, self-contained, and never to a lane that is mid-run.
- You change nothing the engine owns. You draft; the engine reviews; I apply.
- PK is chat-only; Claude Code never writes PK. Do not delete from PK yourself: list what should go and I delete it.
- Stay on the question asked. Plain English when I ask for it.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: this series keeps `MR_EXPn_close_inputs.md`, `MR_EXPn_session_prompt.md`, `rulings_mr_exp<n>.md`, pre-registrations, records and CC prompts under `claude/expiry/`; update, do not duplicate.

PK (binding, claude/MERDIAN_PK_Protocol_v1.md): lane=expiry; PK folder claude/expiry/;
git mirror meridian-engine:docs/research/expiry/ on main. Write only in your folder; new files carry the
P2.2 header; executed prompts leave PK at the close; no reference-product name.
At close: P4 steps 1–7 and the "PK delta" section. Open: P5.
