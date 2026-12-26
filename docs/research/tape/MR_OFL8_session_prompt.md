# MR-OFL8 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL7, written Fri 2026-11-13 ~16:45 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL7_close_inputs.md` (state, evidence, owed list; section 3 is the order), `rulings_mr_ofl7_q1_r6h_2026-11-13.md` (Q-1, R6-H), `tape_phase_b_gate_record_2026-11-13.md`, `tape_stage_2a_record_2026-11-12.md`, `MR_OFL6_close_inputs.md` (Phase A evidence and recorder state), `rulings_mr_ofl6.md`, `rulings_mr_ofl5_addendum_2026-11-09.md`, `rulings_s105_tape_w.md` (the `tape_w` role, apply order, password method), `tape_live_flow_vs_book_spec_v0.3.md`, `tape_preregistration_v0.4.md` (binding), `anon_plug_RESULT_S104.md` (binding for how anything reads the database), `MERDIAN_Deployment_Topology.md`, `docs/tape/L2_live_runner_plan.md` section 15 (Phase B deviations, in the repo at `56bf055`). Verify `MR_OFL7_close_inputs.md` by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL8 open (detail in the close inputs)

- **Phase B is committed and pushed:** `56bf0558e53c59772a316688bb7219233f3466d5` (two parents: `670ea84`, `88912ef`) on `tape-staging tape/live-l2` and on the engine `origin tape/live-l2`; not on `main`. 23 guards, 61 mutants; every Phase B gate PASS (x5 matrix, 9 real-day runs, LF export, anchor check, `C:\tape_data` manifest unchanged).
- **Rulings:** Q-1 accepted as built with a measured upsert-cost gate before stage 2b; R6-H approved.
- **Production box is at `88912ef`** (stage 2a done and measured on 2026-11-12). Phase B is not on the box; the full suite and the 3.10 guards at `56bf055` are owed.
- **Open decisions (mine):** `CPUQuota` (advisor recommended 100% with `Nice=10`, measured on the box), the upsert-gate method and thresholds.
- **I may have asked CC for the Q-1 upsert-gate plan** (`_l2_logs/Q1_upsert_gate_plan.md`, plan only). I will tell you what CC produced; review it before it is filed.
- **`tape_w`:** applied, no password yet. Stage 2b is Monday 2026-11-16 at the earliest.

## What the MR-OFL7 close filed (Fri 2026-11-13 ~16:33 IST)

New:
- `claude/MR_OFL7_close_inputs.md`: the state at close, the owed list in order, and a list of the advisor's own errors. sha256 `c29165b172ea7ec9e22f9beff589b65e2a77fcd7ce56fe28f164270ed2ee47bb` (the upload version matches it).
- `claude/MR_OFL8_session_prompt.md`: this prompt.

Updated:
- `tape_phase_b_gate_record_2026-11-13.md`: `56bf055` committed and pushed to both remotes; the 9-run matrix recorded as accepted on 2026-11-11; the post-edit guard and anchor results added; the Open list current.
- `tape_stage_2a_record_2026-11-12.md`: the Open list now shows Phase B as committed, pushed and gated, and not yet on the box.
- `rulings_mr_ofl7_q1_r6h_2026-11-13.md`: lists the rulings still owed from the operator (CPUQuota, the upsert-gate method and thresholds, R-D stage 2, R-H).

**Not seen at close (written into the docs as not yet seen):** CC's Q-1 upsert-gate plan (`_l2_logs/Q1_upsert_gate_plan.md`) and the output of the box fetch of `56bf055`. The full suite on the box is still owed; the Rule 23 window is open (15:40 to 08:30 IST).

## Order of work

Times are IST. The box suite window is calendar-blind: no box suite, test or build 08:30-15:40 Mon-Fri.

1. **Production box (`ssm-user@ip-172-31-35-90`), when I say I am there:** read `docs/tape/L2_live_runner_install.md` step 0 and the topology doc for the fetch route, fast-forward or check out `56bf055` in `~/wt-tape-live`, run the full suite detached (`setsid nohup`, `.exit` file, `( ulimit -v 700000; /usr/bin/time -v bash tests/run_offline.sh )`). PASS: exit 0, `OFFLINE PASS`, `TAPE LIVE GUARDS PASS (23/23)`, `TAPE LIVE MUTANTS PASS (61/61 caught x5, 23/23 controls x5)`, only the `DEX_RECOMPUTE` line matching `fail`. Then the 23 guards alone under Python 3.10.
2. **Q-1 upsert gate:** review the plan CC wrote, set thresholds with me, and decide the method (real figure from the 2b rehearsal against `tape_w`, not a scratch Postgres).
3. **CPUQuota decision**, then install the Phase B build (new `/opt/tape-live/<sha>` export), a recorded-day rehearsal outside 08:30-15:40 with that decision applied, then the `tape_w` password step with the engine stream, V2, V3, V5 and the login proof.
4. **Stage 2b, Monday 2026-11-16 at the earliest,** only with the above PASS: contract INSERT after the first cycle writes both symbols, `cycle_health`, ceilings. 2b is upsert-only: a D line is a no-op, no DELETE is ever issued.
5. Live-versus-offline equality for 2026-11-12 (Local commands), Lovable `/tape` update (R6-H, labels exempt, `wall` lowercase), R-D stage 2 ruling, R-H, `.gitattributes`, merge to `main` by me from Local, the engine-stream items (bucket-scoped S3 policy, hedgewall note).

## Standing rules (binding)

- **Security first.** No secrets in chat, repo, `/tmp` or logs. No `service_role` on the tape box. The engine stream owns write grants and authors the SQL; I apply it; nothing is applied without my approval. Rule 19: never `cat`, `grep` or `bash -x` an env file. No component reads the database with the anon key.
- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. Local: `origin` = engine, `tape-staging` = staging. `main` changes only by me from Local. CC pushes only `tape/*` to `tape-staging`; I push engine `origin`.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell; retail = bash `ubuntu@ip-172-31-30-166` in tmux session `tape`; production and Marketview host = `ssm-user@ip-172-31-35-90`. Box clocks are UTC. Each command with the exact output that means PASS.
- No production-box test or build 08:30-15:40 IST on any Mon-Fri; no heavy jobs on the retail box 08:30-15:45. Local may run CC and tests at any hour (`TAPE_RULE23_OVERRIDE_R1=1`, ruling R-1), one CC session at a time. Rule 21: `Tee-Object`, not `*>`.
- CC: plan on Opus, STOP, build on Sonnet. I paste CC permission prompts and you answer with the bare option number only; do not approve a "don't ask again" for the override variable. Local scope `C:\tape_data` read-only. Heavy matrices are run by me, outside CC, one at a time with Firefox and Chrome closed. Never click Publish in Lovable.
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled; diagnose from evidence before naming a cause; every figure carries its unit. Before asserting that something has or has not been run or accepted, look at the pasted screen or the transcript.
- Pre-registration discipline: no tape-vs-outcome query before the one scoring run; do not tune label rules by what price did afterwards on days from 2026-11-05.
- Read the project docs before asking me to check anything. Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.

## Hash

`MR_OFL7_close_inputs.md` sha256 `c29165b172ea7ec9e22f9beff589b65e2a77fcd7ce56fe28f164270ed2ee47bb`
