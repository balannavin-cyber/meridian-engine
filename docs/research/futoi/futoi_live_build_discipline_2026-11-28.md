<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_live_build_discipline_2026-11-28.md -->
# Live futures OI: build discipline, taken from the OFL 2b writer (MR-FOI3, Sat 2026-11-28)

**Operator ruling 2026-11-28 ~16:34 IST:** the live futures OI build uses the same discipline as the OFL lane. Sources read: `claude/2b_writer_plan.md` (rev 2), `claude/tape_stage_2b_build_gate_record_2026-11-15.md`, `claude/cc_prompt_tape_live_2b_writer.md`, `claude/ofl/MR_OFL10_session_prompt.md`. The harness code itself (`tests/test_tape_live.py`, `tests/tape_live_mutants.py`, `tests/run_offline.sh`, the anchor-check script) is read by CC in the Stage 1 plan, from git.

## 1. What carries over, and its FOI form

| OFL practice | FOI form |
|---|---|
| Plan on Opus in plan mode, STOP; build on Sonnet; advisor review step by step | Same. Stage 1 plan prompt is plan-only; build prompts come after the plan is approved |
| Writer **off by default**; flag absent = no sink built, no write call | `capture_futures_oi_1m.py` needs `--db-write`; absent = dry run (prints rows, writes nothing). Plus `MERDIAN_FUTOI_1M_ENABLED=0` exits 0 before any call |
| **Dedicated write role**, never `service_role` on the box (`tape_w`: least grants, RLS `trading_day = today IST`, `statement_timeout`, idle-tx timeout, `CONNECTION LIMIT`, own env file mode 600) | **Proposed `futoi_w`**: INSERT + UPDATE on `futures_oi_1m` only; no DELETE/TRUNCATE; RLS on IST trading day; statement_timeout 15 s; CONNECTION LIMIT 1; credential in its own env file, never in `.env`, argv or logs. Engine authors, operator applies (ruling A). DECIDE: accepted? |
| Write SQL confined to one module (`dbwrite.py`), stdlib, no subprocess/network; a guard proves write words exist nowhere else | Same: write text only in the FOI writer's db module; a confinement guard |
| Upsert-only; no DELETE/TRUNCATE text in the write path (static guard) | Same; conflict target `(symbol, expiry_date, ts)` |
| Start-up refusal before any write: role ≠ writer role, super/BYPASSRLS, DELETE/TRUNCATE held, missing INSERT/UPDATE, server IST date ≠ run day, `standard_conforming_strings` ≠ on | Same check set against `futoi_w` |
| Error SQLSTATE → category → skip or stop; stop is **latched** in a root file, survives restart, cleared only by a manual `write-clear` | Same shape: a gap minute is skipped and counted; RLS/role/other errors stop and latch; capture to file continues |
| Files first, then DB; rows sent == rows in that minute's file | Each minute's rows also appended to a local CSV under the out dir before the upsert; guard asserts equality |
| Heartbeat + sentinel files; alert by files | Heartbeat JSON per run; `script_execution_log` row per run (engine convention) — both |
| Guards **red first** (failure logged before the code exists), then green | Same; red logs kept |
| Mutants: each caught **on its intended assertion**, controls pass; counts **stated before** the run; anchors occur once on LF bytes (0 bad anchors) | Same harness pattern, own files (`tests/test_futoi_live.py`, `tests/futoi_live_mutants.py`) |
| "Asserted, not proven able to fail" list and "Not tested" list in the plan | Same, mandatory |
| Fake sink on Local proves text/logic; box proves timing, RLS, pooler, role limits | Fake Dhan response (from Stage 0a/0b samples) + fake psql; box-only list stated |
| LF export check (`git -c core.autocrlf=false archive`), suite from the export | Same |
| Real-day replay before live | Replay the recorded Stage 0b minutes and a planted roll day through the row builder |
| x5 matrix by the operator outside CC; **commit only after x5, on the operator's word, by explicit path gated on `M  <file>`**; push only on word | Same; branch `foi/live-ingest`, tree `~/meridian-foi` |
| Box suite at the committed head under `ulimit -v 700000`, outside 08:30–15:40 IST weekdays; added to `run_offline.sh` | Same |
| Install, `--check`, read-only literal check before the first write; first live day under the stop rule; gate record file | Same; first live FOI day after deploy in the S90-J window |
| Rulings per session in `rulings_mr_<series><n>.md`; gate records per step | `claude/futoi/rulings_mr_foi3.md`; `futoi_stage1_build_gate_record_<date>.md` |
| Thresholds fixed before measuring, never loosened after a run | Same (e.g. call budget per minute, rows per minute = 6, statement ≤ 5 s) |

## 2. What differs, and why

- **Scale.** 6 rows a minute against OFL's re-emits of up to ~14,000 rows: no batching (`N`) calibration, no grain-unique withholding, no epoch model. The mutant count should be far smaller; the plan states it computed, not targeted.
- **Shared Dhan quote limit.** OFL reads from S3/psql; FOI calls Dhan once a minute beside the engine. The second-of-minute choice comes from Stage 0a Step 2, and a guard proves at most one quote call per minute.
- **No re-dating.** The table is small and the operator can delete test rows; a re-dated gate run is only needed if RLS on today blocks the box check. The plan says which.
- **Existing engine files untouched.** Instead of OFL's flag-off byte-identity golden, a guard asserts `capture_index_futures_snapshot_local.py` and every existing capture file are byte-identical to the branch base.

## 3. Engine-owned items this adds (go to STREAMS §3 when the DDL is drafted)

`futures_oi_1m` DDL + RLS + COMMENT (live statements, not commentary); role `futoi_w` with its limits and grants; `merdian_ro` SELECT + policy; `data_contracts` row (ADR-031); the cron line. The engine authors the SQL; the operator applies it.
