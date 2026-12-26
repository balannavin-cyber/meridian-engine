# MR-OFL2 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL1, written Tue 2026-11-03 ~08:15 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL1_close_inputs.md` (state, rulings, next actions, lessons; section 3a has the review findings and the Muhurat correction), `tape_T1a_g3_result_2026-11-02.md`, `tape_preregistration_v0.2.md` (binding), `tape_design_v0.1.md`, `cc_prompt_tape_t0_1_watchdog_muhurat.md`, `MR_OFL1_t0_1_afternoon_run_list.md` (the exact commands and PASS lines for the Tuesday evening T0.1 run), `tape_T0_state_2026-11-01.md` (older; MR_OFL1_close_inputs supersedes it). Verify the close inputs by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL2 open

- Engine `main` `a1636b9` (T0 + T1a). Installed recorder is T0 `a2694081d1fe`; it has recorded live since Mon 2026-11-02 (G2 accepted in substance, G3 PASS). Pre-registration v0.2 is committed and binding.
- **T0.1 (silence watchdog + Muhurat support + counter fixes):** `staging` branch `tape/t0-1`, head `1682b52` (edit pass after an independent review found no blocker: `on_frame` containment with `frame_errors`; install guard with dedicated exit code 10; **Muhurat F&O close 15:40, stop 15:50, per NSE/FAOP/76940**; processor accepts a special close to 15:40). **Nothing has been run on `1682b52`**: the afternoon list `docs/tape/T0_1_afternoon.md` (suites, mutants, P7, P8, fenced real-S3 rehearsal, after 15:45 IST) decides whether it installs. Ask me where that stands; do not assume. Remaining after it: my confirmation of the circular line in the PDF, merge from Local, install. Muhurat (Sun 8 Nov, F&O normal market 14:20-15:40 IST) is recorded only if T0.1 is installed by then, and needs a manual Kite refresh and token write before 13:55.
- Tue 3 Nov is NIFTY expiry day; the recorder runs on T0 that day. I do the Kite refresh, token steps and checks; ask me for the 15:50 daily report numbers.

## Order of work

1. T0.1: read the results of the afternoon run list (suites, mutants, P7/P8, fenced rehearsal), me merging from Local, install commands and the fenced rehearsal, then the install gate.
1a. Sun 8 Nov Muhurat run: token refresh, timer check, 14:00 liveness check, daily report after 15:50, T1a processor (expect `NOT EVALUATED (special session)`).
2. Read Tuesday's daily report and, if I have processed it, the T1a G3 output for 2026-11-03; compare gap and watchdog counters with day 1.
3. Scoring harness with planted truth, then the scoring SQL for H-A and H-B; hash it before any tape-vs-outcome query.
4. T1b: cycle aggregator and T1/T2/T3 event detectors against the merged chain events (E1/E2) in the pre-registration.
5. Then, in order: DB sidecar `tape_*` tables, contract and heartbeat, live classification in shadow, operator-only `/tape` Marketview page, runner move to the production box after G5 and the t3.medium resize.

## Standing rules (binding)

- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. On the retail dev clone `origin` is the engine (read-only key), `staging` is the only push target; on Local the staging remote is `tape-staging`. `main` changes only by me from Local.
- Operator-only: no retail tape now. Retail may later compute per user from the user's own broker session (hidden mechanism OK, hidden provenance not).
- Every command in full, naming the box and shell: Local = PowerShell `PS C:\GammaEnginePython>`; retail = bash `ubuntu@ip-172-31-30-166`; production = `ssm-user@ip-172-31-35-90`. Box clocks are UTC. Each command with the exact output that means PASS. Never give me a command to run on the MR-S4 side; that session gives its own.
- No heavy jobs on the retail box 08:30-15:45 IST; no production-box test runs 08:30-15:40.
- CC runs inside tmux; no `/clear` between plan and build; resume with `cd ~/meridian-tape-dev && claude -c`. At a CC permission prompt: the option number only.
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled. Diagnose from evidence before naming a cause. Every figure carries its unit.
- Secrets only on the box or in the password manager; never in chat (a token was pasted once; tokens expire daily).
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the MR-OFL series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md` and `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.
- Retail box is shared with the retail sessions (MR-S4/S5): check memory with `free -m` and the `pgrep -x claude` listing before heavy jobs; closing a retail session is the retail side's call.

## Hashes (sha256, first 16 hex)

- `MR_OFL1_close_inputs.md` `6998998f834b7ac3`
- `tape_preregistration_v0.2.md` full file sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`
