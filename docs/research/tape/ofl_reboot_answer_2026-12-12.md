<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_reboot_answer_2026-12-12.md -->
# OFL to Engine: the recorder at the retail-box reboot, Sat 2026-12-12

~12:20 IST. Answers section 4 of `claude/engine_retail_box_reboot_record_2026-12-12.md`. Basis: the operator's read-only box checks at ~12:10 IST, and a read-only code read by CC of the installed build `f6c3b7e` (git show / git grep; nothing run or written). Nothing on the box was cleared, restarted or deleted.

## Box state (12:10 IST)

- `tape-runner.service`: `ActiveState=failed`, `Result=exit-code`, `ExecMainStatus=78`, `NRestarts=0`. Journal for this boot: started 06:20:54 UTC; `TAPE SESSION kind=regular … stop=15:55 expiring_end=15:30`; `TAPE START pid=1207 day=2026-12-12`; `TAPE TOKEN_FAIL TokenException`; heartbeat `TOKEN_FAIL`, `connected false`, `spool_bytes 0`, `upload_queue 0`; exit 78.
- `current -> /var/lib/tape/app/f6c3b7ef182c` (R10-F, as installed 06:30 IST). `/etc/needrestart/conf.d/50-tape-runner.conf` in place, unchanged. `tape-runner.timer` next Mon 2026-12-14 03:20 UTC (08:50 IST).
- Files under `/var/lib/tape` changed since boot (rehearsal and venv excluded): `state/2026-12-12.json` (1,116 bytes, new), `heartbeat.json` (413 bytes, overwritten), and the two directory entries. Nothing in `spool/` or `manifest/`.

## 1. Did the failed run leave anything for 2026-12-12?

**On disk: one file, `state/2026-12-12.json`** (`last_state=TOKEN_FAIL`, recorder.py:182-187), plus `heartbeat.json` showing `TOKEN_FAIL`. Before the token check the recorder creates `spool/`, `state/`, `manifest/` if absent (recorder.py:82-83), re-queues leftover spool files (:128-129), starts the uploader (:132-135); the first `step()` fails `profile()`, writes heartbeat and state, returns 78 (:228-235). No segment file is opened before the first record (segments.py:177-181).

**In the bucket: nothing for 2026-12-12.** `CLOSED`, the daily report and `MANIFEST.sha256` are written only in `_closed_check` and `_stop` (recorder.py:591-595, :814-828), and neither ran. The only possible S3 activity was re-shipping leftover spool files from earlier days in the ~1 s before exit; the box shows no spool or manifest file touched since boot, so none happened.

**Monday and the prune: not affected.** Monday reads `state/2026-12-14.json`, a different file. The weekly prune is of `raw/` on the production box, not this box.

**One edge, today only:** if the recorder is started again **on 12 Dec at or after 15:55** (another reboot this evening), `_stop` finds the day's state file without `report_written` and **writes and uploads a daily report for 2026-12-12** (recorder.py:808 and the late-start branch). Harmless but a stray weekend object. After midnight the file is no longer read. Advisor's view: leave the file as is; nothing in this lane deletes recorder state.

## 2. Does the failed state affect Monday 08:50?

**No.** The service has `Restart=on-failure`, `RestartSec=10`, `RestartPreventExitStatus=78 75` (so the 78 was not retried) and **no `StartLimit*`, no `Condition*`, no `SuccessExitStatus`**. Nothing reads the unit's state: `install.sh` calls only `daemon-reload` (:90), `enable --now tape-runner.timer` (:92) and `list-timers` (:100); `rollback.sh` and the Python code never call `is-failed`, `reset-failed` or `is-active`. A failed service does not block its timer, and a new start clears the failed result (standard systemd behaviour; not in the repo). `Persistent=true` adds no catch-up: Friday's 08:50 trigger already fired.

**Clearing:** not needed for Monday. The only reason to clear it is a morning check that alerts on `failed`; if any engine or retail check reads the unit's state before 08:50, the operator runs `sudo systemctl reset-failed tape-runner` on Sunday (non-destructive; it clears the status only). Otherwise leave it as found.

## 3. What would this boot have done with a valid token?

**The recorder has no weekday or holiday gate.** The only calendar it reads is `special_sessions.json`; any date not listed gets the regular window, weekends included (session.py:98-101; recorder.py:65-66). The decision is by clock, then by the closed-day check (recorder.py:221-235):

