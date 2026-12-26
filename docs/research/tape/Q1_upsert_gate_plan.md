# Q-1 upsert-time gate: measurement plan for stage 2b (plan only)

Status: plan, 2026-11-13, revision 2. Nothing in it has been run. Head: tape-staging `tape/live-l2` `56bf055`.

Facts marked "per operator, ruling S105" come from the engine-stream ruling S105 (applied 2026-11-10), as relayed by the operator. They are not in this repo and are not re-verified here.

## 0. Why this gate exists

- **Ruling Q-1** (plan §15 item 10): accepted as built, with a measured upsert-cost gate before stage 2b.
  - A within-epoch drop bumps the symbol's epoch.
  - It then re-emits every cycle, events and wall row of that symbol under the new id.
- **2b is upsert-only.** Plan §4: "**2b treats a `D` line as a no-op**: no `DELETE` is ever issued, so 2b stays an upsert-only writer."
  - `writer.apply_db_deltas` rebuilds the exact state from the delta files, as file to memory only.
  - The vanished key's old-epoch row stays in the table. The newest-epoch rule R6-H (§15 item 1) hides it.
- **Volume evidence:** Phase B real-day gate, `_l2_logs/merge_real_*_20261113_*.log`. It measures rows only, not DB write time.

| Day | Run | Bumps | Total re-sent rows | Largest single re-emit |
|---|---|---|---|---|
| 2026-11-06 | clean / late | 25: 24 `drop` (NIFTY 8, SENSEX 16) + 1 `subscriptions` | 104,822 | 8,796 (SENSEX `drop` 15:35) |
| 2026-11-06 | ooo | as clean / late | 107,770 | 8,796 |

  - The `subscriptions` bump (SENSEX 14:35) re-sent 7,044 rows.
  - Base state on 11-06 is 15,525 rows: 14,262 cycle + 1,263 event.
- **Cycle cost today:**
  - The grid is 300 s.
  - On Local, unthrottled and CPU-bound, the heaviest cycle costs up to 134.7 s. That is the 11-06 clean 14:35 cycle, where `rebuild_s` is 134.1.
  - On the box, the 2026-11-12 rehearsal at `88912ef` measured cycle `wall_s` max **293.0 s** and `cpu_self_s` max **136.5 s**. That run used 2026-11-06, the sim clock, `Nice=10`, `CPUQuota=50%`, `MemoryMax=700M` (per operator).
- **What the gate decides:** upsert time adds to `wall_s`, so the gate is about the margin left on the 300 s grid.

## 1. Where it is measured, and as whom

- **The measurement is on the production box, writing as `tape_w`.**
  - A scratch Postgres on Local gives a lower bound only. It has no network round trip, a different host and CPU, no Supabase pooler, no RLS and none of `tape_w`'s role limits.
  - A Local figure may be reported beside the box figure. It is not the gate and cannot pass it.
- **`tape_w` grants** (per operator, ruling S105; grant file `sql/2026-11-10_tape_w_grant.sql`):
  - SELECT, INSERT, UPDATE on `tape_live_cycle`, `tape_live_events`, `tape_live_wall`.
  - INSERT only on `tape_live_label`.
  - No DELETE, no TRUNCATE.
- **`tape_w` RLS** (per operator, ruling S105):
  - select / insert / update policies on cycle, events and wall, and an insert policy on label.
  - All are scoped to `trading_day = today (IST)`.
- **`tape_w` role limits** (per operator, ruling S105). These are fixed by the role, not chosen by the writer:

| Limit | Value |
|---|---|
| `statement_timeout` | 15 s; a single statement over 15 s is cancelled |
| `idle_in_transaction_session_timeout` | 10 s |
| `CONNECTION LIMIT` | 2 |
| Connection path | direct pooler session only |

- **Conflict targets** (per operator, ruling S105):

| Table | Conflict target |
|---|---|
| `tape_live_cycle` | `tape_live_cycle_pk` |
| `tape_live_events` | `tape_live_events_grain_uq`, by name; events has no PK |
| `tape_live_wall` | `tape_live_wall_pk` |
| `tape_live_label` | `ON CONFLICT DO NOTHING`, with no target and no `RETURNING`; it is insert-only, first-wins |

  - A unique violation on `tape_live_cycle_grain_uq` (a token remap) is a counted, reported condition, never a crash.

## 2. Preconditions (all must hold before any measured run)

1. **The `tape_w` credential is in place.** It is in `/etc/tape-live/tape-w.env`, mode 600, generated on the box as `tapelive`, with only a SCRAM verifier printed (per operator, ruling S105).
   - It is a separate file from `tape-live.env`, and the stage 2a unit does not load it.
   - The 2b unit or run must load it explicitly (§3). Rule 19 applies: the file is never read, printed or traced.
