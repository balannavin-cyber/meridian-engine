# Stage 2b writer for the tape live runner: build plan (PLAN ONLY)

Status: plan, 2026-11-13, revision 2. Head: tape-staging `tape/live-l2` `56bf055`. Nothing in it has been built or run.

## Context

- **What 2b does.** It sends each cycle's DB-shaped rows to the four `tape_live_*` tables as `tape_w`. These are the rows that already go to `cycles/<HHMM>_{cycle,events,wall}.db.csv` and `tape_live_label.db.csv`.
- **Why now.** It unblocks the Q-1 upsert gate (`_l2_logs/Q1_upsert_gate_plan.md`, revision 2, O-1).
- **Outcome.** A writer that is off by default and upsert-only, and that stops on the R8-D triggers. When the flag is off it leaves 2a byte-identical.

**Operator rulings:**

| Ruling | Content |
|---|---|
| R8-A | Gate write path: a recorded day re-dated to today, on a non-trading day; plus a live stop rule on the first 2b day |
| R8-B | `CPUQuota=100%`, `Nice=10` kept |
| R8-C | Gate thresholds: every statement ≤ 5 s; largest re-emit ≤ 30 s over the four tables; lag + `wall_s` ≤ 240 s; 0 missed grid points; 0 write errors; `grain_uq` reported only; 0 item-7a flags on `drop` bump cycles |
| R8-D | The stop rule (§6) |
| R8-E | Gate on a Saturday, Sunday spare. The operator deletes the rows, as postgres, between runs and before Monday. |

**S105 facts (per operator, engine-stream ruling S105):**

| Fact | Value |
|---|---|
| Grants | SELECT/INSERT/UPDATE on cycle, events, wall; INSERT only on label |
| Grants not held | no DELETE, no TRUNCATE |
| RLS | trading_day = today (IST) |
| Role limits | statement_timeout 15 s; idle-in-transaction timeout 10 s; CONNECTION LIMIT 2; direct pooler session |
| Conflict targets | cycle → `tape_live_cycle_pk`; events → `tape_live_events_grain_uq`; wall → `tape_live_wall_pk`; label → `ON CONFLICT DO NOTHING`, no target, no RETURNING |
| Credential | `/etc/tape-live/tape-w.env`; variable `TAPE_LIVE_W_DSN` (Q-op-14) |

"Requirement n" below cites item n of the operator's 2b request.

## 1. A constraint in the code that shapes the design (Q-op-1: approved)

`live-runner-readonly` (`tests/test_tape_live.py:1429`) scans every non-docstring string constant of `RUN_MODS` (`:927`) against `SQL_WRITE` (`:1382`). `RUN_MODS` is `live_sources.py`, `live_runner.py`, `wall_source.py` and `cli.py`; the words caught include INSERT, UPDATE, DELETE, LOCK and DO.

Requirement 1 keeps the 23 guards unchanged. Therefore **all write SQL, the error-category names, the write refusal messages and the write metric names live in a new module `services/tape_live/dbwrite.py`**. It is outside `RUN_MODS` and holds no subprocess code. `live_sources.py` gains only a sink, whose argv has no keywords and whose script arrives pre-rendered on stdin.

**Text for plan §16: what `live-runner-readonly` proves after 2b.** In the four 2a modules:
- no non-docstring string constant carries an SQL write keyword or an S3 write verb;
- no shell, and only `subprocess.run`, always with a timeout;
- no credential is formatted into a string;
- no network import;
- a flag-off fixture run uses only the three read argv shapes.

It **no longer proves that the runner cannot write**. With `--db-write` the runner writes, through SQL rendered in `dbwrite.py` and run by `PsqlWriteSink`. `live-2b-confined` proves that this write text exists only in `dbwrite.py`, in the four statement templates, and that `PRIV_PROBE` is the sole holder of the words DELETE and TRUNCATE.

## 2. Files

| File | Change |
|---|---|
| `services/tape_live/dbwrite.py` | **new**; stdlib only, no subprocess, no clock (details below) |
| `services/tape_live/live_sources.py` | add `PsqlWriteSink` and `w_env()`; the `RUN` seam and `default_run` are reused |
| `services/tape_live/live_runner.py` | hooks are no-ops when `cfg.writer is None`; details below |
| `services/tape_live/cli.py` | `live` gains the write flags; new subcommands `db-literal-check` and `write-clear` |
| `docs/tape/L2_live_runner_2b.service.template` | **new**: the 2a template plus `EnvironmentFile=/etc/tape-live/tape-w.env`, `--db-write`, `CPUQuota=100%` (R8-B), `Nice=10` and a Description. The 2a template is unchanged. |
| `tests/test_tape_live.py` | 10 new guards, `FakeTable`, `FakeWriteShell` (delegates reads to the unchanged `FakeShell`) |
| `tests/tape_live/gen_live.py` | `build(root, remap=True)`: token remaps at the same grain, one across cycles and one inside one cycle's write set. The default fixture stays pinned by `DEFAULT_FIXTURE_CONTENT`. |
| `tests/tape_live/make_off_golden.py`, `tests/tape_live/off_golden_56bf055.json` | **new** (details below) |
| `tests/tape_live_mutants.py` | +109 entries; `COPY` += the 2b template and the golden file; docstring counts |
| `tests/tape_live_runner_equal.py` | `--write fake` mode (§12, step 4) |
| `tests/run_offline.sh` | labels 33 guards, 170 x5 |
| `docs/tape/L2_live_runner_plan.md` | new §16 "Stage 2b": design, the §1 text, deviations, gate record |
| `docs/tape/L2_live_runner_install.md` | new §11 "Stage 2b": install, `--check`, `db-literal-check`, the gate commands, cleanup hand-off, first write day |
| `live_runner.py` and `live_sources.py` | docstrings only: "there is no code path that could [write]" and "READ ONLY" become conditional on the flag; docstrings are not scanned (`:1366`) |

