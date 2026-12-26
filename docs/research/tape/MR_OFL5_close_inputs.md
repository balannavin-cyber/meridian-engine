# MR-OFL5 close inputs (written Tue 2026-11-10 ~10:05 IST; series MR-OFL; next session MR-OFL6)

Read with: `rulings_mr_ofl5.md`, `rulings_mr_ofl5_addendum_2026-11-09.md` (the authoritative status of R-F, R-G, R-H and the owed list), `rulings_s105_tape_w.md` (engine stream, the `tape_w` role), `tape_live_flow_vs_book_spec_v0.3.md`, `tape_preregistration_v0.4.md` (binding), `MR_OFL4_close_inputs.md`. Every figure below is traced to evidence pasted in MR-OFL5; the addendum carries the numbers.

## 1. State at close

- **Recorder / offline:** T0.1 recording; Muhurat Sun 2026-11-08 PASS (22 segments per symbol, 0 failed uploads, T1a `NOT EVALUATED (special session)`). Pre-registration v0.4 binding; confirmatory counting from 2026-11-05; no tape-vs-outcome scoring has run.
- **Writer W, R-F step one (rebuild only symbols whose filtered token map changed):** built on `tape/live-l0` (`1140f64`, guard-pin fix `a861d02`). Local: guards 14/14, mutants 28/28 x5, three-day gate PASS. Box: replay byte-identical, 14:35 cycle 235.55 s -> 143.83 s, 14 guards PASS. **Full 42-step suite on the box is NOT yet a pass**: the 07:48 IST run was refused by the rule 23 guard from 08:30 (see addendum). R-F is "verified on the box" only after a PASS run at or after 15:40 IST.
- **Live runner stage 2a (file-only), CC on Local, branch `tape/live-l2` from `a861d02`:** plan approved with changes; Phase A (runner, sources, lifecycle, restart, security guards a-e) in progress at close. At ~09:50 IST: 21 guards pass; the 19 new mutants were running once each. Phase B (epochs, dbshape, replay changes) not started and needs the operator's go-ahead. Local disk: C: was at 471 MB free, now cleared to about 10 GB.
- **Write path:** role `tape_w` created and granted (operator applied Tue ~08:54 IST). Read-back matches (flags, 10 grants, RLS on all four tables, `gex_cycle_history` text); the `pg_policies` list is not yet pasted, so the apply is not confirmed. No password yet: it cannot log in. `service_role` stays off the tape box.
- **Display tables (applied 2026-11-07):** `tape_live_cycle/events/wall/label`. Database keys, conflict targets and the epoch rule are in the addendum (R-G items 3-4).
- **Page (`/tape`):** L1 built in Lovable earlier; the newest-`live_run_id` filter (labels exempt, label `wall` lowercase) is owed.

## 2. Rulings made in MR-OFL5 (details in the addendum)

- **R-F** step one built; step two (`extend_meta`) held.
- **R-G:** stage 2a is file-only (Wed 2026-11-11, manual start, timer installed but not enabled); stage 2b writes through `tape_w` (earliest Thu 2026-11-12); `live_run_id` is a per-symbol rebuild epoch; no DELETE; `D` lines are file-only; a within-epoch event drop bumps the epoch; labels are exempt from the newest-run filter; contract INSERT on the writer-start day; password by SCRAM verifier generated on the box into `/etc/tape-live/tape-w.env`.
- **Q-2 (operator):** Phase A real-day gate = 5 runs (11-06 clean/late/out-of-order, 11-04 clean, 11-05 clean, at most 3 in parallel); the full 18-run matrix is the Phase B gate only.
- **R-1 confirmed** (`rulings_mr_ofl2.md`): on Local the tape harnesses run at any hour with `TAPE_RULE23_OVERRIDE_R1=1`; on the box the suite has no override.
- **R-H (owed, undecided):** calendar-aware box test refusal. Logged, not built.

## 3. Order of work for MR-OFL6

Times are IST. The suite window is calendar-blind: no box suite, test or build 08:30-15:40 Mon-Fri, holidays included.

1. **CC Phase A report** (when it arrives): every new mutant caught for the intended reason (not by a crash); lifecycle and restart guards shown able to fail; secrets, read-only and bounded-sql guards; the 5 real-day runs; deviations; what was not tested; pushed to `tape-staging tape/live-l2` only. Operator reviews; I advise before any approval of Phase B.
2. **Paste-backs still owed from the operator:** `pg_policies` for `tape_w` (expect 10 rows); S3 read check on the box; `roq.sh` grep (which env file holds the existing read-only DSN). Give the same `pg_policies` output to the engine stream.
3. **From 15:40 IST, production box:** full suite (`( ulimit -v 700000; /usr/bin/time -v bash tests/run_offline.sh )`, 42-51 min), on the Phase A head if it is pushed and passed its Local gates, else on `a861d02`. Not concurrently with the rehearsal. Then install steps 0-5 from `docs/tape/L2_live_runner_install.md` (the DSN copy without printing it; Rule 19), the recorded-day rehearsal outside 08:30-15:40, and the password step (engine stream posts the script once `tapelive` exists), V2, V3, V5 and the login proof.
4. **Wed 2026-11-11 08:50-09:20:** manual start of the file-only runner; read `heartbeat.json`, `live_metrics.csv`, `arrival_log.csv`. Measurements to take: chain-run readability lag, segment arrival lag against S3 LastModified, cycle time and memory with the engine live, drop-triggered epoch bumps.
5. **Thu 2026-11-12 at earliest:** stage 2b (Phase B built and gated, V1-V5 and login proof PASS), contract INSERT after the first cycle writes both symbols, `cycle_health` read, ceilings tuned.
6. Lovable page update (newest-run filter, labels exempt); R-D stage 2 ruling; R-H; merge to `main` by the operator from Local; remaining owed items in the addendum.

## 4. Things I got wrong in MR-OFL5 (so they are not repeated)

- Said the box suite could run on the 2026-11-10 holiday; the guard is calendar-blind and refused from 08:30. The suite window is Mon-Fri 08:30-15:40 on the box, always.
- Said a Wed shadow day was possible before the S3 poller, chain reader and DB client existed; corrected, they are the stage 2a build.
- Estimated the box suite end as "about 08:32"; the file time is 08:30:19.

## 5. Binding rules (carry unchanged)

- **Security first.** No secrets in chat, repo, `/tmp` or logs; no `service_role` on the tape box; the engine stream owns write grants and authors the SQL; the operator applies it; nothing is applied without approval. Rule 19: never `cat`, `grep` or `bash -x` an env file. No component reads the database with the anon key.
- DONE only on PASS evidence pasted by the operator. Full commands, labelled by box and shell every time (Local = PowerShell; retail = `ubuntu@ip-172-31-30-166` in tmux `tape`; production = `ssm-user@ip-172-31-35-90`); box clocks are UTC.
- CC: plan on Opus, STOP, build on Sonnet; option number only at prompts; push only `tape/*` to `tape-staging`; Local `C:\tape_data` read-only; one CC session at a time. Never click Publish in Lovable. `main` changes only by the operator from Local.
- Rule 0: a check must be able to fail for the reason it names; expected values computed; diagnose from evidence before naming a cause; units on every figure.
- Pre-registration discipline: no tape-vs-outcome analysis before the one scoring run; do not tune label rules by what price did afterwards.
- Read project docs before asking the operator to check anything. Session close is when the operator says so; no reminders. Never mention sleep or rest.
