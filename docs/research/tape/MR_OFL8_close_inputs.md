# MR-OFL8 close inputs (written Mon 2026-11-16 ~19:00 IST on the operator's "EOS document"; series MR-OFL; next session MR-OFL9)

Read with: `tape_stage_2b_build_gate_record_2026-11-15.md` (every 2b build gate figure), `tape_r8g_live_day_record_2026-11-16.md` (the file-only live day), `rulings_mr_ofl8.md` (R8-A..R8-G, R8-F), `rulings_mr_ofl8_addendum_2026-11-15.md` (R8-H, R8-I, and R8-J proposals), `2b_writer_plan.md` (revision 2, section 16), `MR_OFL7_close_inputs.md`, `tape_stage_2a_record_2026-11-12.md`, `rulings_s105_tape_w.md`, `tape_preregistration_v0.4.md` (binding), `MERDIAN_Deployment_Topology.md`. MR-OFL8 ran Fri 2026-11-13 ~16:45 IST to Mon 2026-11-16 ~19:00 IST. Figures below were pasted by the operator or reported by CC; where I did not see a result the line says so.

## 1. State at close

- **Nothing committed, nothing pushed, no database touched by the 2b writer.** Working tree `C:\wt-tape-live`, branch `tape/live-l2` at `56bf055` (Phase B). Modified: `docs/tape/L2_live_runner.service.template`, `L2_live_runner_install.md`, `L2_live_runner_plan.md`, `services/tape_live/{cli,live_runner,live_sources}.py`, `tests/{tape_live_mutants,test_tape_live,tape_live_runner_equal}.py`. Untracked: `docs/tape/L2_live_runner_2b.service.template`, `services/tape_live/dbwrite.py`, `tests/tape_live/make_off_golden.py`, `tests/tape_live/off_golden_56bf055.json`, `tests/tape_live_write_checks.py`, `tests/tape_live_peak_compare.py`, `_l2_logs/`.
- **2b writer built and gated at x1:** R8-I (stop latch across days, root file `<out>/WRITE_LATCH.json`) and L-j (latch write failure) built red-first. Counts **190 mutants / 35 guards / 0 bad anchors**. Full suite **35/35 PASS**; full x1 **190/190 caught, 35/35 controls, EXIT=0** (Mon 07:35 start, done by 10:05 IST; `2b_x1_full_20261116_0735.log/.exit`). The single `MISSED` text match is the mutant id `M-W-MISSED-NO-STOP`, verdict CAUGHT.
- **LF export** of the uncommitted tree at `C:\wt-tape-live-lfexport`: **1,553 files** (CC's first figure 1,554 was wrong). Anchor check from the export (`anchor_check_lf.py`, EXPECT 190 / 35) and 35/35 suites and self-tests from the export passed (`2b_lfexport_suite_20261116_1013.log`, `2b_lfexport_suite2_20261116_1127.log`). The export was refreshed after the slice patch; the post-refresh suite has not been run.
- **Real-day gate tooling built:** `tests/tape_live_runner_equal.py --write none|fake` (fake = `FakeWriteShell` over a `FakeTable`, in-process; assertions W0-W4) and `tests/tape_live_peak_compare.py` (flag-off vs flag-on peak working set; criterion +100 MB, INCONCLUSIVE if the replay phase set the peak; a flag-on figure includes test-only FakeTable memory, so it is an upper bound). Both self-tested (`2b_wchk_red/green.log`, `2b_peakcmp_selftest.log`, `2b_wchk_full_suite_20261116_1107.log`). The `--write fake` mode had been in the plan but never built; found at the real-day step.
- **Slice smoke built:** `--write fake --slice-from HH:MM` (runner only, no replay, W0-W4 only; a slice PASS is not a gate PASS). Self-tested on the fixture (`2b_slice_red.log`, `2b_slice_green.log`). **The two real slices have not run:** held at the Local free-memory floor (1,198 MB at 18:21 against 1,200 MB; Firefox 1,405 + 405 + 142 MB, Chrome 625 + 222 + 178 MB, claude 285 MB). Wrapper `2b_slice_launch.sh` not launched.
- **Box R8-G file-only live day, Mon 2026-11-16 (box `ip-172-31-35-90`, `56bf055`, unit with `CPUQuota=100%`, `Nice=10`, `MemoryMax=734003200`):** PASS. 82 rows, errors 0, peak RSS **577.6 MB**, largest single re-emit **13,833 rows**. Detail and consequences in `tape_r8g_live_day_record_2026-11-16.md`. Margin to the proposed 600 MB box criterion is 22.4 MB and to `MemoryMax` 700M (734,003,200 B) is about 156 MB: the reason for R8-J below.
- **Retail box (`ubuntu@ip-172-31-30-166`):** Kite token refreshed Mon 07:2x IST, `PROFILE OK`, `tape-runner.timer` due 08:50 IST.

## 2. Operator rulings owed (proposals are the advisor's, not rulings)

1. **R8-J, memory.** Proposed: `MemoryMax` 700M to 900M in the 2b unit template; box flag-on criterion peak RSS at or below 800 MB, set from the measured file-only baseline (577.6 MB) plus headroom for the writer's row batches; Local criterion flag-on peak working set within +100 MB of flag-off (already stated; never confirmed). Note the 2a unit has 700M and `MemoryMax` kill is unconditional.
2. **Accept the L-j latch-write-failure limit** (a restart after `latch_write_failed` would write again), with the install §11 runbook line plus a clause to read the heartbeat `cause` before any restart. Alternative not built: have `start()` also honour the day sentinel (new mutants, new x1).
3. **Calibration margin** for a largest write above 14,000 rows (about 461 rows/s for R8-C's 30 s). The 13,833-row re-emit is already at 98.8% of that figure.

## 3. Owed, in order

**Local, CC-driven, one heavy job at a time (free-memory floor 1,200 MB; never lowered):**
1. Free memory (close Firefox, Chrome tabs); confirm free memory at or above 1,200 MB; send CC the retry (prompt in the MR-OFL9 session prompt). CC shows `2b_slice_launch.sh` first, then runs real slices one at a time: 11-06 ooo `--slice-from 14:00`, then 11-04 clean `--slice-from 14:00`. Report: duration, scripts, rows sent, withheld, first and slowest cycle wall_s, W0-W4, whether the first write sends the full day.
2. 35-guard suite from the refreshed export plus both tools' `--selftest`.
3. Three real-day runs with the wrapper, one at a time (11-04 clean, 11-05 clean, 11-06 ooo; flag-off, flag-on, then peak compare; about 2-3 h per day).
4. Operator's x5 matrix from the export (`--repeat 5`, 190 + 35 controls, about 12-16 h).
5. Commit only after x5 and on the operator's word; push only `tape/*` to `tape-staging` on word.

**Box and engine, after the commit:**
6. Box suite at the committed head (Python 3.10; re-measure a `live-2b-statements` run on the box first, Q-op-17 trigger above about 50 s per run). Window: no box suite 08:30-15:40 IST Mon-Fri.
7. Install note §11 (latch-failure line), `cli live --check`, `cli db-literal-check`.
8. Saturday calibration (earliest 2026-11-21) plus the operator's cleanup; Sunday gate run; cleanup before Monday.
9. First live 2b day under R8-D and R8-I: earliest **Mon 2026-11-23** (11-24 is an exchange holiday).

**Engine stream / operator:**
- `tape_w_password.py` with `TAPE_LIVE_W_DSN`; the "Read 1" SQL; cleanup SQL; E-1/E-2/E-4 reads; E-6.
- Engine confirmation that the offline path stores `''` in `label.reason` and `events.side`.
- Plan §16 "Not tested" paragraph is stale (says only the 15 R8-I mutants had run): CC to correct it with the runbook line.
- Carried: live-vs-offline equality 11-12; Lovable `/tape` update (R6-H, labels exempt, `wall` lowercase); R-D stage 2; R-H; `.gitattributes`; operator merge to `main`; rehearsal-vs-replay byte comparison for `56bf055`.
- The livealgoorderflow review awaits two answers: is the comparison for /tape or for the retail product, and is a market-hours capture wanted.

## 4. Gate method (carry)

- Mutation testing with controls (x1 on Local, x5 by the operator); red first, then green. Detached runs through the PowerShell wrapper (1,200 MB free-memory floor, stamped log, `.exit` file). Use `python -B` for export runs: `python -I` ignores `PYTHONDONTWRITEBYTECODE` and wrote a stray `.pyc`.
- LF export of an uncommitted tree = `git -c core.autocrlf=false archive HEAD` plus the changed or untracked files with CR stripped.
- Asserted, not proven able to fail: the POSIX pid-alive refusal in `write-clear` (no mutant; only the box suite exercises it).

## 5. Things I got wrong in MR-OFL8 (so they are not repeated)

- I listed `--write fake` in the plan as if built; it was found missing at the real-day step.
- I ran the box read-back block before the start block, wrongly ordered, on the operator's side (service was inactive).
- My hypothesis for the first write-checks self-test failure (labels vs epochs) was wrong; the cause was the expected state turning every empty value into NULL instead of following the DDL's NOT NULL set.
- The slice-smoke instruction sat unsent in CC's input for about 6 h before I spotted it from the attachment. Look at whether a prompt line is above or below the working marker before saying what has run.
- CC's expected file count 1,554 was wrong (1,553). Verify counts from the log.
- Floor refusals at 1,185 MB and 1,109 MB: handled by freeing memory; the floor is never lowered.

## 6. Binding rules (carry unchanged)

- **Security first.** No secrets in chat, repo, `/tmp` or logs. No `service_role` on the tape box. The engine stream owns write grants and authors the SQL; the operator applies it; nothing is applied without approval. Rule 19: never `cat`, `grep` or `bash -x` an env file (`/etc/tape-live/tape-live.env` is `600 tapelive:tapelive`). No component reads the database with the anon key. Never approve a "don't ask again" for `TAPE_RULE23_OVERRIDE_R1`.
- Rule 0 (a check must be able to fail for the reason it names; expected values computed; units on every figure). Rule 21 (`Tee-Object`, not `*>`). Rule 23 (no production-box test or build 08:30-15:40 Mon-Fri IST; Local uses `TAPE_RULE23_OVERRIDE_R1=1`). Rule 24 (code reaches the box only by pushed commit).
- DONE only on PASS evidence pasted by the operator. Commands in full, labelled by box and shell (Local = PowerShell; retail = `ubuntu@ip-172-31-30-166` in tmux `tape`; production = `ssm-user@ip-172-31-35-90`); box clocks are UTC.
- CC: plan on Opus, STOP, build on Sonnet; the operator pastes CC permission screens and the advisor answers with the bare option number only; push only `tape/*` to `tape-staging`; `main` changes only by the operator from Local; `C:\tape_data` read-only; one CC session at a time.
- Pre-registration discipline: no tape-vs-outcome analysis before the one scoring run.
- Read project docs before asking the operator to check anything. Session close is when the operator says so; no reminders. Never mention sleep or rest; never suggest pausing or ending.