`merdian_compute/` is unchanged. No new dependency: psql is already on the box. Python is 3.10.

**What `dbwrite.py` holds:**
- the statement templates and the literal renderer;
- `LITERAL_CASES`, the hostile values with their expected server text, written by hand;
- the psql output parser;
- the SQLSTATE → category map and the stop policy;
- `TableModel` and `DbWriter`;
- `CHECK_SQL` and `PRIV_PROBE`;
- the re-date shift;
- `WRITE_METRIC_COLS` and the write messages.

**What changes in `live_runner.py`:**
- `Config.writer`, default `None`.
- After the state files are written, `_cycle` calls `writer.cycle(...)`. `_finalize` calls it for the final delta.
- `_save_state`, `_hb` and `_metrics` add the write keys, object and columns **only when the writer is on**.
- `_restore` rebuilds the writer's model.
- The writer is told whether the start was fresh (`committed is None`).

**The golden files.** `make_off_golden.py` exports `56bf055` with **`git -c core.autocrlf=false archive 56bf055`** into a clean directory. It then runs the guard fixture's flag-off `cli live` there with `TEST_SHA` pinned, and writes the sha256 of every non-timing output to `off_golden_56bf055.json`.

The expected value is the reference artefact's output: the claim under test is "unchanged from 56bf055". It is not the new code's own output.

## 3. Flag, env var, defaults

- **`cli live --db-write`** turns writing on. If it is absent, no sink is built and no write call is made.
- **`TAPE_LIVE_W_DSN`** is popped from `os.environ` at start, and its password joins `redact`.
  - Present without the flag: refused, rc 2.
  - The flag without it: refused, rc 2.
- **`--db-batch-rows N`**: default 500 rows (Q-op-10; §5).
- **`--test-redate-today`**: test only (§7).

## 4. Write path (requirements 2, 3)

**What goes into a cycle's write.**
- `TableModel` is per table `{key: full row}` as the DB holds it. It applies **U lines only**, because the DB keeps D'd rows.
- Write set at cycle T = the rows of `LiveDay.db[t]` (and the labels) whose value differs from the model.
- When the previous write succeeded, this equals **the U lines of T's `.db.csv` files plus T's new labels**: the same in-memory rows, in the same cycle.
- After a skipped write, it also holds the skipped rows, at their newest value, carrying their original `as_of`.
- The model is updated **only after the sink reports COMMIT**.

**Order inside `_cycle`:**
1. `_emit`.
2. `_write_state_files`.
3. **The write.**
4. `_save_state(T)`, now carrying `db_written`.
5. Metrics, heartbeat.

The final delta (after 15:45, same IST day) is written the same way, with `db_written = "final"`.

**Conflict-key uniqueness inside one statement (correction 2).**
- A multi-row `INSERT … ON CONFLICT DO UPDATE` fails with **21000** if two of its rows share the conflict key.
- Before rendering, `DbWriter` checks that the write set is unique per table **on the database conflict key, compared by DB-typed value** (`numeric` as normalised Decimal, `timestamptz` as a UTC instant, `date` as a date, and empty = NULL):

| Table | Key checked | NULLs |
|---|---|---|
| cycle | `tape_live_cycle_pk` (symbol, trading_day, instrument_token, ts_ist) | NOT NULL |
| events | `tape_live_events_grain_uq` (symbol, trading_day, expiry, strike, leg, kind, ts_ist, side) | NULLS NOT DISTINCT, so NULL = NULL |
| wall | `tape_live_wall_pk` (symbol, trading_day, expiry, ts_ist) | NOT NULL |
| label | `tape_live_label_pk` | NOT NULL; DO NOTHING would only skip a duplicate, but a duplicate is still a defect |

- Text keys alone are not enough: `24000` and `24000.0` are distinct text but one numeric.
- **On a violation:**
  - nothing is sent for that cycle;
  - the keys go to `<day>/live/db_dupkeys.csv`;
  - the write stops at once with reason `dup_conflict_key` (category `other`), because a duplicate is a writer defect, not a server condition.
- A 21000 from the server maps to `other` and stops.

**`tape_live_cycle_grain_uq`** (the one constraint a statement can violate: the other keys are conflict targets, and labels are DO NOTHING).
- The model holds every row the DB holds, old epochs included. So the writer predicts a violation on `(symbol, trading_day, expiry, strike, leg, ts_ist)`, NULLS NOT DISTINCT, **against the model and against the other rows of the same write set**.
- A predicted row is withheld from the statement, counted once per distinct key per day, and listed in `<day>/live/db_withheld.csv`. Writing continues. This is report only (R8-C).
- A 23505 that was **not** predicted is counted and stops the write with reason `cycle_grain_uq_unpredicted` (Q-op-4). Never a crash.

**Statement shape.**
- One psql process per cycle, so one connection, never concurrent with a chain read.
- Its stdin is one script, rendered completely before the process starts:

