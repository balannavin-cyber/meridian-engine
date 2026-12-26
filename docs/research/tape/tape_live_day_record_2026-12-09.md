<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-09.md -->
# Tape live 2b day record: Wed 2026-12-09 (eighth live 2b day)

Written Thu 2026-12-10 ~06:40 IST by the advisor (MR-OFL), from the box read the operator pasted at 06:37 IST (the read was not done on the day itself); recorder section added 08:45 IST from the retail box journal and updated 10:55 IST with the restart cause (log lines) and the daily-report read for the earlier restart days. Production box `ip-172-31-35-90`. Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1` (heartbeat `code_sha`), the old item 7a measure (`wall_s`), unit as installed 2026-11-30, timer start.

## Result: PASS

- Start 03:20:01 UTC (08:50:01 IST) by timer. Exit 10:15:51 UTC (15:45:51 IST): `Result=success`, `ExecMainStatus=0`, `NRestarts=0`. Final heartbeat `state` `done`, `write.db_written` `final`, `write.state` `none`, `write.reason` null, `write.skips` 0.
- No `KILL`, no `WRITE_LATCH.json` in `/var/lib/tape-live/` (only the cleared copy from 2026-12-07 and `write_clear.log`). Journal at warning level and above, 03:00 to 11:00 UTC: no entries.

| Measure | Value (from `live_metrics.csv`, 84 rows) | Bound |
|---|---|---|
| Cycles | 84: 76 `sent`, 8 `none`, 0 `stopped` | |
| Rows sent (sum of `up_rows_*`) | 105,174 = cycle 97,139 + events 6,769 + wall 966 + label 300 | |
| Missed grid points / write errors (all `werr_*`) / errors / skips | 0 / 0 / 0 / 0 | 0 |
| `cycle_grain_uq_violations` / `up_label_skipped` | 0 / 0 | |
| Slowest statement (max of `up_max_stmt_s_*`) | 3.439 s (cycle table) | 5 s |
| Longest upload per table in one cycle (`up_s_*` max) | cycle 5.688 s (7,509 rows max), events 0.348 s, wall 0.295 s, label 0.295 s | |
| Slowest cycle `wall_s` | 58.333 s (cycle not identified) | lag + `wall_s` 240 s |
| `chain_wait_s` | max 18.05 s; mean 11.6 s (sum 974.796 s over 84); cycles over 60 s: 0 | |
| `rebuilds` | 0 | |
| Peak RSS | 515.1 MB | 800 MB |
| Heartbeat `errors` | all six counters 0; `lag_s` 20.004; `last_cycle` 15:45 | |

- Not like-for-like with the 2026-12-08 table: that record's "largest write" (12,516 rows in 7.969 s) is not in the pasted summary. Only per-table maxima are listed here.
- `rebuild_s` has a max of 29.502 s (sum 1,362.6 s) although `rebuilds` is 0 in every cycle. Seen, not explained here; likely a different measure than a full rebuild. Not read further.
- Item 7a was not exercised as a stop: no cycle had a chain wait over 18.05 s. The 2026-12-07 exposure (a 99 s chain wait on a drop bump cycle) did not recur on the old code.
- Eight live days to 2026-12-09: seven with no stop; one stop (2026-12-07).
- Box after the day: disk 29,588 MB total, 18,303 used, 11,269 free (62 %); memory 3,836 MB total, 2,443 MB available. `raw/` is on the box for 2026-12-03, 12-04, 12-07, 12-08 and 12-09.

## Late cycles (15:20 to 15:45) and session limits (read 2026-12-10 08:39 IST)

| Cycle | Write state | Cycle rows | Events | Wall rows | Labels | Re-emitted rows |
|---|---|---|---|---|---|---|
| 15:20 / 15:25 / 15:30 | sent | 204 / 239 / 212 | 18 / 31 / 40 | 2 each | 4 each | 0 |
| 15:35 | sent | 6,233 | 189 | 75 | 0 | 6,478 |
| 15:40, 15:45 | none | 0 | 0 | 0 | 0 | 0 |

- The 15:35 cycle writes no new label (the label grid is 09:20 to 15:30, 75 marks per wall). It carries a large re-send (6,478 rows re-emitted); reading it as a close-out re-send of rows up to 15:30 is an inference that fits the engine's finding that the last grid point is 15:30. The 15:40 and 15:45 cycles write nothing.
- Recorder session line (retail box journal): `kind=regular open=09:15 close=15:30 start=08:50 closed_check=09:20 stop=15:40`. The recorder stopped itself at 15:40:05 IST (`TAPE STOP state=DONE`, 10:10:05 UTC). Ticks after 15:40 are not recorded, and options close at 15:45 on non-expiry days from 7 Dec. Nothing emits 15:35 to 15:45 on either side. Answer sent to the engine on 2026-12-10; a change needs a recorder change, a writer grid and label change with a new `rule_version`, the full gate suite and an operator ruling (and a check against pre-registration v0.4). The recorder change is ruled (R10-F); the writer grid is not (R10-G).

## Recorder: two restarts at 11:43 and 11:44 IST (retail box; cause read 2026-12-10)

- 06:13:05 UTC (11:43:05 IST): `TAPE SIGTERM` after systemd `Stopping`; the recorder closed segments and disconnected at 11:43:06, systemd restarted it at 11:43:12 and it was `CONNECTED` (188 tokens) at 11:43:25. A second SIGTERM at 06:14:17/18 UTC (11:44:17 IST), disconnect at 11:44:18, restart, `CONNECTED` at 11:44:26.
- **Exit status: clean, not a crash.** Both stops end `tape-runner.service: Deactivated successfully` after `TAPE STOP state=STOPPED uploads_left=0`. No signal-kill or non-zero exit line, no `Main process exited` line, `NRestarts=0` (a restart command is not an automatic restart, so the counter does not move). The daily report records both (`restarts`, each with `prev_state` STOPPED).
- **Memory limit not hit.** Unit `MemoryMax=419430400` (400 MiB), `MemorySwapMax` infinity. Peaks reported at the stops: 143.5M (first run, 8.1M swap peak, 5 min 21.688 s CPU) and 118.3M (second run, 0B swap), about 36 % and 30 % of the limit. Kernel log 06:00 to 06:20 UTC: no `oom`, `out of memory`, `killed process` or `memory cgroup` line (grep exit 1).
- **Cause, with log lines (read 2026-12-10 10:46 IST): `needrestart` restarting services during the daily `unattended-upgrade`.** `/var/log/unattended-upgrades/unattended-upgrades-dpkg.log` (retail box) holds `needrestart`'s output. Line 698, a `Restarting services...` list that includes `tape-runner.service`, sits after `Log started: 2026-12-09  06:12:51` (line 668, the libc6 upgrade, 06:12:52 to 06:12:59) and before `Log started: 06:13:17` (line 719). Line 808, a list that includes `tape-runner.service` (with `gateway-dhan`, `gateway-kite`, `polkit`, the SSM agent), sits after `Log started: 06:14:11` (line 800, the libexpat1 upgrade at 06:14:12) and before `Log started: 06:14:28` (line 828). The lines carry no timestamp of their own: the time comes from the surrounding `Log started` markers. The recorder stopped at 06:13:05 and 06:14:17 UTC, and the SSM agent was terminated seven times in the same window. `term.log` has nothing (grep exit 1); the journal has no `needrestart` line.
- **The first list also restarted** `acpid`, `chrony`, `containerd`, `cron`, `fwupd`, `gateway-dhan`, `gateway-kite`, `irqbalance`, `multipathd`, `nginx`, `packagekit`, `polkit`, `retail-web`, `rsyslog`, the SSM agent, `ssh` and the `systemd-*` services: the retail lane's services were restarted mid-session too.
- **Not the first time (log read 10:46 IST, daily reports read 10:50 IST).** `tape-runner.service` is in `needrestart` restart lists for six runs: `Log started` 2026-11-26 06:28:03 UTC, 2026-12-02 06:16:23 and 06:17:06, 2026-12-03 06:37:38, and the two of 2026-12-09. The `.gz` logs back to 28 Oct hold no other hit. The daily reports confirm each (top-level `restarts` list, every `prev_state` `STOPPED`): 26 Nov one restart, process start 11:58:13 IST; 2 Dec two, 11:46:38 and 11:47:14; 3 Dec one, 12:07:50; 9 Dec two, 11:43:17 and 11:44:23. `watchdog_trips` 0 on all four days; `close_at_stop` 2, 3, 2 and 3 (one more than the restarts). **Feed gaps over 60 s: none on any of the four days.** Gaps over 10 s: none on 2 and 3 Dec; 9 Dec one, 20.434 s (11:43:05 to 11:43:25 IST) in both symbols; 26 Nov two in both symbols, 16.0 s (12:24:45 to 12:25:01) and 26.751 s (12:37:53 to 12:38:20), neither near the 11:58 restart, cause not read. So the restarts of 26 Nov, 2 Dec and 3 Dec left gaps of 10 s or less (the report lists only gaps over 10 s), and none of the six restarts breached gate G2's 60 s bound.
- **Fix in place (operator, 2026-12-10 10:28 to 10:31 IST):** `apt-daily-upgrade.timer` on the retail box moved to 13:00 UTC (18:30 IST), read back `NEXT Thu 2026-12-10 13:00:00 UTC`; the change fired one catch-up run at 04:58 UTC that took 3 s and upgraded nothing, the recorder did not restart. A `needrestart` override for `tape-runner` is in place and untested (to be tested at the Saturday install, outside recording hours).
- **Recorded gaps: about 19 s (11:43:06 to 11:43:25) and about 8 s (11:44:18 to 11:44:26), about 27 s in total.** (My first estimate of about 70 s was wrong: it ran from the first STOP to the second START and included a period of recording.) `packets_last_min` at 11:44:00 was 3,698 / 4,278 against about 5,600 / 6,400 in the minutes before.
- Live runner: 0 missed grid points, 0 late segments, 0 errors for the day, so the gaps did not cost a grid point. Traded quantity is derived from the change in cumulative volume between snapshots (designer brief), so volume in a gap is likely to appear in the next snapshot after the reconnect, with coarser timing and less precise aggressor side for those two minutes. Inference, not measured.

## Open (carried)

Install of the item 7a measure (`9d3b224263fe8ea94a82e179129883615fc302c0`): suite not started in the 2026-12-09 evening window; new window 16:30 IST 2026-12-10 to 07:45 IST 2026-12-11; R2 ruling on the read spec; weekly `raw/` prune under R10-C (next due about Mon 2026-12-14); E-4 contract INSERT result; `/tape` page observation with live rows; holiday handling for the timer; file-only day records for 2026-11-23, 11-25, 11-26, 11-27; the session limit (ruled R10-F, build in progress); the `needrestart` override test at the Saturday install; the unexplained 26 Nov feed gaps (16.0 s and 26.751 s).
