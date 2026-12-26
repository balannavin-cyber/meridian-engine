<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_2b_gate_and_first_live_day_record_2026-11-30.md -->
# Tape stage 2b: Saturday calibration and gate (2026-11-28) and first live 2b day (Mon 2026-11-30)

Written Mon 2026-11-30 ~16:35 IST by the advisor (MR-OFL). Every figure was pasted by the operator from the production box (`ip-172-31-35-90`, t3.medium since 2026-11-28, 3,836 MB) or the engine SQL editor (`kilmcowcikwdhvdxwofi`). Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`. Where I did not see a result, the line says so.

## 1. Result

**PASS on all three runs.** No ruled bound was loosened. The 2b unit is installed and wrote live rows on 2026-11-30 from 09:20 to the final cycle with 0 write errors, 0 skips, 0 missed grid points and no stop or latch.

## 2. Saturday 2026-11-28: calibration (N = 500) and gate (N = 2000)

Both: 2026-11-06 re-dated to 2026-11-28, sim clock, detached `systemd-run`, `MemoryMax=900M`, `CPUQuota=100%`, `Nice=10`, `--rss-cap-mb 800`.

| Measure | Calibration, N = 500 | Gate, N = 2000 | Bound |
|---|---|---|---|
| Unit, start (IST) | `tape-live-cal-20261128`, 07:39 | `tape-live-gate-20261128`, 08:50 | |
| Exit, cycles | 0, 84 | 0, 84 | |
| Missed / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 |
| Slowest statement | 2.220 s (15:30) | 3.288 s (15:30) | 5 s |
| Largest write (14:15, 12,131 rows, 4 tables) | 10.967 s | 6.773 s | 30 s; 20.4 s (R8-L) |
| Slowest cycle `wall_s` (14:35, rebuild) | 162.130 s | 169.941 s | lag + `wall_s` 240 s |
| Peak RSS | 569.4 MB | 569.2 MB | 800 MB |

- **N:** worst `s_per_row` in `pg_stat_statements` was 0.00061 s (a 4-row `tape_live_label` statement, 2.4 ms). floor(2.5 / 0.00061) = 4,098, clamped to **2000**. 500-row cycle statements: max 69.5 ms server time. The 1.1 to 3.3 s per statement in the metrics is mostly fixed client cost per statement, not row volume.
- **240 s:** with the heartbeat's 20 s lag the gate's worst cycle is about 190 s. Per-cycle lag was not read; a sim clock may not show live lag.
- **Cleanup:** 0 rows before; cleaned after the calibration (~08:50) and after the gate (10:26), each followed by a count returning no rows. The SQL was an advisor-written equivalent with the same guards (weekday, connected `tape_w`, other days unchanged), **not the engine pack v2 text**, which is not in PK.
- **Not reconciled:** 12,131 rows at 14:15 against the plan's 11,893. How 20.4 s was derived was not confirmed before the run.

## 3. Monday 2026-11-30: first live 2b day (R8-D, R8-I; overrun stop 300 s per Q-op-16)

**Install (06:45 to 06:52 IST).** 2b unit built from the installed 2a unit by `sed`: code path to `d1f9ba2`, `EnvironmentFile=/etc/tape-live/tape-w.env` added, `MemoryMax=900M`, `--db-write --db-batch-rows 2000 --rss-cap-mb 800`, header and `Description` reworded. Every other line unchanged (it already had `MemorySwapMax=0`, `Nice=10`, `CPUQuota=100%`, `Restart=on-failure`). 2a unit kept as `/etc/tape-live/tape-live.service.2a-56bf055`. Read back: `MemoryMax=943718400`, both env files, timer `disabled`. `cli live --check ... --db-write`: `CHECK PASS (environment, code sha, database role)`, 4.987 s. Pre-check: no KILL or latch files; 2,734 MB available; 0 rows for 28 to 30 Nov. **The unit was not taken from the repo template** (`docs/tape/L2_live_runner_2b.service.template`); compare the two when the install note is fixed.

**Run.** Manual start 09:19:04 IST. Ended itself 15:45:50 IST: `Result=success`, exit 0, `NRestarts=0`, 30 min 5.106 s CPU.

| Measure | Value | Bound |
|---|---|---|
| Cycles | 79 (09:15 to 15:45): 76 `sent`, 3 `none` | |
| Rows sent, all four tables | 128,433 | |
| Missed grid points / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 |
| Stop, sentinel, latch | none | |
| Slowest statement | 3.567 s (14:40) | 5 s |
| Largest write | 12,958 rows at 14:30 in 8.757 s | 30 s |
| Slowest cycle `wall_s` | 153.451 s at 13:20 (5,516 rows; upload 5.4 s) | |
| Peak RSS | 551.4 MB | 800 MB |
| Steady cycle | 23 to 52 s wall; lag 20 s at each of four reads | |

- **Cycles over 240 s (lag + `wall_s`): 1, a start artefact.** The 09:15 cycle ran at 09:19 (lag 249.5 s + 10.0 s = 259.5 s) because of the 09:19 start; it wrote nothing. Under the 300 s stop. I read lag only from four heartbeats, not per cycle.
- **13:20:** about 173 s with a 20 s lag. Cause not read (a rebuild is likely); to confirm from `rebuild_s` / `epoch_log`.
- **Database at 09:29:** cycle NIFTY 166, SENSEX 206; wall 2 + 2; label 4 + 4; events 0.

## 4. Open after today

1. E-4 contract INSERTs: instruction given to the operator for the engine stream at 09:30; I have not seen the result.
2. `/tape` page with today's live rows: not yet observed. Newest-epoch filter still owed (task R7).
3. Cause of the 13:20 cycle; per-cycle lag; the 12,131 vs 11,893 row count; the 20.4 s derivation.
4. Install note: 2b install and check steps, section 11 latch line, and the unit-versus-template comparison. `ddl.py:81` comment.
5. S108-J clause 2 measurement: today had the tape writer on; the gamma V2 hook was not confirmed on. Not a full measurement.
6. The timer stays disabled; each day is a manual start until the operator rules otherwise. The installed unit now writes on every start.
7. Records still owed: file-only days 2026-11-23, 11-25, 11-26, 11-27.
