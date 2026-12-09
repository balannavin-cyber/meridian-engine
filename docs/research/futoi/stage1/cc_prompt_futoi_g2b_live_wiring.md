<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/stage1/cc_prompt_futoi_g2b_live_wiring.md -->
# CC prompt: FOI3 G2b, wire the live path (written 29 Nov 2026, against b00e124)

## Why this gate exists

This is a lane review of b00e124, read from the clone.

G2 is green against the fakes, but **the writer cannot run a live session**. The guards never touched
the real wiring.

| # | Finding | Effect on a live start |
|---|---|---|
| 1 | `services/futoi/cli.py` has no `if __name__ == "__main__"` block | The unit's `python3 -m services.futoi.cli live …` imports the module and exits 0: a silent no-op day |
| 2 | `--check` is parsed but `main()` never calls `check()` | `live --check` would fall through into `run_day`, i.e. run a session |
| 3 | `--clock` defaults to `sim`, `run_day` never reads `clock`, and the unit template passes no `--clock` | No real clock exists: nothing sleeps to second :30 |
| 4 | `main()` is called with `dhan=None, sink_factory=None` | There is no real Dhan quote client and no real psql sink |
| 5 | `runner._default_row_source` returns `contracts.DEFAULT_SCRIPMASTER_ROWS` (a constant) | A live run would capture fixture security IDs, not today's contracts from `dhan_scripmaster` |
| 6 | `_default_cred_reader` returns placeholder strings, and `_default_ledger_factory` is a no-op namespace | Dhan credentials are not read; no `script_execution_log` row is written |
| 7 | `--rss-cap-mb`, `--kill-file`, `--disk-floor-mb`, `--start` and `--db-batch-rows` are parsed and unused | These options do nothing |
| 8 | The heartbeat calls `sink.table.count()` | That works on the fake sink only |

## Paste block

