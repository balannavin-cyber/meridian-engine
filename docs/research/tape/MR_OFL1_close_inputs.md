# MR-OFL1 close inputs - order-flow (tape) layer. Series MR-OFL (this stretch = MR-OFL1; next = MR-OFL2). Written Tue 2026-11-03 ~08:15 IST

Supersedes `claude/tape_T0_state_2026-11-01.md` and the earlier `tape_close_inputs_2026-11-03.md` for state. Companions: `tape_design_v0.1.md`, `tape_preregistration_v0.2.md` (binding), `tape_T1a_g3_result_2026-11-02.md`, `cc_prompt_tape_t0_1_watchdog_muhurat.md`.

## 1. State

| Item | State |
|---|---|
| Engine `main` | `a1636b9` = T0 + rehearsal hooks + T1a offline processor (merged by operator from Local, Mon 2026-11-02). |
| Installed recorder | `/var/lib/tape/app/a2694081d1fe` (T0). Unit `tape-runner.service`, weekday timer 08:50 IST. **Unchanged and proven live; runs Tue 3 Nov as is.** |
| Pre-registration | v0.2 binding, committed `6d1c947` on `meridian-tape-staging` before any tape; sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`. Scoring SQL not written; hash before any tape-vs-outcome query. |
| Dev worktree (retail box) | `~/meridian-tape-dev`, branch `tape/t0-1` cut from `origin/main` `a1636b9`; `docs/tape/T0_1_plan.md` untracked there; `.claude/settings.json` locally modified, never commit. Remotes: `origin` = engine, read-only key; `staging` = `meridian-tape-staging`, the only push target. |
| T0.1 build | **Built and pushed** to `staging` branch `tape/t0-1`, head `95bdd39` (Tue 2026-11-03 ~06:15 IST). Gates met: unchanged T0 suite 21/21 guards and 12/12 units, T1a 12/12 and 9/9, new T0.1 suite 9/9 and 7/7; T0 mutants 37/37, T1a 15/15, T0.1 M1-M6 6/6 caught (x3) with 8/8 controls, 11 extra mutants caught; rehearsal P1-P6 PASS (3,015,116 packets, 0 lost or duplicated, peak RSS 82.5 MB, 0 watchdog trips), P7 PASS (40 s silence detected after 15.79 s, 1 trip), P8 PASS. Only existing-test change: two anchor strings in `tests/tape_mutants.py`. Rehearsals ran as `ubuntu` with fake S3 under `ulimit -v` (no fences); the fenced real-S3 re-run is still owed. **Independent review (fresh CC session, read-only, ~06:50): no code blocker.** Verdict: safe to install once the Muhurat times are confirmed and a valid token exists for 2026-11-08. **Fix batch applied as head `1682b52`** on `staging/tape/t0-1` (edits only; pushed Tue ~08:45 IST; section 3a). **No test, mutant or rehearsal has been run on `1682b52`**; the 95bdd39 results above do not cover it. Run list for after 15:45 IST: `docs/tape/T0_1_afternoon.md` (suite and mutant counts there come from counting source, not a run; the T0 guard count is uncertain, 21 per `run_offline.sh` vs 12 in a docstring). Known follow-up: `tests/run_offline.sh` does not call the T0.1 suite or its mutants. Not installed. |
| Data | Day 1 raw tape on S3 `s3://meridian-tape-raw/{NIFTY,SENSEX,session}/2026-11-02/`; copy on Local `C:\tape_data\2026-11-02`, processor output `C:\tape_data\out_2026-11-02` (`tape_minute.csv`, `g3_report.*`, `run_manifest.json`). |

## 2. Day 1 (Mon 2026-11-02) results

- Recording: 81 segments per symbol, 81/81 uploads ETag-verified, completeness 99.75 %, clock skew median 0.8 s, packets NIFTY 2,214,447 and SENSEX 1,566,746, no restarts, no token failure.
- **G2 ruled by operator: accepted in substance.** One 96 s feed gap (11:00-12:00 IST): Kite 502 / handshake timeouts plus about 59 s of our own dead-connection detection. Amended G2 wording: *no unexplained gap; an external gap over 60 s is allowed if logged, with detection delay <= 20 s*.
- **G3 PASS** (T1a processor, manifest verified, 166 files, invariants OK): NIFTY 99.43 % early / 99.56 % late; SENSEX 99.87 % / 99.96 % (gates 50 % / 70 %). Rule mix by volume: NIFTY 91.9 % above-ask/below-bid, 5.8 % mid, 2.0 % tick, 0.31 % gap; SENSEX 78.7 % / 20.3 % mid / 0.8 % tick / 0.26 % gap. SENSEX sign is weaker (a fifth of volume by the mid rule). G3 is coverage, not sign accuracy.
- Open reconciliation: daily report said disconnects 9 / reconnects 2; processor event log shows 8 disconnects / 6 reconnects / 3 connects. CC's reading: `reconnects` = connects - 1 (=2, matches), the processor's 6 are `on_reconnect` callbacks (a naming collision); 9 vs 8 is a hypothesis (one close after `stopping` counted but not logged). T0.1 fixes the definitions.