```
\set ON_ERROR_STOP 1
\set VERBOSITY sqlstate                       errors print SQLSTATE only: no message text, no row values
\timing on                                    "Time: x ms" after each statement
BEGIN;
SET LOCAL standard_conforming_strings = on;   literals do not depend on a session default (correction 4)
SET LOCAL lock_timeout = '5s';                a lock wait surfaces as 55P03 before the role's 15 s cancel
INSERT INTO public.tape_live_cycle (<DDL cols>) VALUES ... ON CONFLICT ON CONSTRAINT tape_live_cycle_pk DO UPDATE SET <non-PK cols> = EXCLUDED.<col>;     × ceil(rows/N)
INSERT INTO public.tape_live_events ...        ON CONFLICT ON CONSTRAINT tape_live_events_grain_uq DO UPDATE SET <non-grain cols> = EXCLUDED.<col>;  × ceil(rows/N)
INSERT INTO public.tape_live_wall ...          ON CONFLICT ON CONSTRAINT tape_live_wall_pk DO UPDATE SET ...;   × ceil(rows/N)
INSERT INTO public.tape_live_label ...         ON CONFLICT DO NOTHING;                                         × ceil(rows/N)
COMMIT;
```

- **Column lists** come from `dbshape.COLUMNS` (the DDL order).
- **Literals:** every value is `'<text with ' doubled>'::<DDL type>`; empty = `NULL`. A NUL byte is refused before rendering (category `other`). No value is ever placed in argv.
- **`CHECK_SQL` also reads `current_setting('standard_conforming_strings')`.** Start-up refuses if it reads anything but `on` (§7). That is belt and braces beside the SET LOCAL.
- **One transaction for all four tables per cycle** (Q-op-11). A reader never sees half a bump. The 10 s idle limit can only fire if psql stalls.
- **Timing and counts:**
  - per-statement times come from `Time:` lines, attributed to tables by statement order;
  - `up_proc_s` is the whole process, connect included;
  - labels skipped = rows sent − Σ `n` of `INSERT 0 n`.

## 5. How N is chosen from measurement (Q-op-10: approved)

- **Fixed before measuring.**
  - R8-C: every statement ≤ 5 s; the role cancels at 15 s.
  - N is chosen so that the predicted slowest statement is ≤ 2.5 s, which is 2× margin to 5 s.
- **Saturday, calibration** (R8-A, R8-E). Re-dated 2026-11-06 at N = 500 rows, `CPUQuota=100%`.
  - It includes the largest re-emit, 8,796 rows (SENSEX `drop` 15:35).
  - `s_per_row` = max over statements of (statement s ÷ statement rows).
  - N = floor(2.5 s ÷ max `s_per_row`), clamped to [100, 2000] rows. One N for all tables.
- **Operator cleanup** as postgres (R8-E).
- **Sunday, gate run** at that N. Its record goes into plan §16 against every R8-C threshold.
- **Second run the same day.** It is valid **only after the operator's cleanup**. Without cleanup, every label already exists and the run times DO NOTHING instead of inserts. So if Saturday's calibration and cleanup finish in time, the gate may run on Saturday too, keeping Sunday spare.
- The cleanup before Monday is the operator's.
- **The 30 s total** depends on rows/s, not on N. If it fails, the options are those of Q-1 plan §6.
- **No ruled value is loosened after a run.**

## 6. Metrics, errors, stop rule (requirements 4, 5; R8-D)

**New `live_metrics.csv` columns** (after the 27 `METRIC_COLS`, **only with `--db-write`**):
- per table, t ∈ {cycle, events, wall, label}: `up_s_<t>` (s), `up_max_stmt_s_<t>` (s), `up_rows_<t>` (rows), `up_stmts_<t>` (statements);
- `up_label_skipped` (rows), `cycle_grain_uq_violations` (distinct keys new this cycle), `up_proc_s` (s);
- `write_state` (sent | skipped | stopped | none);
- `werr_statement_timeout`, `werr_lock`, `werr_idle_tx_timeout`, `werr_rls_refused`, `werr_connection_limit`, `werr_connect`, `werr_other` (counts).

**SQLSTATE / outcome → category → action** (stderr text dropped after classification):

| Outcome | Category | Action |
|---|---|---|
| 57014 | statement_timeout | skip and count; the 2nd skip of the day (any skip category) stops |
| psql process timeout, rc 124 at 60 s | statement_timeout (Q-op-3) | as above |
| 55P03, 40P01 | lock | skip and count |
| connect failure with no SQLSTATE | **connect** (Q-op-3) | skip and count |
| 25P03 | idle_tx_timeout | immediate stop (Q-op-2) |
| 42501 | rls_refused | immediate stop |
| 53300 | connection_limit | immediate stop |
| 23505 not predicted | counted; reason `cycle_grain_uq_unpredicted` | immediate stop (Q-op-4) |
| 21000, a duplicate conflict key, NUL, anything else | other | immediate stop |

**More immediate triggers:**
- **A missed grid point.** `missed_now` > 0 at a cycle's start, **except at the first cycle of a fresh start** (correction 3).
  - Grid points before the first cycle of a fresh start (`committed is None`) are recorded in `missed_grid_points` as today, but never latch.
  - Evidence: on 2026-11-12 the runner started at 08:58 IST and recorded 83 rows with `missed_grid_points` 0.
  - A fresh start at 10:02 would record 8 (09:20 to 09:55) and keep writing.
  - Points lost across a **restart** latch (Q-op-12), so only a restart inside the same 5-minute window resumes writing.
