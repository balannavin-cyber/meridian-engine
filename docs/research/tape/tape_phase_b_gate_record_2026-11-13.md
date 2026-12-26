# Tape live runner: Phase B gate record (Fri 2026-11-13, MR-OFL7; box evidence added Sat 2026-11-14, MR-OFL8)

Source: operator pastes from Local (`C:\wt-tape-live`) and from the production box, and CC reports. Phase B was built on `670ea84`, merged with the three fix commits, and **committed as `56bf0558e53c59772a316688bb7219233f3466d5`** (tree `785866d93ad9902cc3271282bb71c662901528b3`; parents `670ea84` then `88912ef`; 14 files by explicit path). **Pushed Fri 2026-11-13 ~16:26 IST** to `tape-staging tape/live-l2` and to the engine `origin tape/live-l2` (both `670ea84..56bf055`). Not on `main`.

## Rulings (operator, 2026-11-13)
- **Q-1:** accepted as built (a drop bump re-emits every row of that symbol), with a measured upsert-cost gate before stage 2b.
- **R6-H:** newest epoch per (trading_day, symbol) = epoch of the row with the latest `as_of` across cycle, events and wall; labels exempt; tie rule asserted.

## Merge of the fix commits into the Phase B tree
- Per-file three-way `git merge-file` (base `670ea84`, ours = Phase B file, theirs = `88912ef`); equals cherry-picking `821f36a`, `d170a38`, `88912ef` in order. `live_sources.py`, install note and unit template taken whole from `88912ef`.
- Three summary-text conflicts, all in test files. `merdian_compute/` has no diff against `670ea84`.
- **Mutant count is 61, not 60:** 47 + 12 (Phase B) + 2 (fix branch). My earlier 60 was wrong (advisor error).

## Gate results on the merged tree (Local)
- Guards 23/23 on the working tree and on the LF export (1547 files, tree `2d214876`, export == blob).
- Anchor check: `61 mutants, 23 guards, bad anchors 0`.
- LF export: 33/33 runner/epoch/dbshape mutants caught x1, 9/9 controls.
- The two fix mutants (M-R-FAKE-TS-UNPADDED, M-R-S3-LM-NOT-NORMALISED) caught by their intended assertions, each after its control.
- x5 matrix (operator, alone, 11:33 to 14:57 IST): `TAPE LIVE MUTANTS PASS (61/61 caught x5, 23/23 controls x5)`, EXIT=0; about 40.7 min per rep. Log has no EXIT line (it went to the console).
- 9 real-day runs (11-04, 11-05, 11-06 x clean/late/ooo): all `GATE ... PASS`, EXIT=0, 0 missed cycles, U-only == D-applied at 231 points, newest epoch == batch.
- `C:\tape_data` manifest identical before and after (1017 files, sha256 `3035d0db74cca637efda87e16f281cb49f128dbba207822983045ede478be49c`).
- **After the two stale-passage edits (final content):** guards 23/23 PASS, EXIT=0, 1,798 MB free (`_l2_logs/final_guards23_20261113_1558.log`); anchor check `61 mutants, 23 guards, bad anchors 0`, EXIT=0 (`final_anchor_check_20261113_1624.log`).
- `git diff 88912ef <tree> --stat`: 12 files (1,111 insertions, 125 deletions); `live_sources.py` and the unit template are identical to `88912ef`. `git diff 670ea84 <tree> -- merdian_compute/`: 0 lines. Against `670ea84`: 14 files, 1,359 insertions, 141 deletions.
- Slip: the LF-export job started at 1,051 MB free, under the 1,200 MB floor; passed, not re-run (plan section 15 item 15).