2. **The four `tape_live_*` tables, the `tape_w` grant and its RLS policies are applied** (per operator, ruling S105; grant file `sql/2026-11-10_tape_w_grant.sql`).
3. **V2, V3, V5 and the `tape_w` login proof have passed.** These are engine-stream checks under ruling S105, held by the operator. This plan does not restate or re-run them.
4. **`tape-live` on the box is at the merged head `56bf055`**, or at the 2b head built on it. Check: `git -C /opt/tape-live/<sha> rev-parse HEAD`.
5. **The 2b writer exists.** It does not today. `56bf055` is file-only, and `services/tape_live` contains no write path. See O-1.
6. **Timing (Rule 23):** never between 08:30 and 15:40 IST on a trading day, except for option A, which by definition is the live day. Nothing else heavy runs on the box.

## 3. Write path: options for an operator ruling (none decided)

**Why the original test cases measure nothing.** RLS admits `tape_w` writes only for `trading_day = today (IST)`.
- A sim-clock rehearsal of 2026-11-06 or 2026-11-04 carries those `trading_day`s, so every write is refused.
- Such a rehearsal therefore measures no upsert time at all.
- For the same reason, no past-day rows can be left in the tables.

A recorded-day rehearsal without writes (install note §7) still measures everything except the upserts: `wall_s`, `rebuild_s`, RSS. That is what the 293 s figure is.

**Option A: measure on the first live 2b day, with the thresholds as a live stop rule instead of a pre-2b gate.**
- How:
  - The 2b unit runs on the real clock, writing today's rows.
  - After every cycle the writer, or a watcher reading `live_metrics.csv`, checks the abort criteria below.
- Abort criteria, all OPERATOR TO SET:
  - a statement cancelled by the 15 s `statement_timeout`;
  - a cycle with `lag` + `wall_s` > 300 s − margin;
  - any missed grid point;
  - a lock wait or lock timeout;
  - a 7a flag on a `drop` bump cycle;
  - any write error.
- What "stop" does, OPERATOR TO SET. Suggested:
  - The writer stops writing, as a 2b-only kill: no further INSERT or UPDATE.
  - It keeps producing files, so the day stays reconstructable from the delta files.
  - It sets `heartbeat.json` state to a named stop reason and alerts. Delivery must log every refusal (CLAUDE.md anti-pattern).
  - Rows already written stay, because there is no DELETE.
  - Whether the runner itself also exits is a separate choice.
- Cost:
  - No pre-2b evidence. The first day's readers see whatever was written before the stop.
  - The data_contracts rows do not watch the first cycles (see the note under §7).

| Threshold | Testable? | Why |
|---|---|---|
| (i) | yes | real clock |
| (ii) | partly | only for that day's actual re-emits, which may be far below 8,796 rows |
| (iii) | yes | real `missed_grid_points`, the only option that tests it directly |
| (iv) | yes | real production load |
| (v) | yes | for that day's bumps |
| worst case | no | it is not reproducible on demand; a quiet day passes without exercising the 8,796-row or 293 s cases |

**Option B: a test-only re-dating of a recorded day to today.**
- How:
  - A recorded day, for example 2026-11-06, is replayed with `trading_day` and `ts_ist` shifted together to today's date.
  - Both must move, because the `live-dbshape` guard requires `trading_day` = the IST date of `ts_ist`.
  - It runs after 15:40 IST, on a day with no real 2b rows, under the sim clock and the unit's caps.
  - The re-dating is a test-only code path, a **code change**. It must never be reachable from the live unit: a flag the unit cannot pass, plus a guard and a mutant.
- Cost:
  - The rows stay. There is no DELETE, so cleanup is only by the operator under postgres, ruled case by case.
  - Today's `trading_day` then holds a recorded day's data. Any reader of "today" sees it until cleaned.
  - The epoch ids differ from the real day's, because the id is uuid5 of (day, symbol, code_sha, n) and the day string changes.
  - **ASSUMPTION:** the bump sequence and the row counts are unchanged by a pure date shift. Checked per run by comparing `epoch_log` triggers and per-bump `reemit_rows` with the Local 11-06 gate.

| Threshold | Testable? | Why |
|---|---|---|
| (i) | yes | 11-06 contains the 293 s rebuild cycle and the 8,796-row re-emit |
| (ii) | yes | the 8,796-row case is present |
| (iii) | proxy only | the sim clock cannot miss a point, see §5 (iii) |
| (iv) | yes | but at an out-of-hours load, which is lighter than the live day's |
| (v) | yes | |

