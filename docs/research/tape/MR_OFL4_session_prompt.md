# MR-OFL4 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL3, written Thu 2026-11-05 ~07:00 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL3_close_inputs.md` (state, rulings, next actions; section 4 is the order of work), `tape_preregistration_v0.3.md` (binding), `cc_prompt_tape_exploration.md`, `MR_OFL2_close_inputs.md` (build table and findings list, still valid), `muhurat_2026-11-08_checklist.md`, `anon_plug_RESULT_S104.md` (binding for how anything reads the database), `cc_prompt_tape_scoring.md`, `rulings_mr_ofl2.md`, `tape_design_v0.1.md`. Verify the close inputs by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL4 open

- Thu 5 Nov: recorder T0.1 `0b29f9e7d14c` is recording (token updated and profile check PASS); SENSEX expiry day; NIFTY front expiry 2026-11-09. Day 2026-11-05 is the first confirmatory day under v0.3. Muhurat timer set for Sun 8 Nov 13:55 IST.
- Pre-registration v0.3 binding (`072aa38`). Exploration set 2026-11-02/03/04 is never scored. Exploration head `bc14f18` on `tape-staging/tape/exploration`.
- S-window group-count study (windows 15/30/60/90 min) was mid-run in CC on Local (`C:\wt-tape-x`): `swindow.py` created and wiring awaiting its test run. Check its state first; the work and the commit are owed.
- `/tape` page is live (`tape_ro` path, email-gated, token expires 2027-11-04). `marketview_ro` is never widened.
- No tape-vs-outcome scoring has run. Extraction (counts, manifest) is allowed; scoring is not.

## Order of work

1. Land the S-window study (summary rows pasted; byte-identical check; `SHA256SUMS`; commit; push), then decide the window and draft v0.4 (six candidates plus group-count evidence; the `score.py:285-290` one-bar-late fix with the defect recorded); hash and commit it before any confirmatory day is joined.
2. Thursday and Friday recorder routine (08:52 liveness, 09:25 S3, 15:50 report) then T1a -> T1b -> `load_day` for 2026-11-05 and 2026-11-06. Sun 8 Nov Muhurat per the checklist.
3. SENSEX band ruling from me (+/- 20 or +/- 25); config change installs after 15:45, applies from Fri 6 Nov.
4. Flow-vs-book per wall: spec and Lovable prompt for the EOD `/tape` page (tape tables only; HIT / ABSORBED / THINNING / QUIET; OI build; depth; no spot or chain overlays). Staging with `--base=/staging/`, guard scan gating the rsync, promote after 15:45.
5. Owed read-backs (`roq.sh` count as `merdian_ro`; dry `run_extract.sh`), housekeeping, Local worktree removal, December scoring run (>= 6 expiries per index or >= 30 trading days from 2026-11-05).

## Standing rules (binding)

- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. Retail dev clone: `origin` = engine (read-only), `staging` = the only push target; Local: `origin` = engine (operator pushes `main`), `tape-staging` = staging. `main` changes only by me from Local. New CC worktrees on Local are cut from `main` (or the branch they depend on); `git branch --unset-upstream` after cutting from a staging branch.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell `PS C:\GammaEnginePython>` (prompt text never inside the code block); retail = bash `ubuntu@ip-172-31-30-166` in tmux session `tape` (never the MR-S5 session `cc`); production = `ssm-user@ip-172-31-35-90`; engine box for Marketview deploys. Box clocks are UTC. Each command with the exact output that means PASS. Never give me a command for the MR-S4/S5 side.
- No heavy jobs on the retail box 08:30-15:45 IST; no production-box test runs 08:30-15:40. Local may run CC and tests at any hour, one CC session at a time.
- CC: plan on Opus, STOP, build on Sonnet (I switch `/model` myself); no `/clear` between plan and build; at a permission prompt the option number only; allow `Bash(python *)` per session. New database/chain-side code goes in its own `services/` package.
- Marketview deploys: Lovable builds, engine box `~/meridian-connect` builds staging with `--base=/staging/`, scan gates the rsync, promote script dry-runs unless `GO`. Never click Publish in Lovable.
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled; fixtures carry real data's precision; diagnose from evidence before naming a cause; every figure carries its unit; examples are labelled illustrative.
- Pre-registration discipline: no tape-vs-outcome query, agreement, lead or range-by-group on real data before the one scoring run. Exploration-set work is counts and descriptions only until a hashed v0.4 says otherwise.
- No component reads the database with the anon key. Secrets only on the box or in the password manager; never in chat.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.

## Hashes (sha256)

- `MR_OFL3_close_inputs.md` first 16 hex `902dadb25c53f7ef`
- `tape_preregistration_v0.3.md` full `5bb20731394b77311ff2d23915ec31d4de66982dc8b1b5c48e2c294d363c4252`
- `tape_preregistration_v0.2.md` full `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`