- **Overrun:** lag + `wall_s` > 300 s (Q-op-5). This is the only missed-point signal under the sim clock (`live_runner.py:134-153`). R8-C's 240 s is a **gate** threshold, read from the metrics; Q-op-16 asks whether the first live day stops at 240 s instead.
- **Item 7a on a `drop` bump cycle** (Q-op-6):
  - Rule: `wall_s(T)` − median(`wall_s` of all cycles so far, T included) > that median. Only cycles with an `epoch_log` trigger `drop` at T count.
  - No flag before 6 cycles. Evaluated after T's write.

**Stop:**
- No further write call.
- The runner keeps cycling and writing files to the final; rc and files are unchanged.
- The latch is in `state.json` (`write_stop {reason, category, at}`, `write_skips`, `db_written`).
- The sentinel `<out>/<day>/WRITE_STOPPED` holds the same JSON.
- The heartbeat gets `write {state: "stopped", reason, skips, db_written}`.
- The runner never removes the latch or the sentinel. Skip counts persist across restarts.

**Clearing:** only `cli write-clear --day D --out DIR --note TEXT`, by hand (Q-op-7).
- It refuses while the heartbeat pid is alive or the state ∈ {starting, cycling, waiting}.
- It removes the latch, renames the sentinel to `WRITE_STOPPED.cleared.<utc>` and logs the note to `runner.log`.

**Alerting:** by files only.

## 7. Start-up refusal (requirement 6) and test-only re-dating (requirement 7, R8-A)

**`CHECK_SQL`** runs once through the sink, read-only, before any write. It reads:
- `current_user`, `rolsuper`, `rolbypassrls`;
- per table, DELETE and TRUNCATE (`PRIV_PROBE`), INSERT (all four) and UPDATE (cycle, events, wall);
- `current_setting('standard_conforming_strings')`;
- `(now() AT TIME ZONE 'Asia/Kolkata')::date`.

It refuses with rc 2 (Q-op-13), before any INSERT, if any of these holds:
- the role ≠ `tape_w`;
- the role = the RO DSN's user;
- super or BYPASSRLS;
- any DELETE or TRUNCATE on any of the four tables;
- a needed INSERT or UPDATE is missing;
- `standard_conforming_strings` ≠ `on`;
- `--day` ≠ the server IST date or ≠ the local IST date, unless re-dating applies, in which case the target "today" must equal both.

**`cli db-literal-check`** (box only; read-only; correction 4).
- One psql process as `tape_w` running `BEGIN READ ONLY;`, then `SET LOCAL TIME ZONE 'UTC';` and `SET LOCAL standard_conforming_strings = on;`.
- Then one `SELECT` per entry of `LITERAL_CASES`, the renderer's literal cast to its DDL type and shown as text (`::text`, or `to_char(... AT TIME ZONE 'UTC')` for timestamptz).
- Then `ROLLBACK;`.
- No table is named. It compares each server result with the expected text written by hand in `LITERAL_CASES`, and exits 0 only if all match.
- It proves the server's parsing without a write.

**Re-dating (`--test-redate-today`)** applies at the statement boundary only:
- `trading_day` becomes today (IST).
- Every `timestamptz` column of the DDL, found by type from `ddl.tables()`, is shifted by the same whole number of days Δ: `ts_ist`, `as_of`, `chain_run_ts`.
- `expiry` is unchanged (Q-op-8).
- Files, epochs and ids keep the source day, so the bump sequence equals the Local gate by construction.

**Why the live unit cannot reach it.** `cli` refuses with rc 2, before any connection, unless **all** of these hold:
- `--clock sim`; both templates carry `--clock real`;
- `--db-write`;
- `TAPE_LIVE_TEST_REDATE` = `--day`; no template sets it;
- `--day` < today (IST);
- today (IST) is a Saturday or Sunday.

That the date is not a special session is the operator's manual check (Q-op-8).

## 8. Restart (requirement 8)

- `state.json` carries `db_written`.
- On restart `TableModel` is rebuilt from the **U lines** of the `.db.csv` deltas with cycle ≤ `db_written`, plus the labels with `ts_ist` ≤ `db_written`.
- **What is resent** at the first write after a restart: every row whose current value differs from the model, that is, every row changed in cycles after `db_written`. This covers:
  - the skipped cycles;
  - case A: COMMIT landed, `state.json` was not saved, so the cycle is resent;
  - case A′: the process died before COMMIT, so the cycle is resent and the earlier send left nothing.
- **Why it is safe:**
  - Cycle, events and wall upserts rewrite identical values on their keys.
  - Labels are DO NOTHING, and the restored labels are the first-written ones (`writer.py:311`), so a resend counts as skipped.
  - No D line is needed.
- **Epoch ids:**
  - Restored from `state.json` (`writer.py:303`). uuid5 of (day, symbol, code_sha, n), so the ids continue.
  - Catch-up rebuilds do not bump.
  - Case D, a restart under another code sha: every id changes, all rows are re-emitted at the first cycle with its `as_of` (about 15,525 data rows on 11-06, plus wall and labels), and R6-H picks the new id.

## 9. Guards: 10 new, each red first

