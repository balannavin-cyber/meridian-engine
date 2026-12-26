<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-11.md -->
# Tape live day record, Fri 2026-12-11 (tenth live 2b day; first on pin 9d3b224)

Written by the advisor (MR-OFL11); opened ~05:46 IST, corrected ~07:20 IST, session result ~16:00 IST from the operator's pastes of 15:57 IST (production box `ssm-user@ip-172-31-35-90`, retail box `ubuntu@ip-172-31-30-166`).

## Result: PASS

## Before the open
- **Pin:** `9d3b224263fe8ea94a82e179129883615fc302c0` (item 7a, R10-D) installed 04:00 to 04:12 IST, `CHECK PASS` (`tape_7a_install_record_2026-12-11.md`). **Operator approval: "approved" at 04:16 IST** (engine record `claude/rulings_s110_2026-12-11.md`), restated in the MR-OFL11 chat at ~05:45 IST. (This file first gave ~05:45 IST as the approval time; the advisor had not read the engine's rulings file before asking.)
- **`apt-daily-upgrade.timer` on this box re-armed** 2026-12-11 00:09:42 UTC (05:39 IST) by the operator: drop-in `/etc/systemd/system/apt-daily-upgrade.timer.d/override.conf` with `OnCalendar=` (reset), `OnCalendar=*-*-* 17:30`, `RandomizedDelaySec=30m`, `Persistent=false`; read-back NEXT Fri 17:45:13 UTC (23:15 IST). No upgrade could land during the session.
- Engine's morning checks (its record): tape 08:52 and first cycle 09:25 passed. The advisor's own 09:25 read was not pasted; the end-of-day read below covers the day.
- Retail box: Kite token written 08:16 IST (owner `tape`, mode 600, 54 bytes), `PROFILE OK` as `tape`.

## Production box (tape live runner)
- Unit `tape-live.service`: `Result=success`, `ExecMainStatus=0`, `NRestarts=0`, `ActiveState=inactive`, exit 10:15:51 UTC (15:45:51 IST).
- Heartbeat: **`code_sha` `9d3b224263fe8ea94a82e179129883615fc302c0`** (the new pin ran), `state` `done`, `last_cycle` 15:45, `lag_s` 20.008, `write` `{db_written: final, state: none, skips: 0, reason: null}`, all six `errors` counters 0.
- `live_metrics.csv`: 84 cycles. Rows sent: cycle 27,819, events 1,688, wall 272, label 300 (total 30,079). Write errors (sum of all `werr_*`): 0.
- **`chain_wait_s` max 34.481 s; cycles over 60 s: 0. Item 7a was not exercised** (no cycle for it to judge); 7a on a real over-60 s cycle remains untested. `wall_s` max 57.571 s.
- **Latch and kill files:** the first listing (`ls /var/lib/tape-live/`, no `sudo`) was refused with `Permission denied`, so its fallback line was not evidence. Repeated with `sudo` (15:57 IST): the only match is `WRITE_LATCH.cleared.20261207T105701Z.json` (the cleared latch of 2026-12-07, R10-E); no `WRITE_LATCH.json`, no `KILL`. PASS.

## Retail box (recorder, old build `bedced5`)
- `tape-runner.service`: `Result=success`, `NRestarts=0`, `inactive`.
- `TAPE SESSION kind=regular open=09:15 close=15:30 start=08:50 closed_check=09:20 stop=15:40` at 03:20:05 UTC (08:50:05 IST); `TAPE STOP state=DONE` at 10:10:05 UTC (15:40:05 IST); no `FATAL`.
- Daily report (restarts, gaps): not read today.

## Open
- Retail lane installs KED on the retail box 16:15 to ~17:30 IST today (no apt, no `tape-runner` action; `claude/ofl/ofl_to_retail_ked_2026-12-11.md`). The OFL retail-box suite and rehearsal follow after its report.
- First fire of the production box's apt timer tonight about 23:15 IST; Saturday: apt log read, `needrestart` list, one `--check` re-run.
