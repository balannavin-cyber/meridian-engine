# CC prompt: stage 2b writer, PLAN ONLY (MR-OFL8, Fri 2026-11-13)

Run in `C:\wt-tape-live`, branch `tape/live-l2` at `56bf055`. Plan mode, Opus. Rulings behind it: `rulings_mr_ofl8.md` R8-A to R8-E, `rulings_s105_tape_w.md`.

```
PLAN ONLY. Stay in plan mode. Write no code, run no tests, make no commit or push, touch no database, and do not touch C:\tape_data. When the plan is written, STOP and wait.

Task: plan the stage 2b writer for the tape live runner, on tape/live-l2 at 56bf055. 2b sends each cycle's DB-shaped delta rows to four tables as role tape_w. Read first: docs/tape/L2_live_runner_plan.md (sections 4, 14, 15), docs/tape/L2_live_runner_install.md, _l2_logs/Q1_upsert_gate_plan.md (revision 2), services/tape_live/*.py, tests/test_tape_live.py, tests/tape_live_mutants.py, tests/tape_live_runner_equal.py.

Fixed facts (per operator, engine-stream ruling S105; not in this repo, do not mark TO CONFIRM):
- tape_w: SELECT/INSERT/UPDATE on tape_live_cycle, tape_live_events, tape_live_wall; INSERT only on tape_live_label; no DELETE or TRUNCATE. RLS on every command: trading_day = today (IST).
- Role limits: statement_timeout 15 s, idle_in_transaction_session_timeout 10 s, CONNECTION LIMIT 2, direct pooler session only.
- Conflict targets: cycle -> tape_live_cycle_pk; events -> tape_live_events_grain_uq by name (events has no PK); wall -> tape_live_wall_pk; label -> ON CONFLICT DO NOTHING, no target, no RETURNING. A unique violation on tape_live_cycle_grain_uq is counted and reported, never a crash.
- Credential: /etc/tape-live/tape-w.env (mode 600), a separate file the 2a unit does not load. Never read, printed, logged, traced or placed in argv.

Requirements (operator rulings R8-A to R8-E):
1. Off by default. With the write flag absent the runner is byte-identical to 56bf055: all 23 guards and 61 mutants pass unchanged.
2. Upsert-only. A D line is a no-op; no DELETE or TRUNCATE text exists anywhere in the write path (guard). Rows sent are the same in-memory rows that produce the .db.csv files, in the same cycle; files are written first.
3. Statements: multi-row, N rows each, rows fully prepared before a transaction opens, nothing computed inside one, one connection only. N is a setting; say how it will be chosen from measurement. Target: every statement <= 5 s; largest re-emit <= 30 s total over the four tables.
4. Metrics per cycle in live_metrics.csv, per table (cycle, events, wall, label): upsert seconds, longest single statement, rows sent, statements; label rows skipped by DO NOTHING; cycle_grain_uq violation count. Write errors by category: statement_timeout, lock, idle_tx_timeout, rls_refused, connection_limit, other.
5. Stop rule (R8-D). Stop means: no further INSERT/UPDATE; the runner keeps running and keeps producing files; the stop is latched in the state file so a restart the same day does not resume writing; only a manual operator action clears it. Immediate stop on: RLS refusal, connection-limit refusal, an uncategorised write error, a missed grid point, a section-15 item-7a flag on a drop bump cycle. A statement_timeout or lock wait skips that cycle's write and is counted (no retry loop; later cycles resend); the second in a day stops. Alert by files only: named reason in heartbeat.json and a sentinel file under the output directory.
6. Start-up refusal before any write: connected role is not tape_w; role is superuser or has BYPASSRLS; role holds DELETE or TRUNCATE on any of the four tables; the run day is not today (IST) unless requirement 7 applies.
7. Test-only re-dating (R8-A option B): replay a recorded day with trading_day and ts_ist shifted together to today, for the upsert gate on a non-trading day. It must be unreachable from the live unit: say exactly how (a flag the unit template cannot carry, plus a guard and a mutant).
8. Restart: say which cycles are resent after a restart and why that is safe (idempotent upserts, labels first-wins), and what happens to the epoch ids.
9. Python 3.10 on the box. live_sources.py stays the only module with subprocess code unless you argue otherwise; state any new dependency.

The plan must contain: files to change and add; the write flag and env var names; each new guard with the failure it must show before the code exists (red first); each new mutant and the assertion meant to catch it; expected guard and mutant counts, computed; what a fake psql on Local can and cannot prove (timing, RLS, pooler and role limits are box-only); the gate order (guards, mutants x1, LF export check, real-day runs, x5 matrix by the operator outside CC, box suite); deviations from plan sections 4 and 15; a not-tested list; open questions for the operator and for the engine stream; a time estimate based on the measured Phase A and B run times.

Standing rules: C:\tape_data read-only; one heavy job at a time; Tee-Object, never *>; TAPE_RULE23_OVERRIDE_R1=1 for Local tests, never "don't ask again"; push only tape/* to tape-staging and only on my word; every figure carries its unit; expected values are computed, not recalled.
```
