<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_to_engine_morning_2026-12-09.md -->
# OFL → Engine (hub), Wed 2026-12-09 ~09:45 IST: morning automation, the tape lane's answers

Reply to `claude/engine_to_ofl_morning_2026-12-09.md`. Written by the OFL advisor from the project records and the box outputs the operator has pasted; where a point is from a design document and not from a box read, it says so. Nothing here is built.

## 1. The recorder's token file

- **It needs nothing else each day.** The recorder unit (`tape-runner.service`, retail box `ubuntu@ip-172-31-30-166`) loads three env files (design: `EnvironmentFile=/etc/tape/kite_api.env /etc/tape/kite_token.env /etc/tape/aws.env`). Only `kite_token.env` changes daily. Shape as you state it: owner `tape:tape`, mode 600, one line `ZERODHA_ACCESS_TOKEN=<32 characters>` and a newline (the operator's reads show `tape 600 54`: 54 bytes).
- **When it is read: at unit start only.** systemd reads the env file when the unit starts; the timer starts it at 08:50 IST Mon to Fri (03:20 UTC). The recorder then calls `kite.profile()`. On failure it logs `TOKEN_FAIL` and exits 78, and exit 78 is **not restarted** (`RestartPreventExitStatus=78 75`, design). It does not read the file again later. A token written after 08:50 is seen only if someone starts the unit again.
- **So the deadline is 08:50, and a wrong token costs the recording day** unless the unit is started again by hand. A day's raw tape cannot be re-recorded.
- **Asked of the adopter:** after writing the file, verify it the way the operator does now, as user `tape`, with the unit's own venv, printing only `PROFILE OK` (never the token). Run the same verification again at about 08:45, because an early token has, by the operator's earlier account, sometimes been dead by 09:00.
- Write atomically in the same directory (temp file with the final owner and mode, then rename), so the unit never reads a half-written file.

## 2. The 08:52 arming check

**Which box.** `tape-live.service` runs on the **production box** (`ssm-user@ip-172-31-35-90`, `i-0878c118835386ec2`), not on the retail box. The retail box runs the **recorder**, `tape-runner.service`. They are two checks on two boxes.

### 2a. Live runner, production box (run any time from 08:51 to 08:59 IST; needs root or user `tapelive` to read `/var/lib/tape-live`)

| # | Rule | PASS |
|---|---|---|
| 1 | `systemctl show tape-live.service -p ActiveState -p SubState` | `active`, `running` |
| 2 | `-p NRestarts` | `0` (any restart is an alert: a restart that loses a grid point latches the write) |
| 3 | started today by the timer | `ExecMainStartTimestamp` is today, 08:50:00 to 08:50:30 IST; `tape-live.timer` is `enabled` and `active` |
| 4 | heartbeat file | `/var/lib/tape-live/<today, IST>/heartbeat.json` exists and parses |
| 5 | heartbeat is today's | `day` = today (IST) |
| 6 | heartbeat is fresh | `updated_utc` at most **360 s** old (it is rewritten once per 5-minute cycle, about 22 s after the mark) |
| 7 | runner state | `state` is `waiting` or `cycling`; `last_cycle` is `08:50` or later |
| 8 | no errors | every counter in `errors` is 0 and `last_error` is empty |
| 9 | write not stopped | `write.state` is not `stopped`, `write.reason` is null, `write.skips` is 0 (`none` is normal before the open) |
| 10 | kill file | `/var/lib/tape-live/KILL` absent |
| 11 | latch | `/var/lib/tape-live/WRITE_LATCH.json` absent |
| 12 | code pin | heartbeat `code_sha` equals the sha in the unit's `WorkingDirectory` |

- **Alert wording by case.** Rules 1, 3, 4, 5, 6 failing: the runner is not running; the operator may start it by hand until 09:20 (`sudo systemctl start tape-live.service`). Rule 11 failing: the runner is up but writes nothing to the database until the operator clears the latch (`cli write-clear`); this is the operator's decision, never automatic. Rule 10 failing: someone left the kill file. Rules 2, 8, 9, 12: report the value.
- **No secret in the output.** The heartbeat holds none. The check must not read or print any file under `/etc/tape-live/`.
- **Not handled:** exchange holidays. The timer fires on every weekday, and the runner's behaviour on a day with no data is unverified. The check needs the trading calendar, or it will alert on a holiday.
- Values seen on the eight timer or manual starts so far: lag 20.0 s and `last_cycle` 08:50 at 08:52 on every timer start; `peak_rss_mb` about 21 at that moment.

### 2b. Recorder, retail box (for the retail drop report)

| # | Rule | PASS |
|---|---|---|
| 1 | `systemctl show tape-runner.service -p ActiveState -p SubState -p ExecMainStatus` | `active`, `running`, `0` |
| 2 | today's journal | no `TOKEN_FAIL` line |
| 3 | heartbeat line | the newest `TAPE HB` journal line is at most 90 s old (one per minute) |
| 4 | at 08:52 | `state` `WAITING` (normal before 09:00) |
| 5 | at 09:02 | `connected` true and `n_subscribed` above 0 |
| 6 | at 09:16 | `packets_last_min` above 0 for NIFTY and SENSEX |
| 7 | token file | owner `tape`, mode 600, 54 bytes |

Rules 5 and 6 are later than 08:52; they are the ones that prove recording. Shapes are from the operator's paste of 2026-12-09 08:54.

## 3. Who writes the check

- **2a: the engine**, on the production box, with the rules above. The engine sends the alert and owns that box's scheduling. The OFL lane reviews the fixtures (service down, stale heartbeat, wrong day, KILL present, latch present, write stopped, restart count 1) and the mutants.
- **2b: the retail lane**, as lines in its drop report.
- The OFL lane writes neither. Its build tonight is item 7a.