## Box evidence at `56bf055` (production box `ssm-user@ip-172-31-35-90`, Python 3.10.12; operator pastes)
- **Fetch and checkout (Fri 2026-11-13 ~18:28 IST):** remote `origin` = `git@github.com:balannavin-cyber/meridian-engine.git`; `git fetch origin tape/live-l2` moved `origin/tape/live-l2` `670ea84..56bf055`; `FETCH_HEAD` and `HEAD` both `56bf0558e53c59772a316688bb7219233f3466d5`; `git status --short` 0 lines; `git checkout --detach` (the worktree was on `tape/live-l2-fix` at `88912ef`, clean). Before launch: no `run_offline` process, 1,413 MB available, disk 45% used.
- **Full suite, detached** (`setsid nohup`, `( ulimit -v 700000; /usr/bin/time -v bash tests/run_offline.sh )`, log `/tmp/offline_56bf055.log`, exit file `/tmp/offline_56bf055.exit`), launched 12:58:53 UTC (18:28:53 IST) Fri, survived an SSM session loss, verdict pasted Sat 2026-11-14 06:08 IST: **PASS.** Exit file `0`; `TAPE LIVE GUARDS PASS (23/23)`; `TAPE LIVE MUTANTS PASS (61/61 caught x5, 23/23 controls x5)`; `OFFLINE PASS`; the only line matching `fail` is `DEX_RECOMPUTE PASS (11 ok, 2 observed, 0 failed)`; elapsed 3:32:27 (12,747 s); max RSS 337,196 kB.
- **23 guards alone under Python 3.10.12** (`( ulimit -v 700000; /usr/bin/time -v python3 tests/test_tape_live.py )`, log `/tmp/guards23_56bf055.log`, Sat 2026-11-14 ~06:00 IST): **PASS.** HEAD `56bf055...`; `rc=0`; `TAPE LIVE GUARDS PASS (23/23)`; elapsed 6:08.26; max RSS 66,948 kB. One line matches `fail`: line 20, the PASS line of `live-runner-lifecycle`, whose description contains "one failed list counted" (descriptive text, not a failed check). My predicted count of 0 for that grep was a guess about a log I had not seen.
- **Cost per guard run (for the 2b plan's Q-op-17):** step 42 is (61 + 23) x 5 = 420 runs. It was already running 61 min in (13:59:54 UTC), and steps 1 to 41 took at least about 8 min, so step 42 took between 9,086 s and about 12,290 s: **21.6 to 29.3 s per run**, under the 50 s trigger. At that rate the 170-mutant suite (1,015 runs) would take about 6.1 to 8.3 h in the 16 h 50 min window. The ten new 2b guards may cost more per run; re-read at the 2b head.

## Q-1 volume (re-sent rows; base = cycle + event rows)
| Day | clean / late / ooo re-sent | Base | Largest single re-emit |
|---|---|---|---|
| 11-04 | 24,996 / 24,996 / 27,884 | 11,549 | 5,016 |
| 11-05 | 74,631 / 74,631 / 77,555 | 15,078 | 8,189 |
| 11-06 | 104,822 / 104,822 / 107,770 | 15,525 | 8,796 |
- 11-06 clean: 25 bumps = 24 drop (NIFTY 8, SENSEX 16) + 1 `subscriptions` (SENSEX 14:35, 7,044 rows).
- Slowest cycles are rebuild bumps, not drop bumps: 11-06 `subscriptions` 134.7 / 139.9 / 98.7 s (Local, load-sensitive); late-segment bumps 53.8 to 77.1 s; drop bumps 10 to 22 s against medians 11 to 18 s. No drop bump is flagged by the build plan's stop rule (item 7a); the 7 flagged cycles are all rebuilds.
- Volume only. DB write time is NOT measured; this is the open gate before stage 2b.

## Accepted deviation
- The plan's "18-run matrix" was 9 gate invocations (the 18 was an arithmetic slip, 3 days x 3 variants). Accepted by the operator on 2026-11-11: "Matrix is 9 runs, accepted." (Recorded as plan section 15 item 14.)

## Open (updated Sat 2026-11-14)
- **Closed:** box suite and Python 3.10 guards at `56bf055` (above). CPUQuota ruled `100%`, `Nice=10` (R8-B). Upsert-gate method and thresholds ruled (R8-A, R8-C, R8-E; plan filed as `claude/Q1_upsert_gate_plan.md`). All in `rulings_mr_ofl8.md`.
- The Phase B build is **not yet installed** on the box: `/opt/tape-live/` still holds the `88912ef` export and the unit still carries `CPUQuota=50%`. Install, then a recorded-day rehearsal (no writes) at `CPUQuota=100%`.
- The 2b writer does not exist at `56bf055`. Plan `claude/2b_writer_plan.md` (revision 2; 10 guards, 109 mutants); build go-ahead handed to the operator for CC on Sonnet, starting with red-first guard logs. The upsert gate (re-dated 2026-11-06 on a Saturday) follows the writer's box suite.
- `tape_w` password step (variable `TAPE_LIVE_W_DSN`), V2, V3, V5, login proof. Stage 2b: not Monday 2026-11-16; estimate Monday 2026-11-23 at the earliest.
