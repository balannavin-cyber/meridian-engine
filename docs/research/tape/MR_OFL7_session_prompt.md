# MR-OFL7 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL6, written Wed 2026-11-11 ~09:25 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL6_close_inputs.md` (state, evidence, owed list; section 3 is the order), `rulings_mr_ofl6.md` (this stretch's rulings and the corrections to the addendum), `rulings_mr_ofl5_addendum_2026-11-09.md` (R-F, R-G, R-H; read with the corrections in `rulings_mr_ofl6.md` section 3), `rulings_s105_tape_w.md` (the `tape_w` role, apply order, password method), `rulings_mr_ofl5.md`, `tape_live_flow_vs_book_spec_v0.3.md`, `tape_preregistration_v0.4.md` (binding), `anon_plug_RESULT_S104.md` (binding for how anything reads the database), `MERDIAN_Deployment_Topology.md`. Verify `MR_OFL6_close_inputs.md` by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL7 open (detail in the close inputs)

- **R-F step one is closed on the box** (suite at `a861d02`, detached run 2, PASS).
- **Phase A is done and pushed:** commit `670ea8401d457d283a8f01a7523fdc41b7d0adca` on `tape-staging tape/live-l2` (not on the engine `origin`, not on `main`). 21 guards, 47 mutants, x5 matrix by me, five real-day gates, LF export check: all PASS. The full 42-step **box suite on this head is owed**.
- **Phase B is being built by CC on Local, uncommitted** (epochs, `dbshape`, replay on epochs, `.db.csv` files beside the L0 files; 23 guards, 56 mutants). I will tell you where CC is. Before approving anything further, get from CC: the failing (Rule 0) first run of `live-epoch` and `live-dbshape`, the first 23-guard result (`_l2_logs/phaseB_guards_1.log`), the reason the restart guard's D restart point moved from 12:05 to 12:00 (it must be tied to the epoch behaviour and the case kept strict), and the 56-mutant anchor check (`56 mutants, 23 guards, bad anchors 0`).
- **Heavy Phase B gates are mine to run:** the 18-run real-day matrix (about 9 pairs, **10-15 h**, 2 side by side) and the x5 mutant matrix, outside CC, with `Tee-Object` logs. CC will stop and hand me the commands.
- **`tape_w`:** apply confirmed (`pg_policies` 10 rows); no password yet.
- **Dates (R6-B):** stage 2a manual start **Thu 2026-11-12 08:50-09:20 IST**; stage 2b Fri 2026-11-13 at the earliest; next exchange holiday 2026-11-24.
- Retail recorder was healthy on Wed 2026-11-11 (token written 06:46 IST, recording from 08:50:30 IST); my usual post-close checks apply.

## Order of work

Times are IST. The box suite window is calendar-blind: no box suite, test or build 08:30-15:40 Mon-Fri.

1. **Phase B with CC:** review what CC reports against the plan (guards red then green, mutants caught for the intended reason and not by a crash, the Q-1 volume report, no column stripped in the gate, `C:\tape_data` manifest identical before and after). Hand me the exact PowerShell commands for the 18-run and x5 matrices when CC stops; one heavy job at a time on Local and Firefox closed first. Advise before I approve the Phase B commit and push (`tape-staging tape/live-l2` only).
2. **From 15:40 IST Wed, production box (`ssm-user@ip-172-31-35-90`):** work out how the box gets `670ea84` (the branch is on `tape-staging`; the box took `tape/live-l0` from the engine origin earlier: read `docs/tape/L2_live_runner_install.md` step 0 and the topology doc first), fast-forward `~/wt-tape-live`, run the full suite detached (`setsid nohup`, `.exit` file, `( ulimit -v 700000; /usr/bin/time -v bash tests/run_offline.sh )`, 42-51 min). PASS: exit 0, `OFFLINE PASS`, step 41 `TAPE LIVE GUARDS PASS (21/21)`, step 42 `TAPE LIVE MUTANTS PASS (47/47 caught x5, 21/21 controls x5)`, only the `DEX_RECOMPUTE` line matching `fail`.
3. **Then, not at the same time as the suite:** install steps 0-5 (the DSN copy for step 3 is in the close inputs section 1; never print it), the recorded-day rehearsal outside 08:30-15:40 (the real production cycle time and peak memory; over 300 s is a stop), then the password step (engine stream posts the script once `tapelive` exists), V2, V3, V5 and the login proof.
4. **Thu 2026-11-12 08:50-09:20:** manual start of the file-only runner (stage 2a); read `heartbeat.json`, `live_metrics.csv`, `arrival_log.csv`; take the stage-2 measurements.
5. **Fri 2026-11-13 at the earliest:** stage 2b (Phase B built and gated, V1-V5 and login proof PASS), contract INSERT after the first cycle writes both symbols, `cycle_health`, ceilings.
6. Lovable page update (newest-epoch rule from `rulings_mr_ofl6.md` R6-H, labels exempt, `wall` lowercase), R-D stage 2 ruling, R-H, merge to `main` by me from Local, the rest of the owed list.

## Standing rules (binding)

- **Security first.** No secrets in chat, repo, `/tmp` or logs. No `service_role` on the tape box. The engine stream owns write grants and authors the SQL; I apply it; nothing is applied without my approval. Rule 19: never `cat`, `grep` or `bash -x` an env file. No component reads the database with the anon key. Do not change anything only the engine stream is authorised to change.
- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. Local: `origin` = engine (I push `main`), `tape-staging` = staging. `main` changes only by me from Local. CC pushes only `tape/*` to `tape-staging`.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell; retail = bash `ubuntu@ip-172-31-30-166` in tmux session `tape`; production and Marketview host = `ssm-user@ip-172-31-35-90`. Box clocks are UTC. Each command with the exact output that means PASS.
- No production-box test or build runs 08:30-15:40 IST on any Mon-Fri; no heavy jobs on the retail box 08:30-15:45. Local may run CC and tests at any hour (`TAPE_RULE23_OVERRIDE_R1=1`, ruling R-1), one CC session at a time.
- CC: plan on Opus, STOP, build on Sonnet; option number only at permission prompts; do not approve a "don't ask again" for the override variable; Local scope `C:\tape_data` read-only; heavy matrices are run by me, outside CC. Never click Publish in Lovable.
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled; diagnose from evidence before naming a cause; every figure carries its unit.
- Pre-registration discipline: no tape-vs-outcome query before the one scoring run; do not tune label rules by what price did afterwards on days from 2026-11-05.
- Read the project docs before asking me to check anything. Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.

## Hash

`MR_OFL6_close_inputs.md` sha256 `8c2092d407c53124354ca15b545d6dacfbf17290b2d193deda0f49e938229e26`
