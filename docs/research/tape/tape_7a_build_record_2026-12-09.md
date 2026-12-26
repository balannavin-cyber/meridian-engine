<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_7a_build_record_2026-12-09.md -->
# Tape item 7a measure change: build record (Wed 2026-12-09, MR-OFL10)

Status at 10:25 IST Wed 2026-12-09: **built, Local gates passed, committed and pushed to both remotes. Not yet on the box. Not installed.** The live runner today is still `d1f9ba2` with the old stop rule.

Authority: engine hub ruling in `claude/engine_to_ofl_2026-12-09.md` (operator ruling 2026-12-09, about 07:03 IST): item 7a measures `wall_s - chain_wait_s`. Cause of the ruling: the 2026-12-07 stop at 15:05 (`tape_live_day_record_2026-12-07.md`).

## Code
- Commit **`9d3b224263fe8ea94a82e179129883615fc302c0`** on `tape/live-l2`, parent `d1f9ba243a4c1882ea72f28d42ed93249887bec1`. 8 files, 419 insertions, 23 deletions.
- Pushed (fast-forward, no force) to `tape-staging` and to engine `origin`; `git ls-remote` on both shows `9d3b224...`. `origin main` unchanged at `0e323b991b421b33d5d33e1133b11b409c8b4d73`. Not on `main`.
- Commit message has a trailer CC added: `Co-Authored-By: Claude Sonnet 5.5`. An earlier `/model` screen read "Kept model as Opus 5.5", so which model built it is not certain.
- Change: `dbwrite.measure_7a(wall_s, chain_wait_s) = max(0, wall_s - chain_wait_s)`, with `None` or `''` read as 0. `end_cycle` takes `chain_wait_s`; the 7a history, median and excess use the measure; the overrun rule still uses `wall_s`. `live_runner.py` passes `self.stats["chain_wait_s"]`.
- Kept as built (not changed): trigger form (drop-bump cycle), the 30 s clause, the 09:20 window, 6 cycles minimum, history in memory only.

## Local gates (CC on Local, Python on Windows; figures reported by CC)
| Gate | Result |
|---|---|
| 1 red first on old code | the four tests expected to fail did, each on its stop decision |
| 1b same tests on new code | 7 of 7 pass |
| 2 stop-rule guard | `TAPE LIVE GUARDS PASS (1/1)` |
| 3 all guards | `TAPE LIVE GUARDS PASS (35/35)` |
| 4 twelve 7a mutants, once | `TAPE LIVE MUTANTS PASS (12/12 caught x1, 1/1 controls x1)` |
| 5 `live-2b-off` | PASS, 407 files identical |

Counts now: 35 guards, 200 mutants (5 new: `M-W-7A-WALL-BACK`, `-MEDIAN-WALL`, `-WAIT-ADDED`, `-NO-EMPTY-ZERO`, `-WAIT-NOT-PASSED`).

## Not proven, and deviations
- The full 200 mutants x5 was not run on Local (the first try at 31 x5 died for lack of memory and gave no valid result; log `7a_g4_mutants_20261209_0840.log`). The other 19 `live-2b-stop` mutants were not run on this code. The box suite is the first full run.
- `M-W-7A-NO-EMPTY-ZERO` was caught by an older test that runs first; the new test T-D1's own ability to catch it was not shown.
- The clamp `max(0, ...)` is asserted, not proven able to fail.
- After a same-day restart 7a is silent for 6 cycles (as built).
- Real-time behaviour on the box is untested; test T-A stands in for the 7 Dec cycle.
- Local gate 4 precondition was lowered to 1,300 MB free (2,500 MB is not reachable on the 4 GB PC in use).
- CC wrote logs with `tee`, not `Tee-Object` (only its Bash tool was available).
- PK copy of `cc_prompt_tape_7a_measure.md` still has two old lines (housekeeping must allow `?? _l2_logs/`; mutant names are `M-W-7A-*`).

## Box state read 10:19 IST (production box, operator paste)
- `~/wt-tape-live`: only remote `origin` = `meridian-engine` (ssh); detached at `d1f9ba2`, clean. `/opt/tape-live/` holds `56bf055`, `821f36a`, `88912ef`, `d1f9ba2`. Disk 12,003 MB free (60 % used). 2,010 MB memory available.

## Owed tonight and Thursday
1. From 16:30 IST: fetch `origin tape/live-l2` on the box, check out `9d3b224` detached, start the full suite detached (`ulimit -v 700000`, log `/tmp/offline_9d3b224.log`, exit file `/tmp/offline_9d3b224.exit`). Expected PASS line on Python 3.10: `TAPE LIVE MUTANTS PASS (199/199 caught x5, 1 skipped (M-W-NUL-PASSES), 35/35 controls x5)`, `OFFLINE PASS`, exit 0.
2. About 07:00 IST Thu 2026-12-10 (window ends 07:45): on PASS, export to `/opt/tape-live/9d3b224...`, switch the unit, `cli live --check`, operator approves the pin before 08:50. If not PASS, nothing is installed and Thursday runs on `d1f9ba2`.
3. Report to the engine: shas, gate results, suite verdict, pin, install time.
4. Thursday day record: a line on any cycle with `chain_wait_s` over 60 s and what 7a did.