Each red-first failure is logged as `_l2_logs/2b_red_<guard>.log`. The test-side references are written independently in the test: `FakeTable` (PK, grain_uq with NULLS NOT DISTINCT, RLS day, 21000 on an in-statement duplicate, planted SQLSTATEs), a literal parser and `LITERAL_CASES` expectations.

| # | Guard | Asserts (ids are used in §10) | Red first |
|---|---|---|---|
| 1 | `live-2b-off` | 1a flag off: outputs' sha256 == golden; 1b heartbeat keys as at 56bf055; 1c `state.json` keys as at 56bf055; 1d 27-column metrics header; 1e zero non-read calls; 1f W DSN without the flag → rc 2; 1g flag on → write columns present | `--db-write` rejected by argparse |
| 2 | `live-2b-upsert-only` | 2a static: DELETE/TRUNCATE only in `PRIV_PROBE`; 2b static: INSERT only in the 4 templates; 2c no DELETE/TRUNCATE in any script sent (epoch fixture: drops and D lines); 2d rows sent per cycle == U lines of that cycle's `.db.csv`; 2e labels sent per cycle == that cycle's new labels; 2f at each write call, the cycle's `.db.csv` and state files exist with final bytes | `dbwrite` ImportError |
| 3 | `live-2b-statements` | 3a one psql per cycle; 3b BEGIN … COMMIT; 3c SET LOCAL lock_timeout; 3d SET LOCAL standard_conforming_strings; 3e ≤ N rows per statement (N = 7); 3f ceil(rows/N) statements per table; 3g column lists == DDL; 3h cycle clause; 3i events clause; 3j wall clause; 3k label DO NOTHING; 3l label without a target; 3m no RETURNING; 3n exact SET lists (prov included); 3o planted duplicates (cycle `24000`/`24000.0`, events NULL/NULL, wall, label) → nothing sent, `db_dupkeys.csv`, stop `dup_conflict_key`; 3p literal round trip; 3q empty → NULL; 3r NUL refused; 3s `db-literal-check` script is BEGIN READ ONLY … ROLLBACK and has no INSERT and no table; 3t the script is rendered completely before the process starts | no renderer |
| 4 | `live-2b-metrics` | Values stated by hand from the planted fake output. 4a per-table sums; 4b maxima; 4c rows; 4d statements; 4e label skipped; 4f `up_proc_s` > 0 and ≥ Σ statement times. Categories: 4g 57014; 4h 55P03; 4i 40P01; 4j 25P03; 4k 42501; 4l 53300; 4m no-SQLSTATE connect; 4n XX000 → other; 4o rc 124 → statement_timeout | no write columns |
| 5 | `live-2b-stop` | Immediate-stop cases: 5a 42501; 5b 53300; 5c 25P03; 5d other. Then: 5e connect once skips, a 2nd stops; 5f overrun; 5g restart gap → latch; **5h fresh start at 10:02 → writes, no latch, `missed_grid_points` 8**; 5i 7a on a planted slow `drop` cycle; 5j 7a before 6 cycles → no latch; 5k after a stop, zero write calls and later files byte-equal to the flag-off run, rc 0, done; 5l latch in `state.json` (restart writes nothing); 5m sentinel present; 5n heartbeat reason; 5o restart with the sentinel deleted still writes nothing; 5p 57014 once → skipped, no retry in that cycle; 5q the skipped rows are in the next write; 5r a 2nd skip → latch; 5s skip, restart, skip → latch; 5t `write-clear` refused while running; 5u `write-clear` clears after | no `DbWriter` |
| 6 | `live-2b-startup` | Each → rc 2, zero INSERT calls: 6a role ≠ tape_w; 6b role = RO user; 6c super; 6d BYPASSRLS; 6e DELETE on label; 6f TRUNCATE on events; 6g INSERT missing on wall; 6h UPDATE missing on events; 6i server date ≠ day; 6j local date ≠ day; 6k scs = off. Also: 6l the check is the first W call; 6m no credential in any message; the pass variant runs | no check |
| 7 | `live-2b-redate` | rc 2, before any W call, without: 7a `--clock sim`; 7b `--db-write`; 7c `TAPE_LIVE_TEST_REDATE` = day; 7d day < today; 7e Sat/Sun (weekday injected). With all met (Saturday injected): 7f trading_day = today; 7g every timestamptz +Δ, chain_run_ts included; 7h expiry unchanged; 7i files byte-equal to a non-redate run; 7j flag absent → Δ = 0. Templates: 7k 2b has `--clock real` and no `redate`/`REDATE`; 7l 2a likewise; 7m neither has `write-clear` or `--clock sim` | flag unknown |
| 8 | `live-2b-restart` | 8a case A resends exactly that cycle, `FakeTable` content unchanged; 8a′ case A′ resends the cycle; 8b two skipped cycles + kill → first write == rows changed since `db_written`, exactly; 8c labels resent count as skipped; 8d epoch ids equal to the uninterrupted run's; 8e `FakeTable` U-only + `newest_epoch_view` == D-applied at the end; 8f case D, another code sha → full re-emit counted in `up_rows_*` | no `db_written` |
| 9 | `live-2b-grain-uq` | Remap fixture: 9a a cross-cycle predicted row is withheld, so the fake raises no 23505; 9b an in-write-set predicted row is withheld; 9c counted once per key per day; 9d listed in `db_withheld.csv`; 9e writes continue; 9f a planted unpredicted 23505 → counted and stopped with the reason | the fake raises 23505 |
| 10 | `live-2b-confined` | 10a W DSN gone from `os.environ`; 10b never in argv; 10c never in outputs, log, heartbeat, sentinel or metrics (failing write psql with the password and `STDERR_MARK` in stderr); 10d write env carries the W password, not the RO one, and the reverse for reads; 10e write env is an allowlist, no AWS vars; 10f `dbwrite.py` has no subprocess/os/network imports; 10g `dbwrite.py` clean under `_secret_patterns()`; 10h write words in `services/tape_live/*.py` only in `dbwrite.py` | no sink |

