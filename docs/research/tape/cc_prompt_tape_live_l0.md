# CC prompt: tape live flow-vs-book, phase L0 (rules, tests, writer in replay mode, verify), Fri 2026-11-06

Paste into the Claude Code session opened in `C:\wt-tape-live` (PowerShell, Windows, Python 3.12, branch `tape/live-l0` cut from engine `main`). Model routing: plan on Opus, write the plan to a file, **STOP**; the operator switches `/model` to Sonnet himself, then you build. **Do not `/clear` between plan and build.**

You are building phase **L0** of the live flow-vs-book view. The binding spec is `docs/tape/tape_live_flow_vs_book_spec_v0.1.md` (the operator copies it in before this session). Read it first, in full. Its sha256 must be `d9e8222838bcd53c7336109273de1f3cf87972767471d56b34eafa5d9e8493e1`: print `SPEC HASH OK` or stop. Where this prompt and the spec differ, the spec's rules (section 4) and this prompt's scope line win.

**Scope line (binding).** Worktree `C:\wt-tape-live`, branch `tape/live-l0`. `origin` = `meridian-engine`: **never push to it**. `tape-staging` = `balannavin-cyber/meridian-tape-staging`: push **only** `tape/*` branches, no force. Never commit `.env` or `.claude/settings.json`; add files by explicit path. **No network, no S3, no database, no Supabase, no production box, no retail box, no Dhan.** You may read `C:\tape_data\` (raw days 2026-11-02 .. 06 and the `out_`, `cyc_`, `chain_` folders) read-only. You write only under `services/tape_live/`, `tests/`, `docs/tape/` and one SQL file `sql/2026-11-06_tape_live_tables.sql`, which you **never apply**. Nothing you write is imported by `services/tape_runner/` or shipped by `install.sh`. Standard library only, Windows-safe (explicit UTF-8, `newline="\n"`, `pathlib`, no `resource`/`fcntl`/`ulimit`).

**Pre-registration discipline (v0.4, binding).** Display only. No code here reads or writes spot outcomes, computes agreement with price, lead, coverage or range-by-group. The live labeller may read a chain run only to learn the two wall strikes (spec s3), through one function in one module, and that is the only chain-side access. Nothing in `services/tape_live/` writes to the six `tape_*` tables or is read by `services/tape_scoring/`.

## 0. Housekeeping (print each PASS line)

1. `git status --porcelain` empty (or `?? .env`, excluded via `.git/info/exclude`). `git rev-parse --short HEAD` printed (expected `79efb0b` or later). `git remote -v` quoted: `origin` is the engine, `tape-staging` is the staging repo.
2. `SPEC HASH OK` as above.
3. Read before designing and quote what you found in the plan: `services/tape_offline/process_day.py`, `merdian_compute/tape/minute.py`, `replay.py`, `classify.py`, `cycle.py`, `events.py`, `chain_events.py`, `services/tape_db/tape_schema.py` (the column authority), `services/tape_offline/load_day.py`, `tests/test_tape_t1a.py` and `tests/test_tape_t1b.py` (fixture and planted-truth patterns), `docs/tape/T1a_plan.md`, `docs/tape/T1b_plan.md`, `tests/run_offline.sh`.

## 1. Plan (Opus): write `docs/tape/L0_plan.md` before any code

Decide and justify, with measurements where it says so:

1. **Incremental processing.** Can T1a/T1b carry state per token across segments? Option B (carry state, with a guard that incremental output equals batch output byte for byte) or option A (re-run the day so far each cycle). **Measure** option A's runtime on `C:\tape_data\2026-11-06` at the 14:00 mark (segments up to 14:00) on this machine and report it; say plainly that this machine is not the production box.
2. **Column map.** For every column the spec names, show the line in `tape_schema.py` that proves it exists, and the bin endpoint convention in `cycle.py` ([T-5, T) or (T-5, T]). Any column the spec uses that does not exist: list it and propose the substitute; do not invent.
3. **Module layout** under `services/tape_live/`: `rules.py` (pure: `derive_flags`, `label_wall`), `writer.py` (replay-mode driver and the live-row builders; no I/O except through the CLI wrapper), `wall_source.py` (the one place that obtains the two wall strikes; in L0 it reads a CSV of chain runs, in a later phase a SELECT on `gex_strike_snapshots`), `verify_day.py`, `cli.py`. Pure modules: no clock, no randomness, no network.
4. **SQL file** `sql/2026-11-06_tape_live_tables.sql` for `tape_live_cycle`, `tape_live_events`, `tape_live_wall`, `tape_live_label` (spec s3), idempotent `IF NOT EXISTS`, RLS on, `SELECT` policies for `tape_ro` and `merdian_ro` only, `REVOKE ALL` from `anon, authenticated`, a comment on each table ("display only, never scored"). Columns generated from or asserted against `tape_schema.py`, never retyped.
5. **Replay mode contract.** `python -m services.tape_live.cli replay --day 2026-11-06 --raw C:\tape_data\2026-11-06 --chain-runs <csv> --out <dir>` feeds the day's segments one at a time in time order, and after each 5-minute cycle writes the live rows and labels to CSV files in `<dir>`. Deterministic: byte-identical across two runs; a `run_manifest.json` with input and output sha256s.

## 2. Build (Sonnet), tester-first: must-fail guards and mutants before the code

Fixtures carry real data's precision (real column names, real value ranges from the loaded days) and planted truth computed by the generator, not by the code under test.

| Guard | PASS | Mutant (caught 5/5, each with a control) |
|---|---|---|
| `live-vectors` | the 11 spec vectors give the stated label and `partial` | M-L-HIT-ABSORBED-SWAPPED, M-L-NOREAD-AS-QUIET, M-L-C-WHEN-NOT-EVALUABLE, M-L-ORDER-CHANGED |
| `live-derive` | planted events and cycle rows give the stated flags: lookback exactly (T-15, T]; N counts `side = ask` only; C counts `CONC` only; `conc_evaluable` flips at 12 prior bins; `thin_evaluable` at 20 present minutes; `untraded` only at/after 10:00 | M-L-LOOKBACK-10, M-L-LOOKBACK-20, M-L-BID-COUNTED, M-L-EVAL-11, M-L-UNTRADED-ALWAYS |
| `live-wall-floor` | the chain run used for grid point T is the latest run whose timestamp floored to 5 minutes is <= T | M-L-WALL-NEXT-RUN |
| `live-first-wins` | a label row, once written for `(symbol, day, ts_ist, wall, rule_version)`, is not changed by later data; the live-cycle rows are | M-L-LABEL-OVERWRITE |
| `live-equal-offline` | **replay output equals the offline `tape_strike_cycle` and `tape_events` rows byte for byte** for 2026-11-04, 11-05 and 11-06 after the final cycle (compare against `cyc_<day>`), and label rows equal the labels recomputed from the final rows | M-L-DROPS-LATE-SEGMENT, M-L-CUM-RESET-AT-SEGMENT |
| `live-causal` | shuffling bins after T leaves every row at or before T unchanged | M-L-USES-FUTURE-BIN |
| `live-verify` | `verify_day` reports 100% agreement on the clean replay; on a replay with one planted late segment it lists exactly that cycle with cause `late_segment`; a planted wall change lists `chain_run_differs` | M-L-VERIFY-IGNORES-DIFF |
| `live-deterministic` | two runs byte-identical; manifest hashes match | M-L-NONDETERMINISTIC |
| `live-no-outcomes` | text + AST scan: no spot/outcome/agreement/lead/coverage/`straddle_atm` identifiers; chain access only inside `wall_source.py` | M-L-JOINS-OUTCOMES |
| `live-isolated` | not imported by `services/tape_runner/` or `services/tape_scoring/`; not shipped by `install.sh`; stdlib only (AST); writes no `tape_*` table name from the six (text scan of the SQL and code) | M-L-WRITES-SIX-TABLES, M-L-IMPORTS-SUPABASE |
| `live-sql` | the SQL file has RLS on all four tables, exactly the two `SELECT` policies, no grant to `anon`/`authenticated`, no reference to the six tables | M-L-SQL-ANON-GRANT |

Add the suite to `tests/run_offline.sh` (report the step count before and after). Run each mutant 5 times with its control. Windows: run the Python tests directly; the operator's TAPE_RULE23_OVERRIDE_R1 convention applies (R-1).

## 3. Evidence to report, then stop

- The housekeeping PASS lines and `SPEC HASH OK`; `docs/tape/L0_plan.md`; the file and commit list.
- The incremental decision with its measurement, and the column map (including any missing column).
- Guard and mutant results (counts caught of planned, per guard); the `live-equal-offline` line for each of the three days with row counts.
- The label distribution per symbol and day from the replay (counts of HIT / ABSORBED / THINNING / QUIET / NO_READ, and the NO_READ reasons): **counts only, no outcomes**.
- The branch pushed to `tape-staging` only; head sha.
- Anything the spec could not settle, listed, with your proposed default.

Do not build the page, the S3 poller, the Supabase client, the production install, or anything that runs during market hours. Those are L1 to L3.
