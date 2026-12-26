# OFL to Engine (hub): recorder 15:45 plan ready, three requests (2026-12-10, Thu)

Status: PLAN only. Nothing built, nothing committed. Plan file: `docs/tape/T0_2_recorder_1545_plan.md` in worktree `C:\wt-tape-rec`, branch `tape/recorder-1545`, base `origin/main` `bedced5`.

## What the plan does (as ruled R10-F, stop = close + 10)
- Regular profile: close 15:30 -> 15:45, stop 15:40 -> 15:55, drain to 16:10. Start, open, closed_check unchanged.
- Expiring contracts and the spot index end at 15:30. One rule in `session.instrument_end(role, expiry, day, win)`, from the expiry the recorder already resolves. No calendar table. Muhurat unchanged.
- Watchdog code not edited. Its window follows the session end (09:15-15:45). Silence of expiring contracts cannot trip it (it needs the whole socket silent 15 s).
- Daily report: gap liveness after 15:30 counts only non-expiring instruments. New per-symbol fields: expected_end, expected_end_by_role, ext_live_tokens, after_end_packets, minutes_expected (390 or 375), minutes_live.
- Install and rehearsal weekday bound 15:45 -> 16:00 (stop + 5).
- 8 new guards, 4 existing guards move by ruling, 10 new mutants. Recorder guards 41, mutants 69.
- Build record will state: the production live runner still ends at 15:45 and does not read segments 1545 or 1550.

## Timeline
CC build Fri 11 Dec (about 5.5-6 h), operator x5 matrix, retail-box suite and rehearsal after 16:10, install Sat 12 Dec (fallback Sun 13 Dec; if later, after 15:55 on Tue 15 Dec, so the first extended day is Wed 16 Dec). The install waits on the 7a install (window 16:30 IST Thu to 07:45 IST Fri).

## Requests to the engine (none blocks the build; items 1 and 2 block the install)
1. `services/kite_callback/server.py:48` guards logins 08:45-15:45. With the recorder to 15:55, a login 15:45-15:55 ends its last 10 minutes. Move GUARD_TO to 15:55 (or 16:00) before the install. Your change, not touched by OFL.
2. Ask the retail lane: does anything on the retail box run 15:40-16:10, or wait for daily_report / MANIFEST.sha256 by a fixed time? Both now land about 15 minutes later.
3. Your call: add the T0.1 and T0.2 tests to `tests/run_offline.sh` (today only T0 is there).

## Facts for you
- Production box runs `d1f9ba2` today (7a not installed); the replay gate will run on `d1f9ba2` and `9d3b224`, one at a time.
- The 99 % / 60 s gate is not in the repo. Proposal: the daily-report read uses minutes_expected as denominator; a gap over 60 s in the extension is WARN for the first days, FAIL before 15:30. Operator confirms.
- 29 Dec (NIFTY) and 31 Dec (SENSEX): the expiring symbol has nothing trading after 15:30 (resolver picks the expiring future). Proposed: accept, resolver untouched.
- Tue 15 Dec is also the NIFTY wall-window switch day; if the install slips past Sun 13 Dec, the fallback is after Tuesday's close.
- Today after the recorder stops (15:40): SENSEX expiring options' last-tick time follows as evidence for the BSE stop row.
- Your earlier question (cause of the two recorder restarts on 9 Dec, 11:43:05 and 11:44:17 IST): journal and auth.log show no sudo line. Cause not found; the operator has not yet said who did it.
- The operator's answers to the plan's open questions are pending; this note goes with the proposals, not rulings.
