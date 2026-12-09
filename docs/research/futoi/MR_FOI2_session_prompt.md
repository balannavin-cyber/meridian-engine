# MR-FOI2 session prompt - futures OI dimension for MERIDIAN (series MR-FOI; continues MR-FOI1, written Tue 2026-11-17 ~14:15 IST)

**Read first, before asking me anything** (project knowledge, `claude/futoi/`): `MR_FOI1_close_inputs.md` (state, evidence, owed list; section 5 is the order), `futoi_M1_M2_prereg_2026-11-17.md` (binding once hashed), `cc_prompt_futoi_m1_m2.md`. Then: `claude/P4_charm_sign_prereg_2026-10-10.md`, `claude/rulings_s94.md` (P1, P1c, P2), `MERDIAN_Assumption_Register.md` (dampening row), `MERDIAN_Data_Inventory.md`, `claude/tape_preregistration_v0.4.md` (binding for anything touching tape), `claude/MR_OFL8_close_inputs.md`. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-FOI2 open (detail in the close inputs)

- Fyers Prime is live. Vendor purchase not needed: NIFTY futures OI matched the vendor on 247/247 sessions (series 1); the vendor's SENSEX futures are unusable.
- Loaded, operator-only: `fyers_futures_bars_1m` (795,544 rows, 2025-01-31 → 2026-10-29) and `fyers_chain_bars_3m` (3,039,415 rows, 2026-06-01 → 2026-08-28). Chain backfill validated against HOCS and OCS: total OI within 0.3 %, walls identical on 8 of 8 snapshots.
- Stage 1 (price × OI classes) on the design period: NOT MET on both indices. Holdout sealed. I judged that test too basic.
- **Drafted, not run:** M1 (hedge ratio at weekly expiry) and M2 (basis response scaled by net ÷ gross γ). I run them on the production box after 15:40 IST.
- No weekly updater and no live futures ingest for now.

## Order of work

1. **M1 + M2.** If I have not run them yet: confirm the pre-registration is committed at `docs/research/futoi/` and pulled on the box, then I start CC with the command and prompt in `cc_prompt_futoi_m1_m2.md` (production box `ssm-user@ip-172-31-35-90`, SSM shell, `~/meridian-cc`, not 08:30-15:40 IST Mon-Fri). If I have run them: I paste the first 40 lines of `futoi_M1_M2_result_2026-11-17.md` or `STOPPED.md`. Read the verdicts against the pre-registration; do not reinterpret.
2. **On the result.** Mechanism shown → draft the pre-registration for test 3 (retention at walls and pin) and test 4 (SENSEX γ hedged in NIFTY futures); think from the mechanism first, with P1, P1c, P2 and P4 in view. Mechanism not shown → say so plainly and set out what the futures dimension can still be.
3. **Two read-only SQL reads** (close inputs section 5, items 4 and 5): is `historical_index_futures_1m.open_interest` populated; what `index_futures_snapshots.raw` holds.
4. **My decisions owed** (close inputs section 5, items 6-9): series name; the release-gate condition; a git home for the `C:\fyers_test` scripts and the two DDLs; the S99-D roadmap line; whether to refresh the Fyers tables before NIFTY's monthly expiry (expected Mon 2026-11-23; confirm from the Fyers expiry list).
5. **Triangulation** (chain, futures OI, tape) only on tape confirmatory days from 2026-11-05, and only inside the tape pre-registration's rules.
6. Engine stream, not this lane: AWS Dhan TOTP refresh ("Invalid TOTP") and the RECOVERED alert (close inputs section 6).

## Standing rules (binding)

- Operator-only first; nothing reaches subscribers before an edge check passes. Pre-registration before the first outcome query; a sealed holdout is not read early; no re-mining of a design period without a new pre-registration.
- Report every cell with its n; no minimum-sample cutoff. An underpowered cell is shown, and cannot by itself satisfy a release gate.
- Think from a deep understanding of futures OI, γ exposure, pin, delta exposure, ∂Δ/∂σ and spot before proposing a test. No context-free checks.
- Rule 0: a check must be able to fail for the reason it names; computed expected values; units on every figure; check the transcript before asserting a decision of mine is missing.
- No secrets in chat, repo or logs. Reads on the box through `bin/roq.sh` as `merdian_ro`; the engine stream authors any grant SQL and I apply it. Never root CC in `~/meridian-engine`; one CC session per tree; every run under `ulimit -v`; CC in the plain SSM shell.
- Every CC step: the start command, then the exact prompt. At a CC permission screen, answer with the bare option number. Each SQL query in its own block. Every command labelled with the box and shell.
- Never name the reference product in artifacts ("the parity target"). Do not build on the ICT signal stream.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: this series keeps `MR_FOIn_close_inputs.md`, `MR_FOIn_session_prompt.md`, pre-registrations and CC prompts under `claude/futoi/`; update, do not duplicate.
