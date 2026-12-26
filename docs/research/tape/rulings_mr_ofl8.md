# MR-OFL8 rulings (opened Fri 2026-11-13 ~16:34 IST)

Companions: `MR_OFL7_close_inputs.md`, `rulings_mr_ofl7_q1_r6h_2026-11-13.md`, `rulings_s105_tape_w.md`, `cc_prompt_tape_live_2b_writer.md`, `engine_request_tape_2b_2026-11-14.md`. Two CC plans, filed as saved: `Q1_upsert_gate_plan.md` (revision 2, sha256 `4641bd58...f0b9de32`) and `2b_writer_plan.md` (revision 2, sha256 `e453b606...d94db081`; saved before Q-op-16 and Q-op-17 were ruled). Box evidence: `tape_phase_b_gate_record_2026-11-13.md`, `tape_stage_2a_record_2026-11-12.md`. Pre-registration v0.4 binding; nothing here touches a label rule or a scoring threshold.

## 1. Rulings (operator)

R8-A to R8-C: Fri 2026-11-13 16:48 IST ("I'll go with all your recco"). R8-D and R8-E: 18:11 IST ("go"). R8-F: Q-op-1 to Q-op-15 by the operator pasting the advisor's feedback into CC (~18:45 IST); Q-op-16 and Q-op-17 at 18:56 IST ("go"). R8-G: Sat 2026-11-14 09:28 IST ("Lets do it").

