# CC prompt - tape T0.1: silence watchdog + special-session (Muhurat) support

Paste into a NEW Claude Code session: `cd ~/meridian-tape-dev && claude`

---

You are extending the MERIDIAN tape recorder (T0, live since 2026-11-02, installed build `a2694081d1fe`). T0.1 has two changes and a few small fixes. Read first, then write a plan, then STOP for my approval before building. Do not /clear between plan and build.

## Background (measured, not assumed)
Live day 1 had one feed gap of 96 s (11:00-12:00 IST). Cause: Kite returned 502 / handshake timeouts on reconnect, and our own dead-connection detection took about 59 s (peer dropped the TCP connection with no close handshake, so nothing told us). Kite is external. The detection delay is ours. Gaps are already handled downstream as GAP_VOLUME, so this is a coverage fix, not a correctness fix.

Operator ruling: G2 is amended to "no unexplained gap; an external gap over 60 s is allowed if logged, with detection delay <= 20 s".

## Scope

### A. Silence watchdog
- During the recording window only (see B), if no websocket frame of any kind (tick packet or Kite 1-byte heartbeat) has arrived for `SILENCE_S` (default 15 s, config, hard minimum 5 s), force-close the socket and reconnect through the existing reconnect path with short backoff (1, 2, 4, 8 s, cap 15 s, then stay at 15 s).
- Read the current code (`services/tape_runner/recorder.py`, `config.py`, `clock.py`) and the ticker library's own reconnect behaviour before designing. Do not assume how it reconnects today. Use the injectable clock so tests never sleep.
- Disabled outside the window (pre-open waiting, after close). Must not trip on a legitimately quiet pre-open.
- Every trip is logged with last-frame age, and counted: `watchdog_trips` in the heartbeat JSON and in the daily report.
- A watchdog failure must never stop recording: if the reconnect itself raises, log it and keep retrying under backoff. Existing exit codes (75 spool cap, 78 token) are unchanged.

### B. Special-session support (Muhurat)
- Muhurat session: Sun 2026-11-08, 14:20-15:30 IST (NSE circular 19 Oct 2026). Tue 2026-11-10 is a holiday.
- Add a small checked-in calendar `services/tape_runner/special_sessions.json`: list of `{date, open, close, label}` in IST. Today it has the Muhurat entry. A date in this file overrides the default 09:15-15:30 window for recording start/stop, the closed-day rule (default: open + 5 min instead of 09:20) and the watchdog window.
- The weekday timer does not fire on Sunday. install.sh must generate and enable a one-off timer for each future special-session date, starting about 25 min before open (OnCalendar in IST, `Persistent=false`), and must remove past ones. Show the exact unit text in the plan.
- Instrument selection (ATM +/-20 NIFTY, +/-15 SENSEX, grow-only) must work when the first reference price is read at a non-standard time. Verify against the code, do not assume.
- Offline processor (`services/tape_offline/process_day.py`): on a special-session date it must not crash or misreport. Take the session window from the calendar. The G3 early/late split does not apply, so report one overall share and print verdict `NOT EVALUATED (special session)`. Exit code 0.

### C. Small fixes
- Reconcile the daily report counters with the control-line events the processor reads. Day 1: daily report said disconnects 9 / reconnects 2, processor saw 8 disconnects / 6 reconnects / 3 connects. Find the cause. Define each counter in one line in the code, and make the daily report match the event log.
- Add the amended G2 wording to `docs/tape/T0_install.md` and `docs/tape/T0_plan.md`.

## Harness (same discipline as T0 / T1a: Loop D, tester first, mutants with controls)
- Fixtures where each new check must fire: (1) socket goes silent mid-window -> trip within `SILENCE_S` + one poll, reconnect happens; (2) silence before open and after close -> no trip; (3) reconnect fails three times then succeeds -> backoff sequence correct, recording resumes; (4) special-session date -> window, closed-day rule and timer text correct; (5) normal date unaffected.
- Mutants, all must be caught, each with a control showing the test passes on the unmutated code: M1 watchdog disabled; M2 threshold unit error (ms vs s); M3 watchdog active outside window; M4 special-session calendar ignored; M5 trip counter not incremented; M6 daily-report counters reverted to old definition.
- Extend the rehearsal harness (`tests/rehearsal/`): P7 silent-socket scenario and P8 special-session scenario. Existing P1-P6 must still pass unchanged.
- Gate for done: all T0 and T1a tests still pass, new tests pass, mutants 6/6 caught, P1-P8 PASS.

## Constraints
- Work in the dev worktree on a new branch `tape/t0-1` cut from engine `origin/main` (currently a1636b9; run `git fetch origin` first).
- Push ONLY to the `tape-staging` remote. Never push to the engine repo. I merge from Local.
- Do not install, do not touch `/var/lib/tape`, `/etc/tape` or any running unit. The recorder is live in market hours.
- Do not commit `.claude/settings.json` (my local copy is modified on purpose).
- No tests, rehearsals or heavy jobs between 08:30 and 15:45 IST on this box. Memory headroom is small. Finish everything tonight, target done by 07:30 IST Tue 2026-11-03.
- No new dependencies unless unavoidable. If one is needed, say so in the plan.

## Deliverables
1. `docs/tape/T0_1_plan.md` first. STOP and wait for my go.
2. After go: the build, tests, mutants, rehearsal results, and a short report: what changed, files, test counts, mutant table, rehearsal table, anything you could not verify, and the exact install commands for Tue after 15:45 IST (not to be run).
3. Pushed branch name and head commit.