## 3. Finding that drives T0.1

kiteconnect 5.2.2 `_loop_ping` never calls `sendPing()`, so its pong check cannot fire: the library has no working dead-peer detection; a silently dropped TCP peer is found only by OS timers. The silence watchdog is therefore the only detector. Hook: `on_message` sees every frame including 1-byte heartbeats. Forced drop goes through the library's own Twisted retry (`initialDelay=1, factor=2, maxDelay=15, jitter=0`).

## 3a. Review findings and the Muhurat calendar correction (Tue 2026-11-03 06:50-07:00)

- Review items, all Low unless noted: `on_frame` has no try/except (a raise would drop that frame's ticks; cheap to wrap); benign race on the `_wd_step` reset; wall-clock jump of more than 15 s causes one harmless reconnect; `force_reconnect` errors inside the reactor thread are invisible to `watchdog_errors` (the backoff retry covers it); the install guard reads an import-time or SyntaxError exit 1 from `session.py` as "outside the window" (fails open); `sync_special_timers.sh` runs after the weekday timer is enabled; the watchdog state list is rewritten on each state save (capped at 200). Low-Medium: the watchdog is armed from 09:15, so a socket dead since 09:00 trips at 09:15:15 at the earliest (up to ~16 s of the open lost); arming earlier is **not** done because Kite's heartbeat cadence before the open is unmeasured (`frames_hb` counter will tell).
- **Muhurat times (the Medium-High item), checked 2026-11-03.** NSE capital-market circular NSE/CMTR/76941 (19 Oct 2026): block 13:50-14:05, pre-open 14:05-14:20, continuous trading from 14:20, normal trading to 15:30. The **Futures & Options circular NSE/FAOP/76940** (19 Oct 2026) governs our instruments and differs at the close: pre-open order entry 14:05-14:15, matching 14:15-14:17, buffer 14:17-14:20, **normal market 14:20-15:40**, trade modification to 15:50. The calendar had close 15:30; it must be **15:40** (stop = close + 10 = 15:50). The line was read through a page summarizer, so the operator is to confirm it in the PDF (`https://nsearchives.nseindia.com/content/circulars/FAOP76940.pdf`, row "Normal Market (Continuous Trading Session - CTS) 14:20 15:40").
- **Fix batch applied, head `1682b52` (untested):** (1) `on_frame` cannot raise, liveness stamp first, `frame_errors` in DayStats, heartbeat and daily report, one `FRAME_ERROR` log line a minute at most; (2) `session.py --in-window` exits 0 inside and `EXIT_OUTSIDE = 10` outside, `install.sh` proceeds on 10 only, so a SyntaxError or import failure (exit 1) refuses; (3) Muhurat calendar close 15:40 citing NSE/FAOP/76940: stop 15:50, watchdog window 14:20-15:40, install guard 13:20-16:10; (4) watchdog still unarmed before 09:15. **A defect CC found beyond the list:** `process_day.py` rejected any special close after 15:30, so the offline processor would have refused Muhurat; it now accepts up to 15:40, and on a special day only the minutes from 15:30 to the close stay in the `1500_1530` session bucket. New guards `frame-errors` and `fo-close`; extended `timer-sync` (runs install.sh's guard block against a real, a SyntaxError'd and a malformed-calendar session.py), `special-day`, `processor-special`; new mutants M7 (on_frame re-raises), M8 (install guard reads exit 1 as outside), X12 (calendar close back to 15:30). CC could not rule out test-code errors in the new guards, since nothing was executed. Afternoon run set: T0.1, T0 and T1a suites, all T0.1 mutants, P7, P8, then the fenced real-S3 rehearsal (covers P1-P6).
- **Sunday 2026-11-08 needs a manual Kite refresh and token write on the retail box before 13:55 IST.** T0 does not refresh tokens; a stale token exits 78 with no restart and the session is lost.

## 4. T0.1 scope and rulings (plan: `docs/tape/T0_1_plan.md`)

- Silence watchdog: 15 s (floor 5 s) of no frame during the session window, disabled outside it and while disconnected; trip counted in heartbeat and daily report; worst-case detection 16 s.
- Special sessions: `special_sessions.json` calendar (Muhurat Sun 2026-11-08; corrected in `1682b52` to 14:20-15:40 for the F&O segment, see 3a), `session.py`, generated one-off systemd timer (13:55 IST start), install guard extended to special dates, offline processor window-aware with verdict `NOT EVALUATED (special session)`.
- Counters: definitions fixed (`connects`, `reconnects`, `reconnect_attempts`, `disconnects`, `close_at_stop`), processor reconciliation line.
- Rulings: D1 rehearsal P1-P8 as `ubuntu` with fake S3 now, fenced real-S3 re-run in Tuesday's install commands, **install gated on it passing**; D2 keep `reconnect_max_tries=300` (about 75 min at 15 s); D3 no ticker rebuild escalation; D4 force options open at `open` on special days if no witness (`reason=special_open_forced`).
- Gate to done: T0 and T1a suites still pass, new tests pass, mutants 6/6 caught with controls, P1-P8 PASS.
- Not verifiable before live: the real Twisted delay sequence in the venv, Kite heartbeat cadence (counters added), behaviour of `callFromThread(dropConnection(abort=True))` on a real half-dead socket, Muhurat pre-open start time and whether packets dated today arrive before 14:05.

## 5. Next actions, in order

1. **Tue 3 Nov (NIFTY expiry day) routine** (token written and `PROFILE OK` at ~06:41 IST, done); ~08:52 `systemctl is-active tape-runner.service`, heartbeat, `TAPE START` in journal (UTC); ~09:25 S3 listing for NIFTY, SENSEX, session; 15:50 fetch the daily report. No heavy retail-box work 08:30-15:45. Idle retail CC sessions closed for memory headroom (box 1834 MB).
2. **T0.1 fix batch `1682b52`:** after 15:45 IST run the list in `docs/tape/T0_1_afternoon.md` and read the results (a first run may expose test-code errors in the new guards); operator confirms the F&O circular line in the PDF. From Local PowerShell: fetch `staging`, review `tape/t0-1`, merge `--no-ff` to engine `main`, push. On the retail box: `git fetch -q origin && git merge --ff-only origin/main` (restore `.claude/settings.json` first if it refuses).
3. **Tue after 15:45 IST:** run CC's install commands plus the fenced real-S3 rehearsal. **Install only if all PASS.** The fenced run also covers P1-P6 on the final code. This installs the Muhurat timer for Sun 8 Nov and puts Wed 4 Nov on the new code. If anything fails, Wed runs on T0. T0 cannot record Muhurat (weekday-only timer, 09:20 closed-day rule, a start before 08:50 exits without calling Kite), so a hand-start does not work either; the fix must be installed before Sun 8 Nov or that session is not recorded.
4. **After:** tape-vs-outcome scoring harness with planted truth, scoring SQL written and hashed before first use; T1b (cycle aggregator, T1/T2/T3 event detectors, merged chain events E1/E2); then DB sidecar `tape_*` tables, contract and heartbeat row, live classification in shadow, operator-only `/tape` page in Marketview; runner move to the production box after G5 and the t3.medium resize.
5. **Sun 2026-11-08:** Kite refresh and token write plus profile check before 13:55 IST; confirm `systemctl list-timers` shows the special timer; ~14:00 check `is-active`, heartbeat and a `TAPE START` line; daily report after the 15:50 stop; run the T1a processor (expect `NOT EVALUATED (special session)`).
6. Day counting for the pre-registered gates: H-A needs >= 20 recorded days, H-B >= 15 days and >= 300 merged events. Quarantine any day under 95 % complete.

## 6. Housekeeping (low priority)

- Delete the unused second access key on IAM user `tape-runner-retail` (retail account 411293421742).
- Delete stale branch `tape/probe` on `meridian-engine`; remove `_probe/` and `_smoke/` objects from S3 (MERIDIAN CLI).
- Token refresh is manual (MALPHA -> engine -> retail box); automate later.
- Optional: a Muhurat pre-open start time from the NSE circular of 19 Oct 2026 (not needed for the build).

## 6a. Shared-box note

The retail box (1834 MB) holds the recorder (about 80-100 MB while running, fenced at 400 MB), one tape CC session (~320 MB) and two retail CC sessions in `~/retail-platform` (146 MB up 2 days; 185 MB). MR-S5 needed memory on 2026-11-03; the oldest retail session was the candidate to close, a decision for the retail side. Heavy jobs only before 08:30 or after 15:45 IST. List sessions with `for p in $(pgrep -x claude); do echo "pid=$p rss_kb=$(ps -o rss= -p $p) cwd=$(readlink /proc/$p/cwd)"; done`.

## 7. Working rules and lessons from this stretch

- Operator runs Local commands in `PS C:\...` and retail-box commands in the bash terminal on `ubuntu@ip-172-31-30-166`; keep them apart. Box clocks are UTC (journal `--since` in UTC).
- At CC permission prompts: bare option number. Every command with the output that means PASS.
- The SSH session drops: run CC inside tmux (`tmux new -s cc`, reattach `tmux attach -t cc`), or `cd ~/meridian-tape-dev && claude -c`. Do not `/clear` between plan and build. In CC, a leading `!` runs a shell command directly.
- Remote names on the retail dev clone are `origin` (engine, read-only) and `staging`; the Local clone calls the staging remote `tape-staging`.
- Run an independent review in a fresh, cleared CC session (a session that built the code cannot review it); it found nothing blocking but surfaced the open Muhurat questions. Verify exchange timings in the segment-specific circular (F&O, not capital market).
- Slips by Claude this stretch: told operator the remote was `tape-staging` on the retail box (wrong); earlier storage estimate too low (corrected to about 0.5 GB/day); token byte count off by one; the Muhurat close was carried over from the capital-market circular instead of the F&O one. Rule 0 applies to command text and to source documents as much as numbers.
- Session close is when the operator says so; no reminders. No mention of sleep or rest.