| Id | Ruling |
|---|---|
| R8-A (Q-1 plan O-2, write path) | **Option B for the pre-2b gate, plus option A's stop rule on the first live 2b day.** B = a test-only re-dating of a recorded day (2026-11-06) to today, `trading_day` and `ts_ist` shifted together, sim clock, unit caps, writing as `tape_w` on the production box. Run on a **non-trading day**, so the rows sit under a date with no real session. The re-date path must be unreachable from the live unit (a flag the unit cannot pass, a guard and a mutant). |
| R8-B (Q-1 plan O-3, CPUQuota) | **`CPUQuota=100%`, `Nice=10` kept.** Applied in the box unit Sat 2026-11-14 and measured: heaviest cycle 156.1 s at 100% against 293.0 s at 50% (stage 2a record). The repo template still says 50%; corrected in the 2b build. |
| R8-C (Q-1 plan O-4, thresholds) | Accepted as suggested, set before any measurement and never loosened after a run: (i) max over the day of lag + `wall_s` <= 240 s, i.e. `wall_s` <= 220 s at the default 20 s lag; (ii) every single upsert statement <= 5 s, and the largest re-emit's total over cycle + events + wall + label <= 30 s; (iii) missed grid points 0 (sim-clock proxy: 0 cycles with lag + `wall_s` > 300 s; the real count is checked on the first live day); (iv) 0 `statement_timeout` cancellations, 0 idle-in-transaction terminations, 0 connection-limit refusals, 0 RLS refusals, 0 lock waits sampled, 0 other write errors; `tape_live_cycle_grain_uq` violations are **reported only**; (v) 0 stop-rule (item 7a) flags on drop bump cycles; flags on rebuild cycles reported, not failed. PASS needs (i) to (v) all passing at the CPUQuota 2b will run with. **Note (2026-11-14, not a change):** the largest write in one cycle on the box is 11,893 rows (14:15 on 11-06), not the plan's per-symbol 8,796, so (ii)'s 30 s needs about 400 rows/s. |
| R8-D (stop rule on the first live 2b day) | **Stop writing, keep running, latch.** (1) The runner does not exit: it keeps producing the file outputs; only database writes stop. (2) The stop is latched in the runner's state file: a restart the same day does not resume writing; only the operator clears it, by hand. (3) Triggers, two tiers. Immediate stop: an RLS refusal, a connection-limit refusal, a write error in no known category, a missed grid point, a stop-rule (item 7a) flag on a drop bump cycle. Counted then stop: a `statement_timeout` cancellation or a lock wait/timeout skips that cycle's write and is counted (later cycles resend; never a retry loop); the second skip in the day stops. (4) Alert by files only on day one: the named stop reason in `heartbeat.json` and a sentinel file. No Telegram secret is added to the `tapelive` user. |
| R8-E (option B housekeeping) | **Date:** the first Saturday after the 2b writer has passed its box suite, Sunday as the spare; not a special session (operator's manual check). **Cleanup:** after the `pg_stat_statements` after-read, the operator deletes that date's rows from the four `tape_live_*` tables as `postgres`, with a row count before and after; the engine stream authors the SQL. **Deadline:** before Monday's open. **Re-runs:** clean between runs. |
| R8-F (2b writer plan, Q-op-1 to Q-op-17) | See section 2. |
| R8-G (Monday 2026-11-16) | **A file-only live day on the Phase B build.** Manual start of `tape-live.service` between 08:50 and 09:20 IST (unit at `56bf055`, `CPUQuota=100%`, `Nice=10`, `MemoryMax=700M`); the timer stays disabled; no database write, no write credential on the box. Purpose: the first live measurement of epoch bumps, re-emit volume, cycle time and peak memory with the engine running. |

## 2. R8-F: answers to the 2b writer plan's questions

| Q | Ruling |
|---|---|
| Q-op-1 | **Yes.** All write SQL, error-category names, refusal messages and write metric names live in a new `services/tape_live/dbwrite.py`, outside the modules `live-runner-readonly` scans, so the 23 guards stay unchanged. Plan section 16 must state what that guard proves afterwards. New guard `live-2b-confined` proves the write text exists only in `dbwrite.py`. |
| Q-op-2 | **Yes.** An idle-in-transaction termination (25P03) is an immediate stop. |
| Q-op-3 | A psql process timeout (60 s) goes in the `statement_timeout` bucket. **A connect failure with no SQLSTATE gets its own category `connect` in the skip-and-count tier** (second skip of the day stops), not `other`. |
| Q-op-4 | **Yes.** An unpredicted 23505 is counted and stops writing. Predicted token-remap rows are withheld, counted once per key per day, listed in `db_withheld.csv`; writing continues. |
| Q-op-5 | **Yes.** Overrun (lag + `wall_s` > 300 s) is a stop trigger. |
| Q-op-6 | **Yes.** In-run item 7a uses the running median, with no flag before 6 cycles. |
| Q-op-7 | **Yes.** `cli write-clear` is the only way to clear the latch; refused while the runner is alive; no unit template carries it. |
| Q-op-8 | **Yes.** Re-dating only on a Saturday or Sunday; expiry unshifted; files, epochs and ids keep the source day. |
| Q-op-9 | **Three** real-day runs with the fake writer (11-04 clean, 11-05 clean, 11-06 out-of-order). |
| Q-op-10 | **Yes.** Provisional N = 500 rows per statement; after the Saturday calibration N = floor(2.5 s / slowest seconds-per-row), clamped to 100..2000, one N for all tables. |
| Q-op-11 | **Yes.** One transaction per cycle covering all four tables. |
| Q-op-12 | **Yes.** A restart that loses a grid point latches the stop. Grid points before the first cycle of a fresh start never latch. |
| Q-op-13 | **Yes.** A start-up check failure exits rc 2. |
| Q-op-14 | **Yes.** The variable in `/etc/tape-live/tape-w.env` is `TAPE_LIVE_W_DSN`; given to the engine stream in `engine_request_tape_2b_2026-11-14.md`. |
| Q-op-15 | `CPUQuota=100%`, `Nice=10` (R8-B). |
| Q-op-16 | **300 s, not 240 s,** for the overrun stop on the first live day. 240 s stays the gate threshold; cycles over 240 s are counted in the day's record. |
| Q-op-17 | **Accepted as a conditional, and not triggered on the measurement so far.** Trigger: above about 50 s per guard run on the box. Measured at `56bf055` (Sat 2026-11-14): 21.6 to 29.3 s per run, so the 170-mutant suite (1,015 runs) is about 6.1 to 8.3 h in the 16 h 50 min window. To be re-read at the 2b head, because the ten new guards may cost more per run. |

Advisor corrections accepted into the plan with these answers: write-set uniqueness on the database conflict key for all four tables (a duplicate stops writing); `standard_conforming_strings` set in the script and checked at start-up; a box-only read-only `cli db-literal-check` before any write; every guard assertion either has a mutant or is listed "asserted, not proven able to fail" (12 listed); commit only after the x5 matrix passes and on the operator's word; `make_off_golden.py` exports with `git -c core.autocrlf=false archive`.

Plan counts (CC, checked by the advisor): 10 new guards (23 -> 33); 109 new mutants (61 -> 170). Estimates: Local mutants x1 about 3.0 h, x5 about 15.2 h; build 20 to 26 h over three sessions.

## 3. Why the Q-1 plan changed between revision 1 and 2 (advisor review)

Revision 1's test cases were recorded-day rehearsals writing as `tape_w`. `tape_w`'s RLS admits writes only where `trading_day` = today (IST), so those runs would have written nothing and measured nothing. Revision 2 replaces them with options A/B/C, adds the role limits, the label table, the conflict targets, the separate credential file and a per-statement bound.

## 4. Consequences and findings

- **Stage 2b is not reachable on Monday 2026-11-16.** The 2b writer does not exist at `56bf055`. Estimate: Saturday gate 2026-11-21 at the earliest, first live 2b day Monday 2026-11-23 at the earliest (2026-11-24 is an exchange holiday).
- **Memory is the tight margin for 2b.** The `56bf055` rehearsal peaked at 556.8 MB against the 700 MB cap, before the 2b writer's in-memory table model. Measure it in the 2b real-day runs and on the box before the gate; a breach exits the runner with code 3.
- Box evidence at `56bf055` (suite, Python 3.10 guards, install, rehearsal): all PASS, Sat 2026-11-14.

## 5. Closed without a ruling

- **`pg_stat_statements` (Q-1 plan O-5):** installed on the engine project and not granted to `merdian_ro` (`MERDIAN_Deployment_Topology.md` section S103). The before and after reads are the operator's, as `postgres`.

## 6. Still open

- R-D stage 2, R-H (carried).
- Engine stream: everything in `engine_request_tape_2b_2026-11-14.md`. E-3 (token remap) needs an answer before the first live 2b day.
- The rehearsal-versus-`cli replay` byte comparison for the `56bf055` rehearsal (not run); live-versus-offline equality for 2026-11-12.