**Option C: a separate target authored by the engine stream.**
- How: scratch tables with the same DDL, indexes and conflict targets, or a temporary policy. The writer is pointed at them for the run.
- Needs an engine-stream ruling: it is DDL or a policy change, which this stream does not author.
- Cost: none to the production tables. But the measured cost is only as faithful as the replica is. RLS policy, indexes, table size and the role limits must match, and any difference is stated in the result.

| Threshold | Testable? | Why |
|---|---|---|
| (i) | yes | |
| (ii) | yes | |
| (iii) | proxy only | sim clock |
| (iv) | partly | it measures only contention on the scratch target, not with production readers |
| (v) | yes | |

**Command shape, common to all options.** This is install note §7, run detached, with the `tape_w` file loaded explicitly:
```bash
sudo systemd-run --unit=tape-live-q1gate-<case> --collect --uid=tapelive --gid=tapelive \
    -p EnvironmentFile=/etc/tape-live/tape-live.env -p EnvironmentFile=/etc/tape-live/tape-w.env \
    -E AWS_DEFAULT_REGION=eu-north-1 \
    -p WorkingDirectory=/opt/tape-live/$SHA -p Nice=10 -p CPUQuota=<per run> -p MemoryMax=700M -p MemorySwapMax=0 \
    -p OOMScoreAdjust=500 -p NoNewPrivileges=yes -p PrivateTmp=yes -p ProtectSystem=strict \
    -p ReadWritePaths=/var/lib/tape-live \
    /usr/bin/python3 -m services.tape_live.cli live --day <day> --out /var/lib/tape-live/q1gate_<case> \
    --source s3 --chain psql --clock <sim|real> --start 08:50 <2b write flag> <option B: re-date flag>
```

- Follow the run with `journalctl -u tape-live-q1gate-<case> -f`.
- **TO CONFIRM:**
  - The 2b write flag, the re-date flag and the env var name inside `tape-w.env`. None of them exists yet (O-1).
  - The `--out` directory, which must sit under `ReadWritePaths`.
- **`CPUQuota`:** run at the value 2b will use; see O-3.
- **Baseline segment** for options B and C: 2026-11-04, cycles 09:20 to 10:20.
  - The Local gate shows no bump on either symbol before SENSEX `drop` at 10:25 (`merge_real_2026-11-04_clean_*.log`).
  - So this segment measures steady-state incremental upserts only.
  - Whether `cli live` can stop at a set grid time is **TO CONFIRM** (`Config.end_t` exists, `live_runner.py:157`). Otherwise run the whole day and read only those rows.

## 4. Metrics, per cycle

| Metric | Source | Exists today? |
|---|---|---|
| Upsert time per table: cycle, events, wall, label | new `live_metrics.csv` columns, e.g. `up_s_cycle`, `up_s_events`, `up_s_wall`, `up_s_label` | **No. Code change in the 2b writer.** Today's `db_s`, `db_calls` and `db_rows` time the chain **read** (psql), not any write (`live_runner.py:442, 527`). |
| Longest single statement per table | new columns, e.g. `up_max_stmt_s_<table>` | **No. Code change.** Needed for the 15 s role bound. |
| Rows sent per table, all four | new columns, e.g. `up_rows_<table>` | **No. Code change.** `reemit_rows` exists, but it counts re-emitted rows for the symbol, not the rows sent per table. |
| Statements / batches per table | new columns, e.g. `up_calls_<table>` | **No. Code change.** |
| Label rows skipped by `DO NOTHING` | new column, e.g. `up_label_skipped`: rows sent minus rows inserted, read from the command tag | **No. Code change.** |
| `tape_live_cycle_grain_uq` violations (token remap) | new column, e.g. `cycle_grain_uq_violations`, counted, never a crash | **No. Code change.** |
| Rows per second | derived: rows sent ÷ upsert time, per table and in total | derived |
| `wall_s` | `live_metrics.csv` `wall_s` | yes |
| `wall_s` minus the run median | derived, as `tests/tape_live_runner_equal.py` computes it for the FLAG | derived |
| `rebuild_s`, `chain_wait_s`, `cpu_self_s` | `live_metrics.csv` | yes |
| Peak RSS | `live_metrics.csv` `peak_rss_mb`, `heartbeat.json` | yes |
| Missed grid points | `live_metrics.csv` `missed_grid_points` | yes, but it cannot fire under the sim clock |
| Write errors by category | `heartbeat.json` `errors`, `live_metrics.csv` `errors` | the counters exist for reads; categories `statement_timeout`, `lock`, `idle_tx_timeout`, `rls_refused` and `connection_limit` for writes are a **code change** |
| Server-side statement time and rows | `pg_stat_statements` for `tape_w`'s statements: calls, total and mean exec time, rows | read by the operator in the SQL editor under postgres, before and after the run. Availability on the project is **TO CONFIRM** (O-5). No grant to `tape_w`. |
| Lock waits | operator samples `pg_stat_activity` (`usename = 'tape_w'`, `wait_event_type = 'Lock'`) in the SQL editor during the heavy window; plus the writer's `lock` error count | sampling is a read; the writer's error category is a **code change** |

