<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/cc_prompt_tape_recorder_1545_plan.md -->
# CC prompt: recorder to 15:45, PLAN STAGE ONLY (written Thu 2026-12-10 ~09:15 IST, MR-OFL11)

Authority: operator ruling R10-F (2026-12-10 09:00 IST, via the engine hub), plan approved as written, stop = close + 10. Open CC from PowerShell with `Set-Location C:\wt-tape-rec; claude` and check the footer shows manual (not auto) mode. Plan on Opus. CC plans and STOPS; the advisor reviews; the build is a separate prompt on Sonnet.

```
RECORDER TO 15:45 -- PLAN STAGE ONLY. Write a plan, change no code, commit nothing, then STOP and wait.

Worktree C:\wt-tape-rec, branch tape/recorder-1545 off origin/main. origin = engine (never push). Push only tape/* to tape-staging, only on my word, never force. You never read .env or any env file, never touch the network or a database, never touch C:\tape_data (read-only). One heavy job at a time. Tee-Object, never *>. TAPE_RULE23_OVERRIDE_R1=1 for Local tests, never approve "don't ask again". Every figure carries its unit; expected values are computed, not recalled.

RULING. The recorder (tape-runner.service, retail box) must capture to 15:45 IST and stop after it. Today its session line is: kind=regular open=09:15 close=15:30 start=08:50 closed_check=09:20 stop=15:40. New regular profile: close=15:45, stop=15:55 (stop = close + 10, the rule the Muhurat entry already follows), watchdog window 09:15 to 15:45; start, open and closed_check unchanged. Out of scope and NOT to be touched: the live writer grid, the 75 label marks per wall, rule_version, tape_live_*, the scoring code (hashed), pre-registration v0.4.

EXPIRY DAYS. From 2026-12-07 non-expiring index contracts trade to 15:45; an expiring index contract (weekly option, or a monthly future on its own expiry day) stops at 15:30; the spot index stops continuous trading at 15:30 (closing auction 15:30-15:40). The recorder keeps its subscriptions to 15:45; silence from expiring contracts after 15:30 is expected, not a fault. The recorder already resolves front_expiry per symbol at start (TAPE RESOLVED lines): use that, no calendar table. Cases: Thu 2026-12-10 SENSEX weekly expiry, Tue 2026-12-15 NIFTY weekly expiry, 2026-12-29 NIFTY DEC future, 2026-12-31 SENSEX DEC future.

READ FIRST (cite file:line for every claim; mark UNVERIFIED what the code does not settle):
1. Where the regular session profile and the special-session (Muhurat) profile are defined; how start, closed_check and stop are derived from open and close.
2. The watchdog: arming, window, what it counts as liveness (any frame, or per symbol), what it does on a trip. Does silence of one symbol's options after 15:30 trip it? Would a real stall between 15:30 and 15:45 still be caught?
3. The daily report: completeness and gap measures (the 99 % of minutes and no gap > 60 s gates), per-symbol or global; close_at_stop; any 15:30 constant.
4. closed_check and install.sh / session.py --in-window guards: anything keyed to 15:30 or 15:40.
5. Offline process_day and anything that buckets minutes by session: how minutes after 15:30 are handled (the Muhurat fix found a hard-coded close limit). Read-only: say what would have to change and in which bucket the 15:30-15:45 minutes would fall.
6. Read-only: the live runner's handling of segments stamped after 15:30 (late_segments, bad_files, epoch bumps, missed grid points). The production live runner still ends its last cycle at 15:45 and does not wait for segments after it; say what it does with a 15:35-15:40 or 15:40-15:45 segment.

THE PLAN MUST CONTAIN: files to change and add; the new profile constants and where the expiry-end rule lives; how the watchdog and the daily report use per-instrument expected ends; each new guard with the failure it must show before the code exists (red first); each new mutant and the assertion meant to catch it (at least: close back to 15:30; expiring-contract end set to 15:45; watchdog window end unchanged; report gap measure counting expected silence); expected guard and mutant counts, computed; what Local can and cannot prove (live Kite, real timings, the retail box are box-only); a fixture plan (real days 2026-12-01 to 12-04 have recorded data to 15:40; 15:40-15:45 must be synthetic and labelled as such); the replay gate for the live runner (rows at or before 15:30 byte-equal to the unextended run, 0 late_segments, 0 missed grid points, no epoch change); the gate order (guards, mutants x1, LF export check, x5 matrix by the operator outside CC, retail-box suite and fenced rehearsal outside 08:30-15:55); the install steps and rollback (the previous app directory and the current symlink); a build-record outline that states the live runner still ends at 15:45; a not-tested list; open questions for the operator and for the engine; a time estimate.

Do not write code. Do not edit any file except the plan, which you write to the plan location and print in full. Then STOP.
```