```
G2b: the live path is not wired, and no guard caught that. Fix it before G3. Do not start G3.

Findings (from a review of b00e124):
1. services/futoi/cli.py has no __main__ block, so `python3 -m services.futoi.cli live ...` is a silent exit 0.
2. --check is parsed but never dispatched; `live --check` would run run_day.
3. There is no real clock. run_day ignores `clock`; the unit passes no --clock.
4. There is no real Dhan quote client and no real psql sink; main() gets dhan=None, sink_factory=None.
5. _default_row_source returns DEFAULT_SCRIPMASTER_ROWS (fixture contracts) instead of reading dhan_scripmaster as merdian_ro.
6. _default_cred_reader returns placeholders; _default_ledger_factory is a no-op, so no script_execution_log row.
7. --rss-cap-mb, --kill-file, --disk-floor-mb, --start and --db-batch-rows are unused.
8. The heartbeat calls sink.table.count(), which exists on the fake only.

Wire it in a NEW module services/futoi/live.py, which cli.py imports. It holds only the real adapters, each matching the interface its fake already has in tests/test_futoi_1m.py:
a) RealClock: given the grid, sleeps until second :30 of each grid point's minute in IST (next boundary computed from time.time(), never accumulated). It refuses a start after 15:40:30 with the orphan path the plan already defines. Inject now() and sleep() so a guard can drive it without waiting.
b) DhanQuoteClient: POST https://api.dhan.co/v2/marketfeed/quote. It re-reads the credential via creds.read_dhan_credential(creds.resolve_engine_env_path(env)) on EVERY call, uses a 10 s timeout and the existing quote_source.classify / classify_exception. The token never reaches a log, an exception message, the heartbeat or counters. stdlib urllib only; no new dependency.
c) PsqlSink: runs dbwrite.write_argv(...) with the DSN passed only through the environment built by dbwrite.w_env (never on argv), send(script, rows) feeding the script on stdin, classify_sqlstate on a failure, and count_today() = SELECT count(*) for today's trading_day as futoi_w. Replace the heartbeat's sink.table.count() with a sink method that both the fake and the real sink provide (add count_today to the fake in the test file ONLY via the change-request route below).
d) ScripmasterSource: reads dhan_scripmaster as merdian_ro with psql, using MERDIAN_RO_DSN from contracts.read_ro_credential($MERDIAN_RO_ENV_FILE or ~/.merdian_ro_env). It returns rows in the shape resolve_from_rows takes, with the same columns, filter and order the plan section 6 names. Never DEFAULT_SCRIPMASTER_ROWS on the live path.
e) Ledger: core.execution_log.ExecutionLog with script_name capture_futures_oi_1m and expected_writes as run_day passes it. SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are set into os.environ from the engine .env BEFORE core.* is imported (plan Q-OP-10). preflight_gate_credential failing means exit 2.
f) cli.py: the __main__ block calls sys.exit(main(sys.argv[1:], os.environ, dhan=<real>, sink_factory=<real>)) and passes row_source, cred_reader, ledger_factory and clock="real" through to run_day. `live --check` dispatches to check() and, if that returns 0, performs a real login as futoi_w (current_user, rolbypassrls = f, count_today()) and prints CHECK PASS or CHECK FAIL <reason>. It writes nothing and makes no Dhan call. --rss-cap-mb is enforced each grid point via resource.getrusage (exit 3 over the cap). Any option you do not implement: remove it from the parser rather than leave it inert, and list which you removed.
g) docs/futoi/futoi-1m.service.template: add --clock real to ExecStart.

Tests. tests/test_futoi_1m.py and tests/futoi/fixtures.json are frozen. Put the new guards in a NEW file, tests/test_futoi_1m_live.py, red first. Each guard has a named mutant, a one-line "why it catches" and no network/DB: inject fakes for urllib, subprocess and time.
- live-entry: subprocess `python3 -m services.futoi.cli live --out <tmp>` with MERDIAN_FUTOI_1M_ENABLED unset gives exit 0 and zero adapter construction; with it set to 1 and no DSN plus --db-write gives exit 2. Mutant NO-MAIN.
- live-check-dispatch: `live --check` never calls run_day. Mutant CHECK-RUNS-SESSION.
- live-clock: the sleep targets for X12's edges are exactly :30 of each grid minute, 377 targets, the last 15:40:30, with no drift across 377. Mutants CLOCK-ACCUMULATES and CLOCK-SECOND-00.
- live-dhan: the credential is re-read per call (two calls, two reads, a rotated token seen on the second call); the token is absent from every string the client returns or raises. Mutants TOKEN-CACHED and TOKEN-IN-ERROR.
- live-sink: the DSN is absent from argv; the env carries it; stderr is classified. Mutant DSN-ON-ARGV.
- live-scripmaster: the live path never returns DEFAULT_SCRIPMASTER_ROWS. Mutant FIXTURE-ROWS-LIVE.
- live-rss: over the cap gives exit 3. Mutant RSS-CAP-IGNORED.
- live-no-secrets: grep the adapters' string constants for "token", "password" and "access-token" values (not names); none appear.
If a frozen-file change is unavoidable (e.g. count_today on the fake), write docs/research/futoi/stage1/g2b_frozen_file_change_request.md with the exact diff and why, and STOP for approval.

Rules: no real network, no DB connection, no Dhan call, no reading any .env or credential file in any test. Every python run goes under ( ulimit -v 700000; ... ). Nothing in ~/meridian-engine or ~/meridian-cc. Commit and push only when 17/17 (the old suite) + selftest 22/22 + the new file all pass. Stage by explicit path. Message "FOI3 WIP G2b: live wiring (cli __main__, --check, real clock, Dhan client, psql sink, scripmaster, ledger, rss cap)". Report the sha, both suites' summary lines, and the wall time of each suite.

Also measure, no code change: time each entry in GUARDS individually (a throwaway script under /tmp that imports tests.test_futoi_1m and times each fn, under ulimit). Write docs/research/futoi/stage1/g2_guard_timing.md with per-guard seconds, and the G4 and G7 run-time projection if each mutant runs only its named guard(s). The full suite took 90 s, against a plan estimate of 3-8 s per run.
```

## Lane notes, not for CC

- **The gap.** G1's 17 guards test the session logic against fakes, and none of them builds the
  process the unit actually runs. This is the same class as the tape 2b lesson: a green suite is not
  evidence of a working live path.
- **Plan amendment needed.** §12's guard list and §15's mutant count (143) do not include the G2b
  guards. A short addendum goes into the plan after G2b, before G3.
- **Time.** The full suite takes 90 s wall. If a mutant run costs anything near that, G7 (×5) is not
  feasible overnight, so the per-guard timing decides how G4 and G7 are run.
