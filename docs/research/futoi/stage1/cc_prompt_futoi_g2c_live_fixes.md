<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/stage1/cc_prompt_futoi_g2c_live_fixes.md -->
# CC prompt: FOI3 G2c, live-path defects found in the review of f49895b (29 Nov 2026)

## Lane review of f49895b

The review was done from the clone, reading `live.py`, `cli.py`, `runner.py` and `dbwrite.py`.

| # | Severity | Defect | Effect on a live day |
|---|---|---|---|
| H | **critical** | Under the real clock, `run_day` always starts at `start_idx = 0`; `resume_from` is test-only. `RealClock.wait_until` does not sleep for a target already in the past. | A systemd restart at 11:07 calls Dhan back-to-back for every grid point from 09:15 to 11:06. That hits the rate limit, and it writes 11:07 prices into rows stamped 09:15, 09:16 and so on. The verdict would not catch it, because the row counts would look complete. **Data corruption.** |
| I | high | `startup_verdict` (R1–R10) runs only under `--check`, never at the start of a live session. | A session can write under a wrong role or the wrong server date without refusing. |
| J | high | `live.set_supabase_env_from_engine` / `read_engine_env` are defined but never called. `cli.__main__` passes no `env` to `run_day`. `preflight_gate_credential` is never called. | `SUPABASE_URL` and the service key are not in `os.environ` when `core.trading_calendar_gate` and `core.execution_log` import. The gate falls back to a bare `_load_dotenv()` from the unit's working directory, which is not the engine tree. The R-gate's "missing means exit 2" never fires. |
| K | high | `ScripmasterSource.fetch` ignores psql's return code. | A failed read returns zero rows, so C = 0 and the session captures nothing. If `SM_EXPIRY_DATE` is a text column, `text >= date` is a psql error, and this failure is silent. |
| M | medium | The orphan path (start after 15:40:30, or the grid already exhausted) calls `_finalize_verdict(..., sink=None)`. | The verdict cannot read `rows_written` or `distinct_ltp` from the table, so the orphan's verdict is computed from nothing. |
| N | low | `count_today()` and `distinct_ltp()` return 0 on any psql failure. | One transient read failure during the verdict makes it fail as if rows were missing. |

## Paste block

```
G2c. The review of f49895b found live-path defects. Fix all of them before G3; do not start G3.

H (critical) Restart burst. Under clock=real, a restart starts at start_idx 0, and wait_until never sleeps for a past target, so a restart at 11:07 calls Dhan back-to-back for 09:15..11:06 and writes 11:07 prices under past ts. Fix: under the real clock, every grid point whose :30 target is already more than CATCHUP_S = 20 s in the past at the moment it would be attempted is NOT attempted. It is left out of `attempted`, so it counts in M exactly as the plan's missed-minute arithmetic expects; it gets no Dhan call and no row. Likewise, if a wait overruns (the target passed by > 20 s while the previous point was still running), skip that point the same way. Add constant CATCHUP_S with a one-line belief. Guard in tests/test_futoi_1m_live.py: a fake now() at 11:07:05 on a fresh day gives the first Dhan call for grid 11:07 and zero calls for 09:15..11:06, which count as M = 112. A second case: a fake clock where the 10:00 call takes 50 s gives 10:01 skipped and 10:02 attempted. Mutants RESTART-BURST (the skip removed) and CATCHUP-NEVER (CATCHUP_S huge).

I Start-up check at live start. Before the first Dhan call of a live --db-write session, run the same login check as --check (live.real_check). Any refusal means exit 2 with the R-reason in the heartbeat and the ledger, and no Dhan call. A wrong role must also never reach send(). Guard: the fake psql returns role=postgres, giving exit 2 and zero Dhan calls. Mutant STARTUP-CHECK-SKIPPED.

J Supabase env before the core import. In cli __main__, before run_day: parse the engine .env (creds.resolve_engine_env_path(os.environ) then live.read_engine_env), call preflight_gate_credential on it (missing or empty means print the reason and exit 2), then live.set_supabase_env_from_engine. Nothing from that dict is ever printed. Guard: a fixture env file without SUPABASE_SERVICE_ROLE_KEY gives exit 2 before any adapter call; with both keys, os.environ holds them before core.* is in sys.modules (assert that order). Mutant GATE-ENV-NOT-SET.

K Scripmaster failure. A non-zero psql rc, or zero rows for either symbol, raises a named error; run_day exits 2 with reason scripmaster_read_failed or no_contracts_<SYMBOL>, and makes no Dhan call. Make the filter type-safe for both a text and a date column: `"SM_EXPIRY_DATE"::date >= <date literal>`, and order by `"SM_EXPIRY_DATE"::date`. Keep SELECT_COLUMNS and the INSTRUMENT/UNDERLYING_SYMBOL filters as they are. Guard: fake psql rc=1 gives exit 2 and zero Dhan calls; an empty SENSEX result gives exit 2 no_contracts_SENSEX. Mutant SCRIPMASTER-RC-IGNORED.

M Orphan verdict. On the exhausted or past-15:40:30 path with db_write, construct the sink and pass it to _finalize_verdict so rows_written and distinct_ltp come from the table. Guard on the X24 shape with the real-sink interface faked. Mutant ORPHAN-VERDICT-NO-SINK.

N Verdict reads: count_today and distinct_ltp retry once after 5 s on a non-zero rc; a second failure raises (the verdict then fails as verdict_read_failed, distinct from a short day), never returns 0. Heartbeat reads may still degrade, but they log the failure category, never 0 silently.

Rules as before. tests/test_futoi_1m.py and fixtures.json are frozen (the change-request route if unavoidable). Red-first for each new guard against f49895b (git archive). Every python run is under ( ulimit -v 700000; ... ). No network, DB or .env access in tests. Gate: old suite 17/17 + selftest 22/22 + live file all PASS. Commit by explicit path: "FOI3 WIP G2c: restart catch-up skip, startup check at live start, gate env before core import, scripmaster failure refusal, orphan verdict sink, verdict read retry". Push, then report the sha, the summary lines and the red-first log path.
```

## Operator query to run alongside (answers K's type question)

```sql
SELECT column_name, data_type FROM information_schema.columns
 WHERE table_schema='public' AND table_name='dhan_scripmaster'
   AND column_name IN ('SM_EXPIRY_DATE','LOT_SIZE','SECURITY_ID','UNDERLYING_SYMBOL','INSTRUMENT','EXCH_ID','SEGMENT')
 ORDER BY column_name;
```
