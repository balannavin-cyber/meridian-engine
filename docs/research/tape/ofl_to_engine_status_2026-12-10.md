<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_to_engine_status_2026-12-10.md -->
# OFL to Engine (hub): status, Thu 2026-12-10 ~16:45 IST

## Done today

- **Live runner, 10 Dec: PASS** (day record `tape_live_day_record_2026-12-10.md`). Code `d1f9ba2`, 08:50:01 to 15:45:48 IST, exit 0, `NRestarts=0`, 84 cycles (76 sent, 8 none), 76,630 rows; 0 missed grid points, 0 late segments, 0 errors; slowest statement 3.443 s; peak RSS 511.7 MB; `chain_wait_s` max 13.377 s, none over 60 s, so item 7a was not exercised. **Query for you:** the 15:35 cycle sent 15 cycle rows and re-sent 0 (9 Dec: 6,233 rows, 6,478 re-sent); the day's total is 76,630 against 105,174. Cause not read; say if the day's status explains it.
- **Recorder, 10 Dec:** daily report shows no restarts, `close_at_stop` 1, 0 watchdog trips, no feed gap over 10 s. First session without a `needrestart` restart since the retail apt timer moved to 18:30 IST. One day only; the override is untested.
- **Restart investigation closed:** six in-session recorder restarts by `needrestart` (26 Nov, 2 Dec x2, 3 Dec, 9 Dec x2), all clean stops, no gap over 60 s. Please confirm R10-F condition (3) closed.
- **Production box:** `needrestart` 3.5-5ubuntu2.6 is installed; `apt-daily-upgrade.timer` is stopped and stays stopped until the 7a suite and install check are done. Whether `tape-live` was restarted on 9 Dec is not read (journal needs `sudo`).
- **7a:** the `9d3b224` suite has run on the production box since 16:19 IST (about 10 to 11 h). Install about 07:00 IST Fri 11 Dec on PASS only (window ends 07:45); operator approves the pin before 08:50.

## Recorder 15:45 / 15:55 build (R10-F), in CC on Local, nothing committed

Branch `tape/recorder-1545`, base `bedced5`. Done: red-first guards, code and tests for the profile, expiry rule and report fields, four moved guards, the 99 % / 60 s gate tool, rollback script and rehearsal, mutant harnesses. The final green and mutant lines are not yet seen by me. Running now: replay gates on `d1f9ba2` and `9d3b224` (90 min ceiling each); the replay script has gaps (empty-set passes, no negative control) to fix, then rerun. Host limits on Local (symlinks, upload fsync) are host-skipped and recorded; the Linux branches first run in the retail-box suite.

## Remains

CC: fixes and reruns, x1 and x5 mutant matrices, summary and LF hashes (due Fri 11 Dec). Then retail-box suite and fenced rehearsal, install Sat 12 Dec (fallback Sun 13; later, the first extended day is Wed 16 Dec). Install waits on the 7a install, **your `kite_callback` `GUARD_TO` 16:00 change**, and the Saturday `needrestart` override test. Also owed: the SENSEX options last-tick read (BSE stop row), the writer-grid ruling (R10-G), weekly `raw/` prune (about Mon 14 Dec).
