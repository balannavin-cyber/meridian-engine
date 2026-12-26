<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_7a_install_record_2026-12-11.md -->
# Item 7a install record (production box, Fri 2026-12-11 ~04:00 to 04:12 IST)

Written by the advisor (MR-OFL11). Every figure below was pasted by the operator from the production box (`ssm-user@ip-172-31-35-90`, Python 3.10, clock UTC). Build: `9d3b224263fe8ea94a82e179129883615fc302c0` on `tape/live-l2` (R10-D: item 7a compares `wall_s - chain_wait_s` on drop bump cycles). Window: the 7a window (16:30 to 07:45 IST) was open; no market-hours work. Updated Fri 2026-12-11 ~07:20 IST: approval time corrected to 04:16 IST, apt section updated.

## Gate evidence
- Box suite at `9d3b224` (started 2026-12-10 16:19 IST): exit file `0`; `TAPE LIVE GUARDS PASS (35/35)`; `TAPE LIVE MUTANTS PASS (199/199 caught x5, 1 skipped (M-W-NUL-PASSES), 35/35 controls x5)`; `OFFLINE PASS`; elapsed 10:03:48; max resident 661,084 kB; only the `DEX_RECOMPUTE PASS (11 ok, 2 observed, 0 failed)` line matches `fail`.
- Local gates: `tape_7a_build_record_2026-12-09.md`.
- Replay gates on real 2026-11-02 (Local, Fri 04:58 to ~06:15 IST): PASS on `d1f9ba2` (O1 to O4, L1 to L6, negative control red on O3 and L1) and on `9d3b224` (L1 to L6, negative control red on L1); real recording unchanged (`diff -rq` exit 0). Detail: `ofl_to_engine_status_2026-12-11.md` section 2.

## Install steps and read-backs
1. Worktree `~/wt-tape-live` at `9d3b224263fe8ea94a82e179129883615fc302c0`, `git status` clean; `/opt/tape-live/` held `56bf055`, `821f36a`, `88912ef`, `d1f9ba2` (no `9d3b224`). Unit `tape-live.service` inactive; `tape-live.timer` armed, NEXT 2026-12-11 03:20 UTC (08:50 IST).
2. Export (install note section 2 archive list, run in a subshell with `pipefail`, `chown`/`chmod` on the new directory only): `/opt/tape-live/9d3b224263fe8ea94a82e179129883615fc302c0`, `IMPORT OK` as `tapelive`. 36 files, same as the `d1f9ba2` export; `diff -rq` against it: `CODE_SHA`, `services/tape_live/dbwrite.py`, `services/tape_live/live_runner.py` differ, and `git diff --stat d1f9ba2 9d3b224 -- merdian_compute services` shows those two source files (22 insertions, 11 deletions).
3. Unit switch: backup `/etc/tape-live/tape-live.service.d1f9ba243a4c1882ea72f28d42ed93249887bec1`; `sed` changed only the `WorkingDirectory` line of `/etc/systemd/system/tape-live.service` to the new path; `diff` shows that one line; both `EnvironmentFile` lines and `MemoryMax=900M` unchanged; `daemon-reload` run. The old hash remains once, in the template's header comment on line 5 (no effect).
4. `cli live --check --day <today IST> --out /var/lib/tape-live --source s3 --chain psql --clock real --db-write` (as a transient `systemd-run` unit with both env files, `WorkingDirectory=/opt/tape-live/9d3b224...`, the section 7 caps): `CHECK PASS (environment, code sha, database role)`, run-u348, exit 0, 5.139 s, CPU 272 ms.

## State
- Installed pin: `9d3b224263fe8ea94a82e179129883615fc302c0`.
- **Operator approval of the pin: "approved" at 04:16 IST Fri 2026-12-11** (engine record `claude/rulings_s110_2026-12-11.md`), restated in the MR-OFL11 chat ~05:45 IST. An earlier version of this file gave ~05:45 IST; the advisor had not read the engine's rulings file before asking. The 08:50 IST timer start on Fri 2026-12-11 runs on this pin. Also recorded in `tape_live_day_record_2026-12-11.md`.
- Rollback: copy the backup unit over `/etc/systemd/system/tape-live.service`, `sudo systemctl daemon-reload` (previous pin `d1f9ba243a4c1882ea72f28d42ed93249887bec1` stays in `/opt/tape-live/`). Outside 08:30 to 15:40 IST on weekdays.

## Not shown
- Item 7a on a real cycle with `chain_wait_s` over 60 s (none on 2026-12-10: max 13.377 s). Its behaviour on the box is untested until such a cycle occurs; each day record carries a line on it.
- The install note has no `--check` step (section 11 gap); the command above is the section 7 run shape with `--check --db-write`.

## Open
- `apt-daily-upgrade.timer` on the production box: re-armed 00:09:42 UTC (05:39 IST) Fri 2026-12-11 by the operator (engine ruling S110 05:40): drop-in with `OnCalendar=` reset, `OnCalendar=*-*-* 17:30`, `RandomizedDelaySec=30m`, `Persistent=false`; NEXT 17:45:13 UTC (23:15 IST). Saturday: read the apt log, list what `needrestart` restarted, one `--check` re-run.
