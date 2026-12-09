# MR-FOI3 session prompt - futures OI dimension for MERIDIAN (series MR-FOI; continues MR-FOI2, written Thu 2026-11-19 ~08:35 IST)

**Read first, before asking me anything** (project knowledge, `claude/futoi/`): `MR_FOI2_close_inputs.md` (state, results, owed list; section 5 is the order), `futoi_live_ingest_and_display_design_DRAFT_2026-11-19.md`, `futoi_C1_result_summary_2026-11-19.md`, `futoi_atlas_readout_2026-11-19.md`, `futoi_fyers_oi_validation_2026-11-18.md`. Also `claude/engine_note_pin_basis_and_vendor_greeks_2026-11-18.md` (greeks), and `MR_FOI1_close_inputs.md` for older context. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on evidence I paste.

## State at MR-FOI3 open (detail in the close inputs)

- M1 NOT DETECTED, M2 NOT OBSERVED, C1 NOT CONFIRMED. No futures-OI edge is established. The futures dimension now rests on a **positioning read** (operator and subscribers), the **market forward** for the engine's greeks, and the basis context.
- I ruled: build the **live futures OI ingest and display** — SENSEX shown, one-minute cadence, a separate tile on the board's three-layer pattern (Read, Changes, Deep dive). Design draft v2 is in the project.
- The vendor greeks fix is the engine lane's, but I want a **study of how Dhan (and other brokers) compute greeks first**, before any fix is designed.
- Result folders on the box (M1/M2, atlas, C1, OI source reads) are uncommitted. Commit `ba505cf` holds the C1 pre-registration and hashed exports.

## Order of work

1. **Greeks study design.** Draft it as a short document for the engine lane: reverse-engineer Dhan's forward, rate and time-to-expiry convention from stored chain snapshots; check whether Fyers chain data carries greeks and repeat for Fyers; compare both with the market forward (futures price; near-ATM put-call parity). Include the call/put IV equality test. Explain plainly how the rate question goes away if the forward is taken from the market. Give me the SQL to run myself; you do not run SQL on production.
2. **Live futures OI Stage 0.** The read-only Dhan quote probe for one NIFTY and one SENSEX future: confirm `oi` and `volume`, and how often OI changes within a minute. Then Stage 1 (writer + operator-only table; after-hours deploy, written rollback) per the design.
3. **Commits.** Ask me once whether to commit the box result folders; give the exact commands if yes (force-add where `.gitignore` blocks).
4. **Board staleness.** Ask whether the Lovable background-tab fix was sent and whether it works.
5. **Housekeeping** (close inputs §5 item 5) when I ask for it.
6. Engine stream, not this lane: Dhan TOTP and RECOVERED alert.

## Standing rules (binding)

- Operator-only first. Pre-registration before the first outcome query; one look; nothing altered after test data is seen; test-period files go to the box, never through chat.
- Rule 0: a check must be able to fail for the reason it names; a control never computes the statistic it gates; every effect is a difference against a complement with the shared dimension held fixed; units on every figure; denominators on every count.
- No secrets in chat, repo or logs. Reads on the box through `bin/roq.sh` as `merdian_ro`; SQL against production is given to me to run. Never root CC in `~/meridian-engine`; one CC session per tree; no box analysis 08:30–15:40 IST Mon–Fri; every run under `ulimit -v`.
- Every CC prompt carries its conditions inside it; at a CC permission screen I answer with the bare option number. Each SQL query in its own block. Every command labelled with the box and shell.
- Stay on the question asked. Plain English when I ask for it.
- Never name the reference product in artifacts ("the parity target"). Do not build on the ICT signal stream.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: this series keeps `MR_FOIn_close_inputs.md`, `MR_FOIn_session_prompt.md`, pre-registrations, designs and CC prompts under `claude/futoi/`; update, do not duplicate.