**Isolating the re-emit cost.** Compare upsert time per row on a bump cycle with the same table's steady-state time per row from the baseline segment. The difference is what Q-1 adds.

## 5. Pass / fail

Every threshold is **OPERATOR TO SET**. The values below are suggested starting points, with the derivation written down before any measurement. A threshold is never loosened after a run. A mis-specified one is recorded as mis-specified and replaced by a newly ruled value.

**(i) Worst-cycle `wall_s`, including all four upserts, against the 300 s grid.**
- Rule: max over the day of (`lag` + `wall_s`) ≤ 300 s − margin.
- Suggested: **margin 60 s**, so `wall_s` ≤ 220 s with the default `lag` of 20 s (`live_runner.py:157`).
- Reasoning:
  - The next wake is at T+300+lag.
  - `wall_s` includes a chain wait of up to `wait_deadline_s` = 120 s.
  - A 20 % margin absorbs box noise and a slow S3 list.
- At `CPUQuota=50%`, the 293.0 s box figure already fails this before any upsert time is added (O-3).

**(ii) Upsert time for the largest re-emit** (8,796 rows, SENSEX 15:35 on 11-06, or the largest this run records). This one has two bounds.
- **Per statement:** every single upsert statement ≤ **5 s**.
  - Reasoning: the role cancels any statement at 15 s, so a statement anywhere near 15 s is one load spike away from a cancelled write.
  - 5 s leaves a 3× margin.
- **Total, cycle + events + wall + label for that cycle:** ≤ **30 s**, which implies ≥ about 290 rows/s end to end.
  - Reasoning: 30 s is 10 % of the grid.
  - It keeps (i) passable if the cycle's other costs stay near the 11-06 Local level of about 14 s `wall_s` at 15:35.
  - **ASSUMPTION:** a `drop` re-emit cycle does not coincide with the 293 s rebuild cycle. On 11-06 they fall at 15:35 and 14:35. Checked per run from `epoch_log`.

**(iii) No missed grid points.**
- Exact rule: 0.
- **Under the sim clock `missed_grid_points` cannot fire.** `SimClock.sleep()` advances simulated time regardless of how long a cycle took (`live_runner.py:134-153`).
  - Options B and C therefore check a proxy: the count of cycles with `lag` + `wall_s` > 300 s must be 0.
  - Only option A, and the first live day under any option, tests the real count.