| Start time (any calendar day) | What it does |
|---|---|
| Before 08:50 | `_early_exit`: re-ships leftover spool, exits 0, no Kite call (:410-419) |
| 08:50 to 15:55 (Saturday 11:50 is this case) | `profile()`, resolve, **connect (takes one Kite websocket)**, wait until connected 60 s (`_feed_settled`, :540-545; `CLOSED_CHECK_SETTLE_S = 60`), then the closed-day check (:263-267). **CLOSED** needs index and future witnesses for every symbol, all stale, plus a stale REST quote (:559-580): uploads `session/<day>/CLOSED`, then `_stop` uploads `daily_report_<day>.json` and `MANIFEST.sha256` under the weekend date, exits 0. **UNKNOWN** (a missing witness, a quote failure, an incomplete quote): `CLOSED_CHECK_UNKNOWN -- recording continues (absence is not a verdict)` (:599-602): opens the options window and **records until 15:55**, holding the websocket, then writes the daily report |
| At or after 15:55 (e.g. an evening reboot on a trading day) | `_stop` before any Kite call; a fresh start writes no report, drains the spool, exits 0 (:808) |

So a Saturday 11:50 boot with a valid token ends either with `CLOSED` plus a report in the bucket, or, **if Kite sends no weekend snapshot packets, with an empty afternoon recorded to 15:55 on one Kite session**. `T0_install.md:82` allows "a handful of snapshot packets … or none", so the second case is possible.

**Suite:** weekday test day only (`DAY = "2026-11-02"  # a Monday`, test_tape_t0.py:34). `g_closed_day` cell A (08:50 start, stale snapshots and quote → CLOSED), cells B-D (stalled, index-only, no-packet → UNKNOWN, keep recording), **cell E (start after 09:20, judged after 60 s connected → CLOSED)**, cell F (restart on a trading day); `g_boot_start` (boot 11:00 records from there; boot 16:00 re-ships only; boot 03:00 early exit). **Not covered: a late start on a closed day where no witnesses arrive**, the record-all-afternoon case.

## 4. Is `OnBootSec=60` with `Persistent=true` intended, and what stops it outside a session?

**Intended**, for recovery from a mid-session reboot: the timer's own comment ("a reboot mid-session would otherwise leave the day unrecorded: the calendar trigger has already fired", tape-runner.timer:1-2); `T0_plan.md:245` ("box reboot mid-session | timer OnBootSec=60 starts the unit 60 s after boot; it records from then"); `T0_plan.md:102`, `:398`; `T0_1_plan.md:84`. A weekend daytime start is addressed only for the install case (`T0_install.md:56-57`: it connects, waits 60 s, writes `session/<date>/CLOSED`, exits 0).

**What stops it outside a session, by design:** the clock (before 08:50 → early exit; at or after 15:55 → stop) and the closed-day verdict. **The token is not a designed gate. Today it stopped the start only because Friday's token was stale: a guard by accident.**

**The gap:** the closed-day check is the only guard for a daytime start on a weekend or holiday, and by the D-4 rule ("absence is not a verdict") a check with no witnesses keeps recording. With a valid token, a weekend or holiday daytime reboot can take a Kite session and record an empty afternoon. Low harm on a weekend (no other feed running, no data written beyond the empty day and its report), but it is not intended behaviour.

**Proposal, not keep-alive (the engine decides; no code change without its word):** a calendar gate at start, for example: on a weekday not listed in a trading calendar, or on Saturday/Sunday not listed in `special_sessions.json`, exit 0 before any Kite call, like `_early_exit`. That adds a rule (an exchange calendar the recorder does not have today), so it is a proposal. A narrower alternative that changes no rule: none found; D-4 is ruled.

## 5. OFL post-reboot checks

| Check | Result |
|---|---|
| App path | `current -> /var/lib/tape/app/f6c3b7ef182c`: PASS |
| Units | timer enabled, next Mon 14 Dec 03:20 UTC (08:50 IST); service failed 78, no restarts, not blocking: PASS |
| `needrestart` override | `50-tape-runner.conf` present, `$nrconf{override_rc}{qr(^tape-runner)} = 0;`: PASS |
| Session profile at boot | `close=15:45 stop=15:55 expiring_end=15:30`: the R10-F build is the one that started: PASS |
| Leftovers | `state/2026-12-12.json`, `heartbeat.json` only; nothing to the bucket |

The reboot also settles part of R10-F condition 8: a boot start of `tape-runner` happened (by the timer, not by `needrestart`); the override question for a boot catch-up stays as recorded in `tape_saturday_record_2026-12-12.md`.
