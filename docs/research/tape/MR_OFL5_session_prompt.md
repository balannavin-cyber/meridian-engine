# MR-OFL5 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL4, written Sat 2026-11-07 ~06:00 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL4_close_inputs.md` (state, rulings, next actions; section 3 is the order of work), `rulings_mr_ofl4.md`, `tape_live_flow_vs_book_spec_v0.1.md`, `lovable_prompt_tape_flow_vs_book.md`, `MR_OFL3_close_inputs.md` (the `/tape` page build record and the filed-for-the-record list), `tape_preregistration_v0.4.md` (binding), `muhurat_2026-11-08_checklist.md`, `anon_plug_RESULT_S104.md` (binding for how anything reads the database), `MERDIAN_Deployment_Topology.md` (Marketview serving and staging). Verify the close inputs by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL5 open

- Flow-vs-book per wall, hybrid live + EOD. **L0 built** (CC, Local): branch `tape/live-l0` head `0a1c681` on `tape-staging`; guards 12/12; real-day gate PASS on 11-04/05/06 (byte-equal to offline, labels 300/300); SQL authored, **not applied**. Owed: ls-remote line, mutant x5 on final code, full `run_offline.sh` on Linux, `.gitignore` negation (O-9).
- **L1 page built in Lovable** (`meridian-connect` HEAD `4ea845f`, 17 of 17 vectors in the preview, no dependency change). **Not built on staging, never seen on real data.**
- **Carried from MR-OFL4, first task: staging guard and build** on `ssm-user@ip-172-31-35-90` (the production box; it also serves Marketview). `git rev-parse --short=7 origin/main` in `~/meridian-connect` already printed `4ea845f`. The exact staging-build command is not in project docs: look on the box (`ls ~/mv_*`, `docs/lovable_prompts/`) and at the first `/tape` deploy record in `MR_OFL3_close_inputs.md`; if still unclear, ask me for the command I ran then. Build with `--base=/staging/`, scan must gate the rsync, promote script `~/mv_promote_s105_tape.sh` is a dry run unless `GO`.
- Recorder T0.1 `0b29f9e7d14c` recording. **Muhurat Sun 8 Nov: timer 13:55 IST, token by 13:30**, T1a `NOT EVALUATED (special session)`.
- Pre-registration v0.4 binding. Confirmatory counting from 2026-11-05. No tape-vs-outcome scoring has run.

## Order of work

1. Staging guard and build of `4ea845f` (PASS: scan clean; `/staging/tape` loads through the email-gated path; console 17 of 17; no failed requests).
2. Real-data acceptance on staging, no tuning: page counts vs the L0 table (11-05 SENSEX 7/5/27/87; 11-05 NIFTY 0/0/1/62; 11-06 SENSEX 0/0/30/72 as HIT/ABSORBED/THINNING/QUIET, NO_READ the rest of 300). First confirm 11-04..11-06 are loaded in the six final tables. Promote only on my `GO`.
3. Spec v0.2 (do not edit v0.1).
4. Sun 8 Nov Muhurat per the checklist.
5. L2 preparation, needs my ruling R-D first; nothing runs on the production box 08:30-15:40 on trading days.
6. L0 closures (section 3 item 7 of the close inputs); merge to `main` only by me from Local.
7. Carried housekeeping and the December scoring run.

## Standing rules (binding)

- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. Retail dev clone: `origin` = engine (read-only), `staging` = the only push target; Local: `origin` = engine (operator pushes `main`), `tape-staging` = staging. `main` changes only by me from Local. New CC worktrees on Local are cut from `main` (or the branch they depend on); `git branch --unset-upstream` after cutting from a staging branch.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell `PS C:\GammaEnginePython>` (prompt text never inside the code block); retail = bash `ubuntu@ip-172-31-30-166` in tmux session `tape` (never the MR-S5 session `cc`); production and Marketview host = `ssm-user@ip-172-31-35-90`. Box clocks are UTC. Each command with the exact output that means PASS. Never give me a command for the MR-S4/S5 side.
- No heavy jobs on the retail box 08:30-15:45 IST; no production-box test or build runs 08:30-15:40 IST. Local may run CC and tests at any hour, one CC session at a time.
- CC: plan on Opus, STOP, build on Sonnet (I switch `/model` myself); no `/clear` between plan and build; at a permission prompt the option number only; allow `Bash(python *)` per session. New database/chain-side code goes in its own `services/` package. CC pushes only `tape/*` to `tape-staging`, never to `origin`; Local scope `C:\tape_data` read-only.
- Marketview deploys: Lovable builds, the box `~/meridian-connect` builds staging with `--base=/staging/`, scan gates the rsync, promote script dry-runs unless `GO`. **Never click Publish in Lovable.**
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled; fixtures carry real data's precision; diagnose from evidence before naming a cause; every figure carries its unit; examples are labelled illustrative.
- Pre-registration discipline: no tape-vs-outcome query, agreement, lead or range-by-group on real data before the one scoring run. **Do not tune the label rules by what price did afterwards on days from 2026-11-05.** Exploration-set work is counts and descriptions only.
- No component reads the database with the anon key. Secrets only on the box or in the password manager; never in chat.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.

## Hash

`MR_OFL4_close_inputs.md` sha256 `9add26deaa5ca61eaf243dcc8bc72fb7b925f7d43633bf7f14d737e9d6dfd971`