**Expected guard count:** 23 + 10 = **33** → `TAPE LIVE GUARDS PASS (33/33)`.

## 10. Mutants: 109 new, and the assertions left without one (correction 5)

| Guard | Mutant → assertion that catches it | n |
|---|---|---|
| 1 | OFF-WRITES → 1e; OFF-COLS → 1d; OFF-HB → 1b; OFF-STATE-KEYS → 1a, 1c; DSN-IGNORED → 1f | 5 |
| 2 | D-AS-DELETE → 2c; D-AS-UPSERT → 2d; SENDS-STALE → 2d; WRITE-BEFORE-FILES → 2f; TRUNCATE-CONST → 2a; FIFTH-INSERT → 2b; LABELS-ALL-EVERY-CYCLE → 2e; LABELS-NOT-SENT → 2e | 8 |
| 3 | TWO-CONNECTIONS → 3a; AUTOCOMMIT → 3b; NO-LOCK-TIMEOUT → 3c; NO-SCS → 3d; N-IGNORED → 3e; N-HALF → 3f; COLS-RETYPED → 3g; CONFLICT-WRONG-TARGET → 3h; EVENTS-NO-TARGET → 3i; WALL-DO-NOTHING → 3j; LABEL-UPDATE → 3k; LABEL-TARGET → 3l; RETURNING → 3m; UPDATE-SKIPS-PROV → 3n; NO-DUP-CHECK → 3o; DUP-TEXT-KEY → 3o (`24000` vs `24000.0`); DUP-CHECK-WALL-ONLY → 3o (cycle and events plants); QUOTE-NAIVE → 3p; EMPTY-AS-TEXT → 3q; NUL-PASSES → 3r; LITCHECK-NOT-READONLY → 3s | 21 |
| 4 | STMT-TABLE-OFF-BY-ONE → 4a; MAX-IS-SUM → 4b; ROWS-ARE-INSERTED → 4c; STMTS-PER-CYCLE → 4d; SKIPPED-ZERO → 4e; TIMEOUT-AS-OTHER → 4g; LOCK-AS-TIMEOUT → 4h; DEADLOCK-AS-OTHER → 4i; IDLE-AS-OTHER → 4j; RLS-AS-OTHER → 4k; CONNLIMIT-AS-OTHER → 4l; CONNECT-AS-OTHER → 4m; UNKNOWN-AS-TIMEOUT → 4n; PROC-TIMEOUT-AS-OTHER → 4o | 14 |
| 5 | RLS-SKIPS → 5a; CONNLIMIT-SKIPS → 5b; IDLE-SKIPS → 5c; OTHER-SKIPS → 5d; CONNECT-STOPS → 5e; OVERRUN-NO-STOP → 5f; MISSED-NO-STOP → 5g; **FRESH-START-LATCHES → 5h**; 7A-IGNORED → 5i; 7A-EARLY → 5j; STOP-ENDS-RUN → 5k; STOP-NOT-LATCHED → 5l; NO-SENTINEL → 5m; HB-REASON-MISSING → 5n; SENTINEL-REMOVED → 5o; RETRY-LOOP → 5p; SKIP-LOSES-ROWS → 5q; SECOND-SKIP-NO-STOP → 5r; SKIPS-NOT-PERSISTED → 5s; CLEAR-WHILE-RUNNING → 5t; CLEAR-NOOP → 5u | 21 |
| 6 | ROLE-UNCHECKED → 6a; RO-USER-UNCHECKED → 6b; SUPER-UNCHECKED → 6c; BYPASSRLS-UNCHECKED → 6d; PRIV-ONE-TABLE → 6e; TRUNCATE-UNCHECKED → 6f; INSERT-PRIV-UNCHECKED → 6g; UPDATE-PRIV-UNCHECKED → 6h; DAY-UNCHECKED → 6i; LOCALDATE-UNCHECKED → 6j; SCS-UNCHECKED → 6k | 11 |
| 7 | REDATE-REAL-CLOCK → 7a; REDATE-NO-WRITE-FLAG → 7b; REDATE-ENV-UNCHECKED → 7c; REDATE-DAY-UNCHECKED → 7d; REDATE-WEEKDAY → 7e; REDATE-TS-ONLY → 7f; REDATE-NAMES (shift `ts_ist` by name only) → 7g; REDATE-EXPIRY → 7h; REDATE-FILES → 7i; REDATE-IN-TEMPLATE → 7k; REDATE-IN-2A-TEMPLATE → 7l; CLEAR-IN-TEMPLATE → 7m | 12 |
| 8 | RESTART-MODEL-EMPTY → 8a, 8b; RESTART-MODEL-COMMITTED → 8b; DBWRITTEN-BEFORE-WRITE → 8a′ | 3 |
| 9 | NO-PREFILTER → 9a; NO-WRITESET-GRAIN → 9b; GRAIN-COUNT-PER-CYCLE → 9c; WITHHELD-NOT-LISTED → 9d; MODEL-APPLIES-D → 9a (holder lost); UNPREDICTED-SKIPS → 9f | 6 |
| 10 | WDSN-LEFT-IN-ENV → 10a; WDSN-IN-ARGV → 10b; STDERR-KEPT → 10c; ENV-CROSS → 10d; WENV-ALLOWLIST → 10e; DBWRITE-SUBPROCESS → 10f; DBWRITE-SECRET → 10g; WRITE-WORD-IN-WRITER → 10h | 8 |

