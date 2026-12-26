# MR-OFL3 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL2, written Tue 2026-11-03 ~23:10 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL2_close_inputs.md` (state, findings, next actions; section 5 is the order of work), `rulings_mr_ofl2.md`, `muhurat_2026-11-08_checklist.md`, `tape_preregistration_v0.2.md` (binding), `anon_plug_RESULT_S104.md` (engine stream; binding for how anything reads the database — section 5), `cc_prompt_tape_scoring.md` (what the scorer is and what it refuses), `tape_design_v0.1.md`. Older: `MR_OFL1_close_inputs.md`, `MR_OFL1_t0_1_afternoon_run_list.md` (done; history only). Verify the close inputs by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL3 open

- Engine `main` `9268b9a` (T0.1 + T1b + T1-db + scoring). Installed recorder T0.1 `0b29f9e7d14c`; Wed 4 Nov is its first live day. Muhurat timer set for Sun 8 Nov 13:55 IST. Retail box `main` at `0b29f9e`.
- Sidecar `tape_*` live in MERIDIAN's Supabase with 2026-11-02 and 2026-11-03 loaded. `merdian_ro` read via `roq.sh` still owed.
- Scoring code hashed (`docs/tape/scoring_hashes.md` on `meridian-tape-staging` `main` `802a779`). No tape-vs-outcome query has run; the one real run is at ≥ 6 expiries per index or ≥ 30 trading days (~mid-December). Extraction (row counts, manifest) is allowed before then; scoring is not.
- Marketview reads through the S104 proxy; the anon key is gateway-only. A `/tape` page needs its own `tape_ro` role, token and email-gated nginx location, after the engine stream's revoke/rotate step. `marketview_ro` is never widened.

## Order of work

1. Wed 4 Nov routine on T0.1 (08:52 liveness incl. `watchdog_trips`/`frame_errors`/`frames_hb`; 09:25 S3; 15:50 report) → T1a → T1b (`cycle_day`, `export_chain` both symbols — NIFTY front expiry should now be 2026-11-10 — `chain_events_day`) → `load_day` 2026-11-04. Repeat Thu, Fri.
2. Owed read-backs on the production box via `roq.sh`: the six-table count as `merdian_ro`; a dry `run_extract.sh --from 2026-11-02 --to 2026-11-03` (first real test of `\pset` through `roq.sh`, `hist_spot_bars_1m` readability, the 30 s timeout, the S3 upload).
3. Sun 8 Nov Muhurat per the checklist; T1a `NOT EVALUATED (special session)`.
4. `/tape` page on the S104 shape (`tape_ro` role SQL + RLS policies, minted token, nginx location gated to the operator email, Lovable prompt, staging → guard → promote; G4 on three days) — only after the engine stream confirms the revoke/rotate is done.
5. Live classification in shadow; heartbeat row / intraday contract. Then housekeeping (close inputs section 5 item 6).

## Standing rules (binding)

- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. Retail dev clone: `origin` = engine (read-only), `staging` = the only push target; Local: `origin` = engine (operator pushes `main`), `tape-staging` = staging. `main` changes only by me from Local. New CC worktrees on Local are cut from `main` (or from the branch they depend on), `git branch --unset-upstream` after cutting from a staging branch.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell `PS C:\GammaEnginePython>` (prompt text never inside the code block); retail = bash `ubuntu@ip-172-31-30-166` in tmux session `tape` (never the MR-S5 session `cc`); production = `ssm-user@ip-172-31-35-90`. Box clocks are UTC. Each command with the exact output that means PASS. Never give me a command for the MR-S4/S5 side.
- No heavy jobs on the retail box 08:30–15:45 IST; no production-box test runs 08:30–15:40. Local may run CC and tests at any hour (R-1), one CC session at a time.
- CC: plan on Opus, STOP, build on Sonnet (I switch `/model` myself); no `/clear` between plan and build; at a permission prompt the option number only; allow `Bash(python *)` per session. New database/chain-side code goes in its own `services/` package (R-8).
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled; fixtures carry real data's precision (timestamps with microseconds). Diagnose from evidence before naming a cause. Every figure carries its unit.
- Pre-registration discipline: no tape-vs-outcome query, agreement, lead or range-by-group on real data before the one scoring run; `score.py` refuses without `--fixture` unless hashes match, manifest verifies, trigger met, no prior run.
- No component reads the database with the anon key (S104 §5). Secrets only on the box or in the password manager; never in chat.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.

## Hashes (sha256, first 16 hex)

- `MR_OFL2_close_inputs.md` `ab3fdf24ad8affcc`
- `tape_preregistration_v0.2.md` full file sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`
- `docs/tape/scoring_hashes.md` records: `scoring_extract.sql` `0baf9e9fda2042c8ac32229cb21ef4bed837c12355f1b7be53b6166030379d22`, `score.py` `7a1267d6d250f47bb381624558c2cb36eb8f3aa5306923f167827b0f257c9f57`, `wilcoxon.py` `e4dbace545f067c9c1ccc33184fd64bc18ee0f70c55c165c8084f0e72d5e1e84`, `run_extract.sh` `e586dfb7…93da` (full value in the ledger file)