**(iv) Database load, locks and errors on `tape_w`.** Suggested:
- 0 `statement_timeout` cancellations (the role's 15 s setting).
- 0 `idle_in_transaction_session_timeout` terminations (10 s).
- 0 connection-limit refusals.
- 0 RLS refusals.
- 0 lock waits sampled.
- 0 write errors of any other category.
- `pg_stat_statements` mean exec time per statement is reported, with no threshold until a baseline exists.
- **`tape_live_cycle_grain_uq` violations:** whether a non-zero count fails (iv) or is only reported is **OPERATOR TO SET**.
  - Suggested: report only, with the count and the keys in the stage 2b record.
  - A token remap is a data event in the subscriptions files, not a writer fault. A count well above the day's subscriptions changes would warrant a ruling.

**(v) Build-plan stop rule, item 7a.**
- Flag any bump cycle whose `wall_s` − run median `wall_s` > the run median.
- Suggested: **0 flags on `drop` bump cycles.** Flags on rebuild cycles (`late_segment`, `subscriptions`) are reported, not failed.
- Reasoning:
  - All 7 Local-gate flags were rebuild cycles, whose cost predates epochs (Phase A 11-06 ooo max 143 s, clean 727 s).
  - (v) asks whether Q-1's re-emits make cycles slower.
  - Rebuild cost is governed by (i).

**Overall:** PASS only if (i) to (v) all pass under the ruled option, at the `CPUQuota` 2b will run with. The baseline segment supplies the reference for (ii) and (iv); it is not gated alone.

## 6. Action on failure: options for the operator, none decided

| Failing threshold | Options |
|---|---|
| (ii) per statement | **A1. Smaller batches:** multi-row `INSERT … ON CONFLICT` in N-row statements, with N chosen so the slowest measured statement is ≤ the per-statement bound. One short transaction per table per cycle, opened only when its rows are ready. Code change. |
| (ii) total, and (i) through upsert time | **A1**, plus **B1. Skip unchanged rows on re-emit:** send only rows whose data changed, plus the id change. This is a Q-1 change, see E. |
| (i) through the rebuild cycle (CPU) | **C. `CPUQuota` change:** the open decision. Recommended 100 % with `Nice=10` kept, so the live capture chain still wins under contention. Re-measured at the ruled value. **D. Profile the rebuild path:** a separate work item, not 2b. |
| (iv) timeouts, locks, idle-tx terminations | **A1**, keeping no transaction open across compute (the 10 s idle limit). On a refusal, count it by category, skip that cycle's write and let the next cycle's idempotent upserts resend. Never retry in a loop. Or find and rule on the contending writer. |
| (iv) `tape_live_cycle_grain_uq` count, if ruled as failing | Rule on the token-remap handling. It is a data question for the engine stream, not a batch-size fix. |
| (v) flag on a `drop` bump cycle | **E. Ruling to narrow Q-1:** for example re-emit only the keys that survive with a new id, or keep the id per key. Either changes plan §4 and R6-H, needs new guards and mutants, and repeats this gate. |
| (iii) | as (i); under option A, the live stop rule applies |

## 7. Where the result is recorded

- The result goes into the **stage 2b record**. **TO CONFIRM:** which file, e.g. a §16 "Stage 2b" in `docs/tape/L2_live_runner_plan.md` or a separate 2b plan doc.
- It records:
  - the option ruled (A, B or C);
  - the head SHA;
  - the `CPUQuota` used;
  - the `epoch_log` comparison;
  - each threshold as ruled, the measured value and PASS/FAIL;
  - log paths: `live_metrics.csv`, `heartbeat.json`, `run_manifest.json`, the journal export, the `pg_stat_statements` before/after reads.
- **Stage 2b live start waits for a PASS recorded there.** Under option A, the first live day is itself the measurement, and the stop rule governs it.

**Note: data_contracts timing** (per operator).
- The 8 `data_contracts` rows are inserted on the writer-start day, after the first cycle writes both symbols.
- Rows written before then are not yet watched by the contract checker.
- This matters for option A, where a stop in the first cycles happens before contract coverage begins, and for option B, if the re-dated run is the writer-start day. The stage 2b record states which cycles were unwatched.

## 8. Open items (block the plan or need an operator ruling)

- **O-1. The 2b writer does not exist.** None of the following exists yet:
  - the four-table upsert path;
  - its per-table timers, longest-statement, rows, calls, label-skip and `grain_uq` counters;
  - the write-error categories;
  - the 2b write flag;
  - under option B, the re-date flag.

  Each needs red-first guards and mutants, as in Phases A and B.
- **O-2. Write path for the measurement:** option A, B or C (§3). This blocks everything else, because RLS refuses past-day writes.
- **O-3. The `CPUQuota` decision.** (i) cannot pass at 50 % on the 293.0 s evidence. Recommended 100 % with `Nice=10`, re-measured.
- **O-4. Threshold values** (i) to (v), the `grain_uq` fail-or-report choice, and, under option A, what "stop" does: all OPERATOR TO SET.
- **O-5. `pg_stat_statements` availability** on the project, read by the operator in the editor under postgres.
- **O-6. V2, V3, V5 and the `tape_w` login proof** are engine-stream checks under ruling S105, held by the operator. This plan only requires that they passed.
- **O-7. The 293 s figure** is the 2026-11-12 box rehearsal at `88912ef`: 2026-11-06, sim clock, `Nice=10`, `CPUQuota=50%`, `MemoryMax=700M`, cycle `wall_s` max 293.0 s, `cpu_self_s` max 136.5 s (per operator). Its log path should be cited in the stage 2b record.
- **O-8. Whether `cli live` can stop at a set grid time** for the baseline segment.
- **O-9. Whether a box replay, or a re-dated replay under option B, reproduces the Local 11-06 bump sequence.** Checked per run via `epoch_log`.
- **O-10. Batch size and transaction shape are constrained by the role limits.**
  - Every statement must finish well under 15 s, and no transaction may sit idle for 10 s.
  - So rows are prepared before a transaction opens, and nothing computes inside it.
  - At most 2 connections exist: the writer uses one, and an operator `tape_w` session would take the other.
  - Only the direct pooler session is used.
  - The batch size N is therefore set from the measured per-statement time, not chosen in advance. It must be fixed before the measured run, because it decides (ii).
