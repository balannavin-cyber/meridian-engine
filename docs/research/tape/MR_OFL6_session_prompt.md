# MR-OFL6 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL5, written Tue 2026-11-10 ~10:10 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL5_close_inputs.md` (state, rulings, order of work; section 3 is the order), `rulings_mr_ofl5_addendum_2026-11-09.md` (authoritative status of R-F, R-G, R-H and the owed list), `rulings_s105_tape_w.md` (engine stream: the `tape_w` role, apply order, password method), `rulings_mr_ofl5.md`, `tape_live_flow_vs_book_spec_v0.3.md`, `tape_preregistration_v0.4.md` (binding), `MR_OFL4_close_inputs.md`, `anon_plug_RESULT_S104.md` (binding for how anything reads the database), `MERDIAN_Deployment_Topology.md`. Verify `MR_OFL5_close_inputs.md` by sha256 against the hash below; a mismatch means another session changed it: read the new version, say so, carry on. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL6 open (see the close inputs for the detail)

- **Writer W, R-F step one:** built; verified on Local; on the box 14 guards PASS. The full 42-step box suite is **owed**: the 2026-11-10 07:48 IST run was refused by the rule 23 guard from 08:30 (calendar-blind: no box suite 08:30-15:40 Mon-Fri, holidays included). Run it from 15:40 IST.
- **Live runner stage 2a (file-only), CC on Local, branch `tape/live-l2` from `a861d02`, plan `docs/tape/L2_live_runner_plan.md`:** Phase A (runner, sources, lifecycle, restart, security guards) was being built and gated when MR-OFL5 closed; Phase B (epochs, dbshape, replay changes) is not started and needs my go-ahead. Real-day gate for Phase A is 5 runs; the full 18 is Phase B's. Local disk was cleared to about 10 GB.
- **`tape_w`:** role created and granted Tue ~08:54 IST; read-back matched except the `pg_policies` list (10 rows expected), which I still owe you. No password yet. Password step, V2, V3, V5 and the login proof come after the install creates `tapelive` and `/etc/tape-live/`. Contract INSERT waits for the writer-start day.
- **Dates:** stage 2a manual start Wed 2026-11-11 08:50-09:20 IST (file-only, timer not enabled); stage 2b Thu 2026-11-12 at earliest; next exchange holiday 2026-11-24.

## Order of work

1. CC Phase A report: review it with me against the security rules, mutant by mutant (caught for the intended reason, not by a crash); lifecycle and restart guards shown able to fail; the 5 real-day runs; deviations; what was not tested. Then advise on Phase B.
2. Paste-backs I owe: `pg_policies` for `tape_w`; S3 read check on the box; `roq.sh` grep for the env file of the existing read-only DSN. Compare against the draft; give the same to the engine stream.
3. From 15:40 IST on the production box: the full suite (on the Phase A head if pushed and passed, else `a861d02`); then the install steps, the recorded-day rehearsal (not at the same time as the suite), the password step.
4. Wed 2026-11-11: manual start of the file-only runner; read the heartbeat, metrics and arrival logs; take the stage-2 measurements.
5. Thu at earliest: stage 2b, contract INSERT, `cycle_health`, ceilings.
6. Lovable page update (newest `live_run_id`, labels exempt, `wall` lowercase), R-D stage 2 ruling, R-H, merge to `main` by me from Local, the rest of the addendum's owed list.

## Standing rules (binding)

- **Security first.** No secrets in chat, repo, `/tmp` or logs. No `service_role` on the tape box. The engine stream owns write grants and authors the SQL; I apply it; nothing is applied without my approval. Rule 19: never `cat`, `grep` or `bash -x` an env file. No component reads the database with the anon key. Do not change anything only the engine stream is authorised to change.
- Tape code lives in `meridian-engine`; staging repo `balannavin-cyber/meridian-tape-staging`. Local: `origin` = engine (I push `main`), `tape-staging` = staging. `main` changes only by me from Local. CC pushes only `tape/*` to `tape-staging`.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell; retail = bash `ubuntu@ip-172-31-30-166` in tmux session `tape`; production and Marketview host = `ssm-user@ip-172-31-35-90`. Box clocks are UTC. Each command with the exact output that means PASS.
- No production-box test or build runs 08:30-15:40 IST on any Mon-Fri; no heavy jobs on the retail box 08:30-15:45. Local may run CC and tests at any hour (`TAPE_RULE23_OVERRIDE_R1=1`, ruling R-1), one CC session at a time.
- CC: plan on Opus, STOP, build on Sonnet; option number only at permission prompts; do not approve a "don't ask again" for the override variable; Local scope `C:\tape_data` read-only. Never click Publish in Lovable.
- Rule 0: a check must be able to fail for the reason it names; expected values computed, never recalled; diagnose from evidence before naming a cause; every figure carries its unit.
- Pre-registration discipline: no tape-vs-outcome query before the one scoring run; do not tune label rules by what price did afterwards on days from 2026-11-05.
- Read the project docs before asking me to check anything. Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.

## Hash

`MR_OFL5_close_inputs.md` sha256 `0ad9a035c1ef0a8f4de2c589b9b6962760e86c7b32afca3c2619fd519ef6a028`
