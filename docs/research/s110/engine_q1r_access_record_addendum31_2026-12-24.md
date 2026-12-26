<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum31_2026-12-24.md -->

# Q1-R access register — addendum 31 (24 Dec 2026)

**Written:** Thu 24 Dec 2026, after the operator's message of 06:19 IST and **before** the reads below (engine lane, S110). Not yet in git.

| Field | Entry |
|---|---|
| Purpose | The operator received a Telegram alert: "Orchestrator FAILED", exit code 1, for the cycle created 09:50:04 UTC (15:20 IST) on Wed 23 Dec, and the daily end-of-day check alert at 06:15 IST on 24 Dec. The engine reads which step failed and whether other cycles failed |
| Index-days | 23 Dec 2026: **SENSEX reserved**; NIFTY free |
| Reads | (1) `script_execution_log`, 23 Dec: script name, symbol, start time, duration, exit code and exit reason for runs that did not end cleanly; counts by script. (2) `logs/eod_health_check.log` on the production box: the VERDICT, [WARN] and [FAIL] lines of the run of 24 Dec |
| What may be returned | Script and check names, symbols, times, durations, exit codes, exit reasons, verdicts and row counts. No price, level, strike, open interest, greek or volatility. `error_message` is selected only with every digit replaced by `#` |
| Who runs them | The operator; pasted to the engine |
| When | Before 08:30 IST on 24 Dec |

## Result of the first reads (pasted 06:44 IST) and two further reads (entered before they run)

Six cycles on 23 Dec ended DATA_ERROR: 14:25, 14:35, 14:50, 15:20, 15:25 and 15:35 IST. In each, only `write_gex_cycle_history_local.py` failed, for both indices; the runner failed because of it. Message (digits masked): `build_row failed ... 'value out of range: underflow'`. The end-of-day check of 24 Dec: one FAIL and one WARN from its own queries returning HTTP 500, and the usual futures-count WARN. Nothing returned carried a market value.

| Further read | What | Days touched |
|---|---|---|
| 3 | The same messages on 23 Dec, characters 100 to 400, every digit replaced by `#` | SENSEX 23 Dec reserved |
| 4 | Count of DATA_ERROR runs of `write_gex_cycle_history_local.py` by trade date and symbol, 1 to 23 Dec | All reserved days of December for both indices; counts only |