All names are prefixed `M-W-`.

**Total new:** 5 + 8 + 21 + 14 + 21 + 11 + 12 + 3 + 6 + 8 = **109**.

**Expected:** 61 + 109 = **170 mutants over 33 guards**, 33 controls. Last line: `TAPE LIVE MUTANTS PASS (170/170 caught x1, 33/33 controls x1)`.

Every new anchor must occur exactly once on LF bytes. This is checked with the `merge_anchor_check.py` pattern, expecting 170 mutants, 33 guards and 0 bad anchors, stated before the run.

**Asserted, not proven able to fail:**

| Assertion | Reason |
|---|---|
| 1g, flag on → write columns | red-first evidence only |
| 3t, script rendered before the process starts | structural: the bytes are `input=`; no anchorable mutant |
| 4f, `up_proc_s` | timing from `perf_counter`; the fake cannot set it |
| 4d's twin in guard 3 | the `ceil` count is proven by N-HALF |
| 6l, the check is the first W call | moving it needs a multi-site mutant |
| 6m, no credential in messages | messages are constants; guard 10's 10c proves the runtime path |
| 7j, Δ = 0 with the flag absent | the flag-off write path needs day = today, where Δ is 0 whatever the code does |
| 8c, labels resent count as skipped | the counter is proven by 4e |
| 8d, epoch ids | proven for files by the existing `live-runner-restart`; not for the write path |
| 8e, `FakeTable` equivalence | also a real-day gate check |
| 8f, case D | writer-side behaviour, guarded by `live-epoch` |
| 9e, writes continue | implied by 9a |

## 11. What a fake psql on Local can and cannot prove

**Can prove:**
- statement text, columns, conflict clauses, batching, one call per cycle;
- the SCS and lock_timeout lines;
- in-statement key uniqueness on DB-typed keys;
- the literal round trip against the test's own parser;
- rows sent == file rows; no DELETE/TRUNCATE;
- the stop/skip/latch logic per planted SQLSTATE;
- fresh-start vs restart missed points;
- the restart resend sets;
- the `FakeTable` U-only + `newest_epoch_view` == D-applied equivalence;
- the grain_uq prediction as modelled;
- secrets hygiene;
- byte-identity when off.

**Box only:**
- every timing;
- real RLS behaviour;
- the pooler's session mode, and whether 53300, command tags and `\timing` pass through;
- the role limits (15 s, 10 s, 2 connections);
- lock contention;
- the server's literal parsing (`db-literal-check` proves it read-only);
- `ON CONFLICT ON CONSTRAINT` on the NULLS NOT DISTINCT constraint as deployed;
- the box psql output format;
- a connection lost mid-COMMIT;
- the model's RSS on the box.

## 12. Gate order

1. Red-first logs for the 10 guards, then green. Then `tests/test_tape_live.py`: 33/33 (Tee-Object, `TAPE_RULE23_OVERRIDE_R1=1`).
2. Mutants x1: 170/170 caught, 33/33 controls. Alone, one heavy job.
3. LF export check: export with `git -c core.autocrlf=false archive` into a clean dir; anchor check (170 / 33 / 0, stated before); guards 33/33; the 109 new mutants x1.
4. Real-day runs, `tape_live_runner_equal.py --write fake`. **Three runs** (Q-op-9): 11-04 clean, 11-05 clean, 11-06 ooo, at most 2 in parallel. Each asserts:
   - the 380-file byte equality to `cli replay` still holds;
   - per cycle, rows sent == U lines + new labels;
   - `FakeTable` U-only + `newest_epoch_view` == D-applied at every cycle;
   - 0 duplicate conflict keys;
   - the withheld grain_uq count is reported;
   - peak working set is reported beside the flag-off 549.3 MB (11-06 ooo runner).
5. x5 matrix, by the operator outside CC: 170/170 x5, 33/33 x5.
6. **Commit**, by explicit path, gated on `M  <file>`, **only after step 5 passes and on the operator's word** (correction 7). Push to `tape-staging tape/live-l2`, only on the operator's word.
7. Box suite: `run_offline.sh` on the box at the committed head, Python 3.10, after 15:40 IST, `( ulimit -v 700000; … )`. Window and estimate in §16.
8. Install (install note §11). Then `cli live --check` with both env files. Then **`cli db-literal-check`**, read-only, before any write.
9. Saturday: calibration (§5), operator cleanup. Sunday: gate run, operator cleanup before Monday (R8-E). The record goes to plan §16 against R8-C.
10. First live 2b day, under the R8-D stop rule (R8-A).

## 13. Deviations from plan §4 and §15

