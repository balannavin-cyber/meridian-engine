# MR-OFL9 session prompt - order-flow layer for MERIDIAN (series MR-OFL; continues MR-OFL8, written Mon 2026-11-16 ~19:00 IST)

**Read first, before asking me anything** (project knowledge, `claude/`): `MR_OFL8_close_inputs.md` (state, evidence, owed list; section 3 is the order), `tape_stage_2b_build_gate_record_2026-11-15.md`, `tape_r8g_live_day_record_2026-11-16.md`, `rulings_mr_ofl8.md`, `rulings_mr_ofl8_addendum_2026-11-15.md`, `2b_writer_plan.md`, `rulings_s105_tape_w.md`, `MR_OFL7_close_inputs.md`, `tape_stage_2a_record_2026-11-12.md`, `tape_preregistration_v0.4.md` (binding), `anon_plug_RESULT_S104.md` (binding), `MERDIAN_Deployment_Topology.md`. Read the documents before you ask me to check anything.

**Track with a task list**, one task per item; DONE only on PASS evidence I paste.

## State at MR-OFL9 open (detail in the close inputs)

- Phase B `56bf055` is the committed head (not on `main`). The 2b writer is **built and gated at x1 on Local, uncommitted, unpushed**: 190/190 mutants caught, 35/35 guards, EXIT=0; LF export (1,553 files) verified; `--write fake` gate mode, peak compare and `--slice-from` built and self-tested.
- Box R8-G file-only live day Mon 2026-11-16 passed: 82 rows, errors 0, peak RSS 577.6 MB, largest re-emit 13,833 rows.
- **Not yet run:** the two real slices (11-06 ooo and 11-04 clean, from 14:00), the three real-day runs, the x5 matrix. Local was held at the 1,200 MB free-memory floor (1,198 MB at 18:21).
- **Rulings owed from me:** R8-J (`MemoryMax` 900M, box criterion at or below 800 MB, Local +100 MB), the L-j limit with the runbook line, the calibration margin above 14,000 rows.
- First live 2b day: earliest Mon 2026-11-23 (11-24 is an exchange holiday).

## Order of work

1. **Local:** I free memory and confirm at or above 1,200 MB. Retry prompt for CC (send as is):
   "Run the two real slice smokes, one at a time, with the floor wrapper. First show me `_l2_logs\2b_slice_launch.sh` and stop. After I approve: 11-06 ooo `--write fake --slice-from 14:00`, then 11-04 clean `--write fake --slice-from 14:00`. Report for each: duration, scripts, rows sent, withheld, first and slowest cycle wall_s, W0-W4, and whether the first write sends the full day. No commit, no push, no database."
2. Suite from the refreshed export plus both tools' `--selftest`; three real-day runs; my x5; commit and push only on my word.
3. Box suite at the committed head (Python 3.10; outside 08:30-15:40 IST), install note section 11, `cli live --check`, `cli db-literal-check`.
4. Engine stream: `tape_w_password.py`, Read 1, cleanup SQL, E-1/E-2/E-4, E-6, the `''` confirmation.
5. Saturday calibration (earliest 2026-11-21), Sunday gate run, first live 2b day.

## Standing rules (binding)

- **Security first.** No secrets in chat, repo, `/tmp` or logs. No `service_role` on the tape box. The engine stream owns write grants and authors the SQL; I apply it; nothing is applied without my approval. Rule 19: never `cat`, `grep` or `bash -x` an env file.
- Every command in full, **labelled with the box and shell every time**: Local = PowerShell; retail = bash `ubuntu@ip-172-31-30-166` in tmux `tape`; production = `ssm-user@ip-172-31-35-90`. Box clocks are UTC; give times in IST. Each command with the exact output that means PASS. Rule 21: `Tee-Object`, not `*>`.
- No production-box test or build 08:30-15:40 IST Mon-Fri; no heavy jobs on the retail box 08:30-15:45. Local may run CC at any hour (`TAPE_RULE23_OVERRIDE_R1=1`; never approve "don't ask again" for it), one CC session at a time, one heavy job at a time, floor 1,200 MB.
- CC: plan on Opus, STOP, build on Sonnet; I paste permission screens and you answer with the bare option number. Check whether a prompt line is above or below the working marker before saying what has run. Use `python -B` for export runs.
- Rule 0: a check must be able to fail for the reason it names; computed expected values; units on every figure; check the transcript before asserting an operator decision is missing.
- Pre-registration discipline: no tape-vs-outcome query before the one scoring run.
- Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol: the series keeps `MR_OFLn_close_inputs.md`, `MR_OFLn_session_prompt.md`, `rulings_mr_oflN.md` under `claude/`; update, do not duplicate.
