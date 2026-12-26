<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-10.md -->
# Tape live 2b day record: Thu 2026-12-10 (ninth live 2b day)

Written Thu 2026-12-10 ~16:45 IST by the advisor (MR-OFL), from the production-box reads and the retail daily report the operator pasted at 16:31 and 16:33 IST; engine answer on the row query added 16:55 IST; row counts by table, hour and index added 17:05 IST; **correction Fri 2026-12-11 ~08:40 IST** (retail box apt log, see Recorder). Production box `ip-172-31-35-90`. Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1` (heartbeat `code_sha`), the old item 7a measure (`wall_s`), timer start. The `9d3b224` suite was started on the same box at 16:19 IST, after the session ended.

## Result: PASS, one open query (what made the writer re-send rows, see below)

- Start 03:20:01 UTC (08:50:01 IST) by timer. Exit 10:15:48 UTC (15:45:48 IST): `Result=success`, `ExecMainStatus=0`, `NRestarts=0`, `inactive (dead)`. Final heartbeat `state` `done`, `write.db_written` `final`, `write.state` `none`, `write.reason` null, `write.skips` 0, `last_cycle` 15:45, `lag_s` 20.018.
- No `KILL` and no `WRITE_LATCH.json` in `/var/lib/tape-live/` (only `WRITE_LATCH.cleared.20261207T105701Z.json` and `write_clear.log` from 2026-12-07).

| Measure | Value (from `live_metrics.csv`, 84 rows) | Bound |
|---|---|---|
| Cycles | 84: 76 `sent`, 8 `none`, 0 `stopped` (cycle times 08:50 to 15:45, read from `T`) | |
| Rows sent (sum of `up_rows_*`) | 76,630 = cycle 70,374 + events 5,256 + wall 700 + label 300 | |
| Missed grid points / late segments / `errors` column / write errors (all seven `werr_*`) | 0 / 0 / 0 / 0 | 0 |
| `cycle_grain_uq_violations` / `up_label_skipped` / `run_grew` | 0 / 0 / 0 | |
| Slowest statement (max of `up_max_stmt_s_*`) | 3.443 s (cycle table) | 5 s |
| Longest upload per table in one cycle (`up_s_*` max) | cycle 5.532 s, events 0.338 s, wall 0.290 s, label 0.299 s | |
| Slowest cycle `wall_s` | 49.005 s (cycle not identified) | lag + `wall_s` 240 s |
| `chain_wait_s` | max 13.377 s; mean 11.52 s (sum 967.895 s over 84); cycles over 60 s: 0 | |
| `rebuilds` | 0 in every cycle | |
| `reemit_rows` | 59,199 over the day, max 7,261 in one cycle; 0 in each of the last 8 cycles (15:10 to 15:45) | |
| Peak RSS | 511.7 MB | 800 MB |
| Heartbeat `errors` | all six counters 0 | |

- `rebuild_s` has a max of 20.725 s (sum 1,284.939 s) although `rebuilds` is 0 in every cycle: the same pattern as 2026-12-09. Seen, not explained here.
- **Item 7a not exercised:** no cycle had a chain wait over 13.377 s, so no stop and nothing for 7a to decide.
- Box after the session (suite running): disk 29,588 MB total, 19,164 used, 10,408 free (65 %); memory 3,836 MB total, 2,286 MB available, 1,241 used.

## Late cycles (15:10 to 15:45)

| Cycle | Write state | Cycle rows | Events | Wall rows | Labels | Re-emitted rows |
|---|---|---|---|---|---|---|
| 15:10 / 15:15 / 15:20 / 15:25 | sent | 209 / 229 / 204 / 197 | 19 / 16 / 19 / 30 | 2 each | 4 each | 0 |
| 15:30 | sent | 225 | 79 | 2 | 4 | 0 |
| 15:35 | sent | 15 | 1 | 0 | 0 | 0 |
| 15:40, 15:45 | none | 0 | 0 | 0 | 0 | 0 |

## Row counts against 2026-12-09 (counts only; read 2026-12-10 ~17:00 IST; SENSEX 10 Dec is a Q1-R sample day, so no values were read)

**Sent rows by table** (sum of `up_rows_*`):

| Table | 2026-12-09 | 2026-12-10 | Difference |
|---|---|---|---|
| cycle | 97,139 | 70,374 | -26,765 |
| events | 6,769 | 5,256 | -1,513 |
| wall | 966 | 700 | -266 |
| label | 300 | 300 | 0 |
| total | 105,174 | 76,630 | -28,544 |

**Rows in the day's output files** (`live/tape_live_*.csv`): cycle 13,950 on both days (NIFTY 6,225, SENSEX 7,725 on both); events 881 on 9 Dec (NIFTY 188, SENSEX 693) and 1,118 on 10 Dec (NIFTY 207, SENSEX 911); wall 150 and 150 (75 per index); label 300 and 300 (150 per index). **The cycle table the day ended with is the same size on both days; what differs is how many rows were sent.**

**Cycle rows sent and re-emitted rows by hour (IST):**

| Hour | Cycle rows sent, 9 Dec | 10 Dec | Re-emitted, 9 Dec | 10 Dec |
|---|---|---|---|---|
| 09 | 1,695 | 1,657 | 0 | 0 |
| 10 | 8,481 | 7,887 | 6,404 | 5,671 |
| 11 | 13,359 | 2,542 | 11,667 | 0 |
| 12 | 17,110 | 9,592 | 15,623 | 7,444 |
| 13 | 13,105 | 7,901 | 11,500 | 5,853 |
| 14 | 21,338 | 39,286 | 20,443 | 40,231 |
| 15 | 22,051 | 1,509 | 22,048 | 0 |
| total | 97,139 | 70,374 | 87,685 | 59,199 |

- Re-emitted rows differ by 28,486 between the two days (87,685 less 59,199), against a gap of 28,544 rows sent: **the gap in rows sent is, to within 58 rows, the gap in re-emitted rows.** Events and wall rows follow the same pattern (their final sizes are 881 and 150 on 9 Dec against sent 6,769 and 966).
- The hour that explains the most is not only 15:35. Hour 15 sent 20,542 fewer cycle rows (22,051 against 1,509) and hour 11 sent 10,817 fewer; hour 14 sent 17,948 more. The 15:35 cycle accounts for at most about 12,700 (engine), the rest is spread across the day, as the engine said.
- `rebuilds` is 0 on both days, so the re-sends are not rebuilds. **What makes the writer re-send, and why it did so every cycle from 10:00 on 9 Dec and in bursts on 10 Dec, is not read here;** the trigger is in the writer (engine lane).
- Engine ruling (relayed 2026-12-10 16:49 IST): the day's expiry status does not explain the gap (it only hides pins on the Board; it changes nothing the tape writer sends). Until the cause is read the day is recorded as "PASS, one open query".
- The 9 Dec reading of the 15:35 cycle as a close-out re-send does not hold as a rule for every day; the engine's finding that the last grid point is 15:30 is unchanged.

## Recorder (retail box, daily report `session/2026-12-10/daily_report_2026-12-10.json`)

- `restarts` empty, `close_at_stop` 1, `watchdog_trips` 0. Feed gaps over 10 s: none in NIFTY or SENSEX; over 60 s: none.
- First recorded day without a `needrestart` restart since the apt timer on the retail box moved to 18:30 IST (2026-12-10 10:28 to 10:31 IST). That is one day. It does not test the `needrestart` override (untested until the Saturday install). Engine ruling 2026-12-10: R10-F condition (3) closed; the Saturday override test stays an install condition.
- Old build `bedced5`: session line `close=15:30 stop=15:40`; stop at 15:40.
- The retail box's `/var/log/unattended-upgrades/unattended-upgrades.log` was last written 2026-12-10 09:26 UTC (14:56 IST), inside the session. **Correction (2026-12-11):** this file first said "not read". It was read afterwards on 2026-12-10, and the write has a download-only shape; the recorder did not restart. This correction rests on that earlier read, not on a re-check.

## Open (carried)

What triggers the writer's re-sends and why they differ between days (engine lane; counts above). Item 7a measure (`9d3b224263fe8ea94a82e179129883615fc302c0`): installed and `CHECK PASS` 2026-12-11 04:00 to 04:12 IST, approved 04:16 IST (`tape_7a_install_record_2026-12-11.md`). The production box's `apt-daily-upgrade.timer` re-armed 2026-12-11 05:39 IST (17:30 UTC, `Persistent=false`). The SENSEX options last-tick read (evidence for the BSE stop row); recorder build (R10-F) in CC; R2 ruling on the read spec; weekly `raw/` prune (next about Mon 2026-12-14); E-4 contract INSERT result; `/tape` page observation; holiday handling for the timer; file-only day records for 2026-11-23, 11-25, 11-26, 11-27; the `needrestart` override test at the Saturday install; the unexplained 26 Nov feed gaps (16.0 s and 26.751 s).