1. **§4 "2b and the page implement the same rule."** 2b only writes. R6-H is the readers' rule, and 2b checks itself against it in the gate (`FakeTable` + `newest_epoch_view`).
2. **§4 "Rows are re-sent only when they change."** True per row. After a skip or a restart, rows are sent late and carry their change-cycle `as_of`, so DB `as_of` ≠ send time. The DDL comment "as_of (writer clock, UTC)" (`ddl.py:81`) is pre-existing and goes to the engine stream (E-6).
3. **§15 item 7a in-run:** a running median, with no flag before 6 cycles.
4. **Missed-point stop:** latches for restart gaps, never for the points before a fresh start's first cycle.
5. **Read-only guard scope:** see §1 and the plan §16 text.
6. **§15 item 10 (Q-1):** the volumes are accepted. 2b adds a U-only `TableModel`, whose memory is measured in gate step 4.
7. **Additions beyond the rulings:**
   - the INSERT/UPDATE and SCS start-up checks;
   - the duplicate-key stop;
   - `db_withheld.csv` and `db_dupkeys.csv`;
   - the `connect` category;
   - `db-literal-check`;
   - `write-clear`.

## 14. Not tested

- Everything under "Box only" in §11.
- IST midnight.
- A weekday holiday for re-dating (refused by design).
- The 2b unit under real systemd (template text only).
- Clock skew beyond the date check.
- `write-clear` on the box.
- An operator `tape_w` session holding the 2nd connection.
- Python 3.10 until the box suite.
- The assertions in §10 "asserted, not proven able to fail".

## 15. Open questions

**Operator.** Q-op-1 to Q-op-15 are answered and folded in above. New:
- **Q-op-16:** on the first live 2b day, should the overrun stop fire at R8-C's 240 s instead of 300 s?
- **Q-op-17:** if the box x5 run does not fit one night (§16), the fallback is: the box runs the 109 new mutants x1 plus the 61 x5, and the full 170 x5 stays the Local operator run.

**Engine stream:**
- **E-1:** does the session pooler pass SQLSTATE 53300, `\timing` and command tags through? Is the server PG ≥ 15?
- **E-2:** is RLS "today" evaluated as `(now() AT TIME ZONE 'Asia/Kolkata')::date`, including the final write at about 15:46 IST?
- **E-3:** grain_uq withheld rows: what should readers see?
- **E-4:** the data_contracts start timing.
- **E-6:** the DDL `as_of` comment.

The operator gives `TAPE_LIVE_W_DSN` to the engine stream for the password script (Q-op-14). The cleanup of re-dated rows is the operator's, under R8-E.

## 16. Time estimate (measured bases)

| Item | Basis (measured) | Estimate |
|---|---|---|
| Guards, Local | 23 guards: 6 min (`final_guards23_20261113_1558.log`, written 16:04) and 7 min (06:05 → 06:12) | 33 guards: about 12 min |
| Mutant run, Local | LF export 06:55 → 07:40 = 45 min, about 7 min of it guards, so 42 runs in about 38 min ≈ 54 s per run | x1: (170 + 33) × 54 s ≈ 10,960 s ≈ 3.0 h |
| x5 matrix, Local (operator) | 5 × 3.0 h | ≈ 15.2 h: one long run, not a night |
| LF export check | as above | 12 min + 109 × 54 s ≈ 1.8 h |
| Real-day, 3 runs | 38–47 min per invocation (11-06 ooo 10:52 → 11:30; 11-05 clean 08:47 → 09:34, paired) | about 1.5 h at 2 parallel (+10 % for rendering, an estimate) |
| Build, red/green, docs (Sonnet) | Phase B (2 guards, 12 mutants) ran about 8 h by log times on 2026-11-11 (08:41 → 16:31) | 10 guards, 109 mutants: about 20–26 h over 3 sessions |
| **Box suite** | **88912ef: 2:56:17 = 10,577 s, max RSS 337,068 kB** | below |

**Box suite estimate.** The tape-live step runs the mutants x5 with controls (`run_offline.sh:220`).
- At 88912ef that step was (49 mutants + 21 controls) × 5 = 350 guard runs.
- Charging the whole 10,577 s to them gives **≤ 30.2 s per run**. This is an upper bound, because the other 41 steps are inside it.
- **The 15:40 → 08:30 IST window** is 16 h 50 min = 60,600 s.

| Head | Runs (x5 incl. controls) | At 30.2 s per run | Fits? |
|---|---|---|---|
| 107-mutant count (the operator's figure) | (107 + 33) × 5 = 700 | 21,140 s ≈ 5.9 h | yes, about 2.9× margin |
| This plan, 170 mutants | (170 + 33) × 5 = 1,015 | 30,650 s ≈ 8.5 h | yes, about 2.0× margin |

- **Break-even:** 60,600 s ÷ 1,015 ≈ 59.7 s per run. The new guards run fixture days with writes, and the Phase B guards are heavier than Phase A's. So the per-run cost at 88912ef may understate the cost at the 2b head.
- **The 56bf055 suite now running** gives (61 + 23) × 5 = 420 runs.
  - Per-run cost = (its wall − the non-live steps) ÷ 420.
  - If it exceeds about 50 s per run (a 20 % margin under break-even), Q-op-17's fallback applies.
- **RSS:** 337,068 kB at 88912ef, under the `ulimit -v 700000` kB address-space cap. The new guards' peak is read from the same run.
