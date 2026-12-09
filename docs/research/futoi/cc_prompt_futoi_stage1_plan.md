<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/cc_prompt_futoi_stage1_plan.md -->
# CC prompt: Stage 1 writer, PLAN ONLY (MR-FOI3, Sat 2026-11-28)

Discipline: `futoi_live_build_discipline_2026-11-28.md` (OFL 2b pattern). Inputs: `futoi_stage0a_record_2026-11-28.md`. Plan on Opus in plan mode, STOP; build on Sonnet only after the operator approves the plan. Production box, tree `~/meridian-foi`, branch `foi/live-ingest`.

Start (production `ssm-user@ip-172-31-35-90`, plain bash):

```
cd ~/meridian-foi && claude --model opus --permission-mode plan
```

Prompt:

```
PLAN ONLY. Stay in plan mode. Write no code, run no tests, make no commit, push or branch change, touch no database and nothing in ~/meridian-engine or ~/meridian-cc, never open or print any .env. Reads through ./bin/roq.sh as merdian_ro only. When the plan is written to docs/research/futoi/stage1/futoi_stage1_writer_plan.md and printed, STOP and wait.

Task: plan capture_futures_oi_1m, a live writer of one row per index-futures contract per minute (NIFTY and SENSEX, up to 3 monthly contracts each) into a new operator-only table public.futures_oi_1m, built to the same discipline as the tape 2b writer.

Read first (cite file:line for every claim):
- docs/research/futoi/stage0/futoi_stage0a_fields_2026-11-28.md, futoi_stage0a_farmonth_2026-11-28.md, sample_response_fields.json, farmonth_quote_sample.json
- the tape 2b harness and writer, as the pattern to copy: tests/test_tape_live.py (GUARDS, FakeTable, FakeShell/FakeWriteShell), tests/tape_live_mutants.py (anchors, controls, --repeat, --only), the anchor-check script it uses, tests/run_offline.sh, services/tape_live/dbwrite.py, services/tape_live/live_sources.py (PsqlWriteSink, w_env, redact), services/tape_live/cli.py (write-clear, --check), docs/tape/L2_live_runner_plan.md section 16
- capture_index_futures_snapshot_local.py (resolver, credential load, headers), core/execution_log.py, core/trading_calendar_gate.py, reload_dhan_scripmaster.py

Fixed facts (from Stage 0a; do not mark TO CONFIRM):
- POST /v2/marketfeed/quote, body {"NSE_FNO":[ids],"BSE_FNO":[ids]}, headers access-token, client-id; 17-key block per contract under data.<segment>.<id>.
- oi and volume are index units; contracts = units / that contract's LOT_SIZE; LOT_SIZE differs between contracts of one index (SENSEX 20 vs 25). Store lot per row.
- last_trade_time is a string DD/MM/YYYY HH:MM:SS with no timezone; store it raw (text); no parsed column until Stage 0b establishes the zone.
- The engine's scheduled Dhan marketfeed calls are ltp only, at second :00 of 5-minute cron marks plus 09:09 and 09:11 IST. The writer calls at second :30.
- dhan_scripmaster can lack the far month for up to ~15 days after a monthly expiry (loader runs on the 1st and 15th). The writer writes what resolves, never substitutes, and records how many contracts resolved.
- Operator rulings: the writer gets its own role futoi_w (INSERT and UPDATE on futures_oi_1m only; no DELETE or TRUNCATE; RLS limiting rows to the IST trading day; statement_timeout 15 s; CONNECTION LIMIT 1); its credential lives in its own env file, mode 600, never .env, argv, logs or chat. The engine authors all DDL, role and grant SQL and the operator applies it. Stage 1 deploys on the current production box.

Requirements:
1. Off by default: no --db-write = dry run (prints the rows it would send, sends nothing to the database). MERDIAN_FUTOI_1M_ENABLED=0 exits 0 before any Dhan call.
2. Process shape: compare (a) one cron line per minute and (b) one process per session started by cron and running to 15:41 IST, on memory (box 1.9 GB, no swap), restart semantics, missed minutes, script_execution_log volume and failure visibility. Recommend one; the operator rules.
3. Session: a call each minute 09:15 to 15:30 IST plus one at 15:40, at second :30; at most one quote call per minute (guard). Gated by core/trading_calendar_gate.py, imported, not copied.
4. Contracts: resolved once per session from dhan_scripmaster (same columns and filter as the existing resolver, expiry >= today IST, first 3 by expiry per symbol); lot from LOT_SIZE. Fewer than 3: write what resolves, record contracts_resolved, WARNING; never substitute.
5. Row: ts = start of the IST minute, stored as true UTC; captured_at; symbol, expiry_rank, expiry_date, security_id, lot_size, ltp, oi, volume, last_trade_time_raw, source. Absent key = NULL, never 0.
6. Files first: each minute's rows appended to a dated local CSV under an out dir before the upsert; a guard proves rows sent equal rows in that minute's file.
7. Write path: SQL text only in one module (no subprocess, no network import); psql sink as futoi_w with the password in env, never argv; one connection; upsert on (symbol, expiry_date, ts); no DELETE or TRUNCATE text anywhere in the write path (guard).
8. Start-up refusal before any write: role is not futoi_w; superuser or BYPASSRLS; DELETE or TRUNCATE held; INSERT or UPDATE missing; server IST date not today; standard_conforming_strings not on.
9. Errors: classify Dhan outcomes (200, 429, 401/403, DH-901/DH-904 bodies, timeout, non-JSON, missing data block) and DB outcomes by SQLSTATE, each to skip-and-count or stop. Stop = no further DB write, and on 401/403/DH-901 no further Dhan call that day; latched in a root file that survives restart, cleared only by a manual write-clear; sentinel + heartbeat reason. State every threshold (e.g. how many consecutive skipped minutes stop the writer) as a number with its derivation, fixed before any measurement.
10. Heartbeat file and script_execution_log row(s) in the engine's ExecutionLog convention; say how many rows a day the chosen shape writes.
11. Existing engine files unchanged: a guard asserts capture_index_futures_snapshot_local.py and every other existing file are byte-identical to the branch base.

The plan must contain: files to add (none edited outside new files, tests and run_offline.sh, unless argued); env var and flag names; the DDL, role, grants, RLS policy, COMMENT and merdian_ro SELECT as DRAFT SQL for the engine, each statement in its own block, plus the data_contracts row; each guard with the failure it must show before the code exists (red first); each mutant and the assertion meant to catch it; guard and mutant counts computed, not targeted; fixtures (recorded Stage 0a responses; roll day; 2 contracts; 429; 401; DH-904 body; timeout; non-JSON; missing oi key; clock edges 09:14:30, 09:15:30, 15:30:30, 15:31:30, 15:40:30; non-trading day); what fakes on the box can and cannot prove (box-only list); gate order (red/green, guards, mutants x1, LF export check, replay, x5 by the operator outside CC, commit on the operator's word only, box suite under ulimit -v 700000 outside 08:30-15:40 IST weekdays, install, --check, first live day); asserted-not-proven list; not-tested list; open questions for the operator and for the engine; time estimate from measured tape 2b figures, scaled and stated as an estimate.
```
