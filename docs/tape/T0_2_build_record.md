# Tape T0.2 build record: the recorder captures to 15:45 IST and stops at 15:55

Status: **DRAFT.** Local build complete and committed 2026-12-11 (`09367e5`, record `1bf1611`, test fix `f6c3b7e`, on
`tape/recorder-1545` at tape-staging); LF export hashes taken; box x5 matrix and rollback rehearsal PASS (section
"Box x5 on 1bf1611"). Open: the fenced load rehearsal, install, first live day. Worktree `C:\wt-tape-rec`, base
`origin/main` `bedced5`.

## Host differences in the T0.2 guards (Windows Local vs the Linux retail box)

`tests/test_tape_t0_2.py` behaves differently on Windows (`os.name == "nt"`) in exactly two places, and nowhere else:
- **Upload.** On this Windows host the uploader's fsync of a `.closed` segment raises `OSError`, so nothing reaches the
  fake S3; the T0 guards `fsync-offlock` and `gzip-offthread` fail identically on the unchanged `bedced5` tree here. On
  Windows the guards `stop-1555`, `report-expected-silence`, `restart-1545` and the `expected-end` fault cells read
  the daily report, the MANIFEST and segment `seg_1550` from the recorder's own spool, and print
  `HOST-SKIP upload of segments / daily report / MANIFEST to S3 not exercised on this Windows host`. That skip is
  counted in the suite's last line and never as a pass. **On Linux every one of them reads the fake S3, i.e. the real upload path.**
- **Process death.** Windows refuses to rename a file another handle holds open, so the abandoned recorder objects of
  `restart-1545` would block the next one's `recover()`. `crash()` closes their segment handles, as process death would,
  **on Windows only**; on Linux it does nothing (a dead process's handles never block a rename).
- The rollback repoint (this host cannot create symlinks) is the other host-skipped cell, printed the same way; the
  fenced rehearsal proves it on the box.
Last Local run (2026-12-10): `TAPE T0.2 PASS (10/10 guards, 2 host-skipped cells)`.

## Windows accommodations outside the guards (Local only; none ships to the box)

- **git archive on this host writes CRLF.** With `core.autocrlf=true` (this host's setting), `git archive` converted the
  live-runner extractions to CRLF: 10,086 and 10,097 CR bytes (d1f9ba2, 9d3b224) against 0 in the blobs. Both extractions
  were rebuilt with `git -c core.autocrlf=false archive <commit> services merdian_compute | tar -x`: 62 files each, equal
  to `git ls-tree`, 0 CR bytes in the 51 `.py` files, `CODE_SHA` written, then marked read-only. An earlier statement in
  this session that "git archive ships LF" was wrong. The box (Linux, no autocrlf) is not affected; the LF export hashes
  (section "LF export hashes") are taken with `git -c core.autocrlf=false` for the same reason, after the commit.
- `tape_t0_2_live_replay.py` hard-links the real day into the tail copy and falls back to a copy when the link fails;
  it scrubs AWS and DSN variables from the child environment; every long run is tee'd to a log.
- `TAPE_RULE23_OVERRIDE_R1=1` is set only on Local test runs, in the shell, never in a file that ships.

## T0.1 suite and mutants on this Windows host

Two T0.1 guards fail on this host, with the same cell on the unchanged `bedced5` tree (`git archive bedced5` into a
scratch copy) and on this tree:

| guard | bedced5 (unchanged) | this tree |
|---|---|---|
| `counters` | `[XX] EXCEPTION KeyError: 'session/2026-11-03/daily_report_2026-11-03.json'` | `[XX] EXCEPTION KeyError: 'session/2026-11-03/daily_report_2026-11-03.json'` |
| `timer-sync` | `[XX] systemctl calls: []` | `[XX] systemctl calls: []` |

T0.1 mutants x1 on Local: `TAPE T0.1 MUTANTS FAIL (8/8 required caught x1, 12/12 extra caught, 8/10 controls x1)`; no
MISSED, no MUTANT NOT APPLIED; the two failing controls are exactly `counters` and `timer-sync`. The six mutants on those
two guards, **M6-COUNTERS-OLD-DEFINITION, M8-INSTALL-GUARD-1-IS-OUTSIDE, X6-TIMER-PERSISTENT, X7-GUARD-ENDS-AT-CLOSE,
X10-SYNC-KEEPS-STALE, X11-GUARD-ERROR-READS-OUTSIDE**, are **not evidence on Local** (their guard is red without them)
and are **carried to the Linux x5 matrix**. The ruled move of `counters` (stop 15:40 -> 15:55) is likewise shown red then
green only on Linux: its Local red is the host `KeyError`, not the ruled reason.

Duplicate-line check (2026-12-11): `grep -cxF` of each of the lines that were 36-39 of this file gave 1, 1, 13, 1; the 13
is the empty line. No line was duplicated and nothing was removed.

Rerun 2026-12-11 17:21 (log `mut_t0_1_20261211_1721.log`): the same result line, the same two failing controls. Their
messages, from `test_tape_t0_1.py --only <guard>` on this tree (log `t0_1_controls_now_20261211_1722.log`), equal the
`bedced5` baseline (`t0_1_baseline_20261210_1345.log`) cell for cell: `counters` the `KeyError` above; `timer-sync`
`[XX] systemctl calls: []` with its other 12 cells `[ok]`.

## T0 suite and mutants on this Windows host

T0 mutants x1 on Local, 2026-12-11 17:23-17:24 (log `mut_t0_20261211_1723.log`):
`TAPE T0 MUTANTS FAIL (37/39 caught x1, 14/22 controls x1)`. Eight controls fail; their guards fail the same way on the
unchanged `bedced5` tree. `test_tape_t0.py --only <guard>` was run once per guard on this tree, one at a time (log
`t0_controls_now_20261211_1726.log`); its failing cells, last line and exit code are **byte-identical** (`diff` exit 0) to
the `bedced5` baseline on this host (`t0_baseline_20261210_1344.log`):

| guard | bedced5 (unchanged) and this tree, identical |
|---|---|
| `ctl-records` | `[XX] EXCEPTION KeyError: 'session/2026-11-02/daily_report_2026-11-02.json'` |
| `segment-race` | `[XX] threaded boundary: seg_0915 holds 0 packets ending None; seg_0920 []; _rN objects []` |
| `token-midsession` | `[XX] open segment closed + uploaded before exit (seg_1000.ndjson.gz has [], TOKEN_FAIL ctl=0), queue empty=False, ticker closed=True` |
| `sigterm` | no guard output; the suite process ends with rc=15 (killed by the signal it sends) |
| `boot-start` | `[XX] boot 16:00: exit 0, Kite calls [], leftover shipped False` |
| `gzip-offthread` | `[XX] upload thread gzipped + shipped seg_0920.ndjson.gz (ids []); gzip threads []` and `[XX] recovery after a crash shipped {}` |
| `fsync-offlock` | `[XX] each .closed fsynced before its gzip: True ([])` and `[XX] crash between rename and fsync: fsynced 0 time(s), shipped False` |
| `install-root-reads` | `[XX] requirements.txt read as root -> pins [] (requirements.txt: ['kiteconnect==5.2.2', 'boto3==1.43.123'])` |

Accepted as host failures by the operator (2026-12-11), together with the two required mutants of the `sigterm` guard
that are MISSED here because that guard cannot run on this host: **M-T0-NO-SIGTERM-HANDLER, M-T0-TERM-NO-CLOSE**. The
other 14 mutants on these eight guards print CAUGHT but are **not evidence on Local** (their guard is red without them):
M-T0-DROP-CTL, M-T0-DROP-CTL-RECONNECT (`ctl-records`); M-T0-TIME-BEFORE-LOCK, M-T0-REOPEN-CLOSED, M-T0-GZ-OVERWRITE
(`segment-race`); M-T0-NO-TOKEN-PROBE, M-T0-PROBE-UNDER-LOCK (`token-midsession`); M-T0-NO-ONBOOT, M-T0-EARLY-START-RUNS
(`boot-start`); M-T0-GZIP-ON-WS-THREAD, M-T0-CLOSED-OVERWRITE (`gzip-offthread`); M-T0-FSYNC-UNDER-LOCK,
M-T0-NO-FSYNC-BEFORE-GZIP (`fsync-offlock`); M-T0-INSTALL-TAPE-READS-HOME (`install-root-reads`). All eight guards and all
16 mutants are carried to the Linux x5 matrix (section "Carried to the Linux x5 matrix").

## What Local cannot prove (box-only; plan section 5)

- live Kite behaviour after 15:30 from 2026-12-07: whether expiring contracts send any packets after 15:30, whether the
  index ticks during the 15:30-15:40 closing auction, and whether 1-byte heartbeats arrive while one symbol is silent;
- real upload latency of the `1530`, `1535` and `1540` segments against the live runner's 20 s lag (late-segment exposure);
- memory, CPU and spool over the extra 25 minutes of recording (15:30-15:55) and 30 minutes of process life (to 16:10)
  under `MemoryMax=400M`;
- systemd behaviour of the install on the retail box, and contention with anything else that runs there 15:40-16:10 (O-6);
- that a non-expiring future gives enough packets to keep a symbol's extension free of > 60 s gaps on a quiet day;
- the upload path and the rollback repoint (host-skipped here, see above).

## One option expiry per symbol

The resolver subscribes options of **one** expiry per symbol, the front one: `front = min(expiry)` over that symbol's
options with expiry >= today (`services/tape_runner/instruments.py:110`, `:116`). The expiry rule
(`session.instrument_end`) therefore ends **all** of a symbol's options at 15:30 on its front expiry day and none of them
on any other day. The future is likewise the nearest one (`:111`), so on 2026-12-29 (NIFTY) and 2026-12-31 (SENSEX) the
expiring symbol records nothing tradeable after 15:30 (plan section 1.2 table; open question O-3).

## Shipped files that change only in a comment

`services/tape_runner/tape-runner.timer`: one comment line, `08:50-15:40 it records, after 15:40 it only re-ships the
spool` -> `08:50-15:55 it records, after 15:55 it only re-ships the spool` (`git diff`, 1 line). No directive changed, so
the fast rollback (repoint `current`) needs no unit or timer reinstall; a full rollback with `install.sh` restores the
old comment.

## Rollback (Local result and what the box must have)

- `rollback` guard, last Local run (2026-12-10, `t0_2_green3_20261210_1558.log`): **PASS**. Cells: `rollback.sh` exists,
  `bash -n` rc 0, the atomic repoint text (`ln -sfn` to `current.new`, `mv -T`, `readlink` read-back, `ROLLBACK OK`), the
  weekday bound 16:00 under a fake date (`1/0829 PROCEED, 1/0830 REFUSED, 1/1559 REFUSED, 1/1600 PROCEED, 5/1559 REFUSED,
  6/1200 PROCEED, 7/1000 PROCEED`), and five refusals that leave the app root untouched (Mon 15:59, missing dir,
  incomplete dir, bad sha, no argument; each exit 2). The repoint itself is **HOST-SKIPPED** (no symlinks on this host).
- **bedced5 must be in the box clone.** `tests/rehearsal/rollback_rehearsal.sh` defaults the previous build to `bedced5`
  (`PREV="${1:-bedced5}"`) and resolves it with `git rev-parse` under `set -euo pipefail`; a clone without that commit
  stops there. `git fetch` before the rehearsal.
- Rolling back during a live session is not proposed and not tested.

## Replay: how a stale packet reaches a minute before 15:30 (read-only trace, 2026-12-10)

- `merdian_compute/tape/replay.py:214` pushes every packet into a heap keyed `(exchange epoch, recv_ns, digest)`.
- `:232-238` `end_group(hhmm)`, called after each 5-minute segment slot, releases only packets with exchange time
  `< slot start - WATERMARK_S` (`:33`, 600 s).
- `:276-287` `_chain`: `late_beyond_watermark` fires only when a packet's key is below the last key **already released**
  for that token (`:284-286`); `:298-300` a packet whose cumulative volume is below the token's last chain packet is
  `volume_regression`.
- The planted packet (received 15:40:30 in `seg_1540`, exchange time 15:29:58) is fed while the release frontier is
  15:25 (after slot 1535). It is still in key order, so it is released before the real 15:29:59 packet, which then
  carries a lower cumulative volume and is discarded as `volume_regression`. This is the replay's reorder rule, not the
  recorder.
- A's offline run on the real day 2026-11-02, discard counters (counts of packets): NIFTY `stale_date 83`,
  `volume_regression 173`, `late_beyond_watermark 0`, `duplicate 0`, `bad_line 0`, `no_exchange_ts 0`, `no_volume 0`,
  `unmapped_token 0`; SENSEX `stale_date 22`, all others 0.
- Withdrawn: the earlier sentence "the same exposure exists today for packets received 15:30-15:40" is **not shown** and
  is withdrawn. What is measured on 2026-11-02: packets **received** in `seg_1530` (15:30-15:35) whose exchange minute is
  15:29: NIFTY 33 (1 FUT, 1 IDX, 31 OPT of 29,817 packets in that segment), SENSEX 23 (OPT, of 20,845); `seg_1535`: 0.
  They feed minute-15:29 rows today. Whether any of them ever displaced a real packet the way the planted one did is not
  measured.
- **Advisor recommendation, for the operator to confirm** (2026-12-10; it was written here earlier as an operator
  decision): the gated replay uses the **clean** tail; the planted packet runs as its own labelled case
  (`*_SYNTH_TAIL_ADV`, `gen_tail.py --adversarial`), reported and never gated.

### The adversarial finding (labelled case, not gated)

Measured in the run that started 04:58 on 2026-12-11 (`--late --adversarial`, live d1f9ba2):
- **Offline**, `off_A` vs `off_BX` `tape_minute.csv`, parsed rows with `minute < "15:30"`: 55,338 rows each side, **2**
  differ, both FUT rows at minute 15:29. Source: read on 2026-12-11 with `csv.reader` from
  `rw_2026-11-02\off_A\tape_minute.csv` and `rw_2026-11-02\off_BX\tape_minute.csv`, compared row by row in file order:
  - NIFTY `NIFTY26NOVFUT` (row 382): `buy_qty` 10,595 -> 213,200; `vwap` 23,405.325891 -> 23,423.646936; `bid_qty_5`
    1,625 -> 390; `ask_qty_5` 1,040 -> 1,365; `oi` 15,397,850 -> 15,418,650; `oi_delta` -2,015 -> 18,785; `exch_ts_max`
    15:29:59 -> 15:29:58 (quantities in contracts' units as recorded; `vwap` in index points);
  - SENSEX `SENSEX26NOVFUT` (row 31,703): `buy_qty` **100 -> 1,240**; `trades` 5 -> 6; `vwap` 75,683.815714 ->
    75,732.561250; `bid_qty_5` 200 -> 180; `ask_qty_5` 340 -> 380; `oi` 63,700 -> 63,640; `oi_delta` 0 -> -60;
    `exch_ts_max` 15:29:59 -> 15:29:58.
- **Live**, `tape_live_cycle.csv` and `tape_live_cycle.db.csv` differ from A. The differing rows are **2 per commit**, both
  with `T = 2026-11-02T15:30:00+05:30` (NIFTY and SENSEX), and **0** strictly before 15:30 (counted with the script's own
  rule, in file order and as multisets). Both commits (d1f9ba2, 9d3b224) give the same counts. The offline part ran on
  d1f9ba2's invocation only (9d3b224 ran `--no-offline`); the offline processor is this tree's, not the live commit's.

## Replay gate script checks (tests/tape_t0_2_live_replay.py)

- Every compared file must exist on both sides and hold > 0 rows before the cut, in code (`offline_compare`,
  `live_compare`); a file missing on both sides reads red, not identical.
- O3 and L1 compare **identical parsed rows** (`csv.reader` lists in file order; L1 cuts on the first of `ts_ist` / `T` /
  `ts` in the header, as the string `<= <day>T15:30:00+05:30`). Only the per-cycle files `cycles/0920..1530` are compared
  as bytes. (The words "byte-identical" for O3 and L1 were corrected on 2026-12-11 in the script and in the plan.)
- O3 and L1 print their row counts.
- **Negative control**, every invocation: a copy of B's outputs with one row before 15:30 changed (tampered row 1) must
  turn O3 and L1 red, or the gate FAILs. **Red for the named reason**: O3 goes red with both files present and both row
  counts 55,338 (> 0), so the red is the changed row and not a missing or empty file; L1 goes red with `problems`
  exactly `['tape_live_cycle.csv differs']`, the tampered file and no other. Shown on 2026-12-10 against identical copies
  of the real day's A outputs: `untampered: ok O3 ... (A 55338 rows, B 55338 rows)`; `tampered: XX O3 ...`; `missing on
  both sides: XX O3 ... (A None rows, B None rows)`; live `untampered L1: True` (cycle 10,950 rows, events 572, wall 150,
  label 300, 367 cycle files) and `negative control L1: red True, problems ['tape_live_cycle.csv differs']`. The same
  `problems` list is in all four result files of 2026-12-11 (both commits, both runs). The control does not itself
  assert the `problems` list; that is read from the result files.
- **Reused tail copies are checked** (2026-12-11): `make_tail_copy` refuses, new or reused, unless `SYNTHETIC_TAIL.json`
  exists, its `generator_sha256` equals the sha256 of the current `gen_tail.py`, its `day` and `adversarial` match the
  request, and every listed file exists with its recorded sha256. On refusal the script prints `REFUSED: ...` and exits
  2; it never deletes or rebuilds a tail by itself. Guard `tail-reuse-sha` in `tests/test_tape_t0_2_fixtures.py`.
- **Superseded run** (old script, planted-packet tail, 2026-11-02, live d1f9ba2, log
  `replay_2026-11-02_d1f9ba2_20261210_1623.log`): **REPLAY GATES FAIL**, red on O3 and L1 (`tape_live_cycle.csv`,
  `tape_live_cycle.db.csv`). The other lines printed `[ok]` (O1, O2, O4, L2-L6), but they come from a failed run on a tail
  that also carried the planted packet, so they are **not evidence** for this build. Its late-arrival phase ended with
  exit **3221225794 = 0xC0000142** (`STATUS_DLL_INIT_FAILED`), a Windows status from the **Claude Code host** when the
  child process could not be started; the host was low on memory at the time. It is not an exit code of the replay
  script or of the live runner. Live A of that run peaked at 410.3 MB RSS (the runner's own metric). Its outputs were
  deleted as superseded.

## Replay gates on 2026-11-02 (clean synthetic tail; live d1f9ba2 and 9d3b224)

| run (log `run_replays_<start>.log`) | started -> ended (2026-12-11, file times) | flags | d1f9ba2 | 9d3b224 |
|---|---|---|---|---|
| `run_replays_20261211_0458.log` | 04:58 -> 06:05 | d1f9ba2 `--late --adversarial` with offline; 9d3b224 `--late --adversarial --no-offline` | **PASS** (O1-O4, L1-L6, NC) | **PASS** (L1-L6, NC) |
| `run_replays_20261211_0637.log` | 06:37 -> 07:39 | `--no-offline --late`, both | **PASS** (L1-L6, NC) | **PASS** (L1-L6, NC) |

- O3: 55,338 parsed rows each side. L1: 23,944 rows in 8 files, 367 cycle files. L5: 75 labels per (symbol, wall).
- Negative control: tampered row 1 -> RED in every gated run (reason above).
- **Late case (reported, not gated).** In the 04:58 run it ended **rc 2** on both commits: the arrival overrides
  (15:41 / 15:46 / 15:51) were off the 5-minute grid, and the live cli refuses an availability time off the grid
  (`InputError`). Moved to **15:45 / 15:50 / 15:55** for `seg_1530 / 1535 / 1540`, the 07:39 run gave **rc 0** on both
  commits, with:
  - `seg_1530` read at 15:45 and listed in `late_segments` (NIFTY and SENSEX, `arrived 945`, i.e. 15:45 in minutes since
    midnight, consistent with the `as_of` below);
  - `seg_1535` and `seg_1540` **not read** (`post_1530_segments_seen` holds only `seg_1530`): the runner's last cycle is
    15:45, before their 15:50 / 15:55 availability;
  - `epoch_log` the same as A;
  - `rows_upto_1530_identical_to_A` false. **The only difference from A** is the `as_of` column of the 15:30 rows: 36 rows
    of `tape_live_cycle.db.csv` (NIFTY 15, SENSEX 21) and 1 row of `tape_live_events.db.csv` (NIFTY THIN 23300 CE bid),
    `as_of` 10:05 UTC (15:35 IST) in A and 10:15 UTC (15:45 IST) in the late run. Rows <= 15:30: 10,950 and 572 on both
    sides; 0 rows only on one side apart from those; 0 duplicate rows; no row after 15:30 in any of the 8 files.
    Counted with `scratchpad\late_diff.py` (the script's own row rule, multisets of `csv.reader` rows, rows paired on
    `(trading_day, symbol, expiry, strike, leg, ts_ist)` and, for events, `kind, side`; each key unique in every file).
- The `run_replays.sh` diff shown for the 07:39 run was **reconstructed, not machine-verified** (the earlier version was
  not kept to diff against).
- **Live A on d1f9ba2 took 754.2 s** in the 07:39 run against **590.1 s** at 04:58 (9d3b224: 582.0 s against 585.2 s).
  The cause was not read.
- Statement (plan section 9 item 8): the live runner still ends its last cycle at 15:45 and does not wait for segments
  after it; segments `1545` and `1550` are never read by it.

## Fixtures: the synthetic tail and the day's MANIFEST (2026-12-10, updated 2026-12-11)

- Real day used: **2026-11-02**, copied read-only from `C:\tape_data\2026-11-02` into a scratch directory;
  `C:\tape_data` was only read. `diff -rq C:\tape_data\2026-11-02 real_2026-11-02` exited 0 on 2026-12-11, after both
  gated runs.
- `tests/tape_t0_2/gen_tail.py` adds `seg_1540`, `seg_1545`, `seg_1550` per symbol (6 files) and writes
  `SYNTHETIC_TAIL.json` with `generator_commit bedced5c5bd0a99d5a3e199222cf121bc21e427d`, **`worktree_dirty true`**
  (HEAD does not identify the code that ran) and `generator_sha256`, the sha256 of the `gen_tail.py` file that ran:

  | gen_tail.py version | generator_sha256 | used by |
  |---|---|---|
  | 2026-12-10, first tail | `1fc80d38154ceab71b67eabd7a9da13c702d8c32a9303137ab3d7a1fc6c65838` | the manifest check below; superseded run |
  | 2026-12-10, `--adversarial` split | `ec00bc431f13a0e61a9a497db5043b7751f437bbb1f77ce7f0156bd97a760717` | both tails of the 2026-12-11 gated runs (`raw_2026-11-02_SYNTH_TAIL`, `_ADV`) |
  | 2026-12-11, exchange-time order check | `d4847c89536c6f57a7a57d3eef2611528ccbc4b7e926b8982d22687b4c06291f` | current; no replay has run on it |

  Because `make_tail_copy` now checks `generator_sha256`, the two existing `ec00bc43` tails would be **refused** on
  reuse; a further replay needs them rebuilt (each path named before it is deleted).
- **Order check** (2026-12-11): on the clean tail the generator requires each symbol's FUT exchange time to be
  non-decreasing from the last real FUT packet through every synthetic packet, and otherwise refuses with exit 3 before
  writing any file. The adversarial tail is not checked. Guards `tail-order-clean` and `tail-order-refuses` in
  `tests/test_tape_t0_2_fixtures.py`.
- **Manifest check behaviour.** `process_day.py --verify-manifest`:
  - control, the copy as recorded: **exit 0**, outputs written (both G3 verdicts PASS);
  - the synthetic copy: **exit 3, `MANIFEST VERIFICATION FAILED (6 problems); nothing written`**, the six problems being
    `unlisted:` NIFTY and SENSEX `seg_1540 / seg_1545 / seg_1550`.
  So the extra files **do** make the manifest check fail, by design: the day's `MANIFEST.sha256` is left unchanged and does
  not list them, which is a second label of the synthetic tail besides `SYNTHETIC_TAIL.json` and the `"synthetic": true`
  rotate records. Consequence for the gates: the offline replay of a synthetic copy runs **without** `--verify-manifest`,
  and every such run above says so.
- **RECONCILE note.** The control's `RECONCILE MISMATCH` line, read from `g3_report.json` `reconcile` (symbol NIFTY):
  `disconnects` **8 ctl `disconnect` lines vs 9 in the daily report** (counts of events); `reconnects` 2 vs 2 and
  `reconnect_attempts` 6 vs 6 agree. This is day 1 (2026-11-02), recorded by the T0 build, which counted its own shutdown
  `on_close` as a disconnect without writing a ctl line; T0.1 split that event out as `close_at_stop`
  (`docs/tape/T0_1_plan.md` section 0, the "9 vs 8" row). It was present before any synthetic file existed and is
  unrelated to T0.2.
- Log: `...\scratchpad\verify_manifest_20261210_1406.log`.

## Mutant harnesses x1 on Local (2026-12-11, after 15:40 IST, `TAPE_RULE23_OVERRIDE_R1` not set)

One harness at a time, each after a memory check (>= 1,500 MB available; measured 1,810 / 1,856 / 1,758 / 1,718 MB),
each tee'd to the scratchpad log named. Counts are each harness's own last line, quoted from its log:

| harness | log | result line (quoted) | exit |
|---|---|---|---|
| `tests/tape_t0_2_mutants.py` | `mut_t0_2_20261211_1718.log` | `TAPE T0.2 MUTANTS PASS (16/16 required caught x1, 4/4 extra caught, 10/10 controls)` | 0 |
| `tests/tape_t0_1_mutants.py` | `mut_t0_1_20261211_1721.log` | `TAPE T0.1 MUTANTS FAIL (8/8 required caught x1, 12/12 extra caught, 8/10 controls x1)` | 1 |
| `tests/tape_mutants.py` (T0) | `mut_t0_20261211_1723.log` | `TAPE T0 MUTANTS FAIL (37/39 caught x1, 14/22 controls x1)` | 1 |
| `tests/tape_gate_mutants.py` | `mut_gate_20261211_1726.log` | `TAPE GATE MUTANTS PASS (15/15 caught x1, 1/1 controls)` | 0 |

Line counts in the same logs agree with each result line: T0.2 20 CAUGHT, 0 MISSED, 10 control PASS; T0.1 20 CAUGHT,
0 MISSED, 8 PASS + 2 FAIL; T0 37 CAUGHT + 2 MISSED = 39, 14 PASS + 8 FAIL = 22; gate 15 CAUGHT, 1 PASS. The two FAILs
are exactly the accepted host failures (sections "T0.1 suite and mutants" and "T0 suite and mutants" above); every other
control PASSes and every other required mutant is caught. An earlier statement in this session that the T0 log showed 36
mutant lines was a display cut-off (`tail -60` of a 64-line log dropped its first three mutants, M-T0-MID-RULE-FLIPPED,
M-T0-UNCL-DROPPED and M-T0-WALLCLOCK, all CAUGHT); the log holds 39.

Plan section 4 step 4 predicted "39/39, 20/20 (8 required + 12 extra), 10/10 (8 required + 2 extra)". The logs read 39
(T0) and 8 + 12 (T0.1) as predicted; the T0.2 harness holds **16 required + 4 extra with 10 controls** and the gate
harness **15**, not the plan's figures. The plan line is stale; the logs above are the record.

Not re-run on 2026-12-11: the guard suites. Their last Local result lines are in the sections above
(`TAPE T0.2 PASS (10/10 guards, 2 host-skipped cells)`, 2026-12-10). The fixture test
`tests/test_tape_t0_2_fixtures.py`: its first green run on 2026-12-11 was not tee'd; rerun once at 17:35 and tee'd (log
`fix_t0_2_20261211_1735.log`): `TAPE T0.2 FIXTURES PASS (3/3 guards)`, exit 0. Its red copy (both new checks disabled) is logged:
`red_fix_20261211_0831.log`, `TAPE T0.2 FIXTURES FAIL (1/3 guards)`, red on exactly the named cells.

## Carried to the Linux x5 matrix (plan section 4 step 8; by name)

Local cannot show these red-for-the-named-reason or green, because their guard fails on this host without any mutant:
- T0.1 guards `counters`, `timer-sync`, and their mutants M6-COUNTERS-OLD-DEFINITION, M8-INSTALL-GUARD-1-IS-OUTSIDE,
  X6-TIMER-PERSISTENT, X7-GUARD-ENDS-AT-CLOSE, X10-SYNC-KEEPS-STALE, X11-GUARD-ERROR-READS-OUTSIDE; the ruled move of
  `counters` (stop 15:40 -> 15:55) red then green.
- T0 guards `ctl-records`, `segment-race`, `token-midsession`, `sigterm`, `boot-start`, `gzip-offthread`, `fsync-offlock`,
  `install-root-reads`, and their mutants M-T0-DROP-CTL, M-T0-DROP-CTL-RECONNECT, M-T0-TIME-BEFORE-LOCK,
  M-T0-REOPEN-CLOSED, M-T0-GZ-OVERWRITE, M-T0-NO-TOKEN-PROBE, M-T0-PROBE-UNDER-LOCK, **M-T0-NO-SIGTERM-HANDLER**,
  **M-T0-TERM-NO-CLOSE** (both MISSED on Local), M-T0-NO-ONBOOT, M-T0-EARLY-START-RUNS, M-T0-GZIP-ON-WS-THREAD,
  M-T0-CLOSED-OVERWRITE, M-T0-FSYNC-UNDER-LOCK, M-T0-NO-FSYNC-BEFORE-GZIP, M-T0-INSTALL-TAPE-READS-HOME.
- T0.2 host-skipped cells: the S3 upload path of `stop-1555`, `report-expected-silence`, `restart-1545` and the
  `expected-end` fault cells, and the rollback repoint (section "Host differences").
On Linux each of these must PASS as a control and each mutant must be caught, x5.

### Box x5 on 1bf1611: T0 unit `u_report_gaps_and_skew` (2026-12-11)

The operator's box x5 run on `1bf1611` reported `test_tape_t0.py` unit `u_report_gaps_and_skew` failing:
`[XX] gaps >10s [12.0, 75.0, 902.6], >60s [75.0, 902.6]`. Cause (read from the code): the unit's fixture fed NIFTY and
SENSEX futures every 5 s only while `s < 6*3600 + 15*60` (to 15:30, the old close; last packet received 15:29:57.4).
The fixture's futures expire 2026-11-25, not on the test day 2026-11-02, so under T0.2 (`session.instrument_end`) they end
at 15:45, and `stats.py` now ends the gap window at the symbol's end: the trailing gap 15:29:57.4 -> 15:45:00.0 = 902.6 s.
That is the ruled behaviour; the fixture and its expectation were left at the old 15:30 close (this unit was missing from
plan section 2.2). Local could not show it: on this Windows host the daily report never reaches the fake S3, and the
mutant harnesses run guards only (`--only`), never unit checks.

Fix (operator, option a), commit **`f6c3b7ef182ca0b83d568e2d55055b7f6be6cc54`**, pushed to tape-staging: the feed runs
while `s < 6*3600 + 30*60` (to 15:45; last packet 15:44:57.4, trailing 2.6 s, not a gap); the expectation
`[12.0, 75.0]` / `[75.0]` is unchanged. Not run on Local (memory under 1,200 MB, and the unit cannot reach its gap
assertion on this host); the proof is the box rerun.

**Expected T0 suite line on the box: `TAPE T0 PASS (22/22 guards, 12/12 unit checks)`.** The suite counts unit **cells**,
not unit functions (`tests/test_tape_t0.py:1481-1483`): 6 functions return 1 + 1 + 2 + 1 + 5 + 2 = 12 cells. An earlier
box runbook in this session said `6/6 unit checks`; that was wrong (it counted the functions).

**Box x5 on `f6c3b7e`** (operator, retail box, 2026-12-11 12:26:18-12:45:24 UTC, log `~/t0_2_x5_*.log` on the box;
29 runs, every one `rc=0`: 5 guard suites x5 runs + 4 mutant harnesses with `--repeat 5`):

| run | result line (as reported from the box log) |
|---|---|
| `test_tape_t0.py` x5 | `TAPE T0 PASS (22/22 guards, 12/12 unit checks)` |
| `test_tape_t0_1.py` x5 | `TAPE T0.1 PASS (11/11 guards, 7/7 unit checks)` |
| `test_tape_t0_2.py` x5 | `TAPE T0.2 PASS (10/10 guards, 0 host-skipped cells)` |
| `test_tape_gate.py` x5 | `TAPE GATE PASS (1/1 guards)` |
| `test_tape_t0_2_fixtures.py` x5 | `TAPE T0.2 FIXTURES PASS (3/3 guards)` |
| `tape_mutants.py --repeat 5` | `TAPE T0 MUTANTS PASS (39/39 caught x5, 22/22 controls x5)` |
| `tape_t0_1_mutants.py --repeat 5` | `TAPE T0.1 MUTANTS PASS (8/8 required caught x5, 12/12 extra caught, 10/10 controls x5)` |
| `tape_t0_2_mutants.py --repeat 5` | `TAPE T0.2 MUTANTS PASS (16/16 required caught x5, 4/4 extra caught, 10/10 controls)` |
| `tape_gate_mutants.py --repeat 5` | `TAPE GATE MUTANTS PASS (15/15 caught x5, 1/1 controls)` |

The T0.1 unit-check count on Linux is 7 cells (the same cell counting); the earlier box runbook's `2/2` counted functions
and was wrong in the same way as `6/6`.

**Rollback rehearsal on the box** (operator, on `1bf1611`, 2026-12-11 17:46 IST; `tests/rehearsal/rollback_rehearsal.sh`
in `/var/lib/tape/rehearsal_apps`, production install untouched): `ROLLBACK REHEARSAL OK prev=bedced5c5bd0
new=1bf16116942e`; the rolled-back build's SESSION line read `close=15:30 ... stop=15:40`, the rolled-forward build's
`close=15:45 ... stop=15:55 ... expiring_end=15:30`. `f6c3b7e` changes only `tests/test_tape_t0.py`, so the two app
directories it builds (from `services/__init__.py` and `services/tape_runner`) are the same at `f6c3b7e`.

**Every item in "Carried to the Linux x5 matrix" passed on the box:** the T0.1 guards `counters` and `timer-sync` PASS x5
as suite guards and as mutant controls (10/10 controls x5), with all of their mutants caught x5 (8/8 required, 12/12
extra); the eight T0 guards `ctl-records`, `segment-race`, `token-midsession`, `sigterm`, `boot-start`, `gzip-offthread`,
`fsync-offlock`, `install-root-reads` PASS x5 (22/22 guards; 22/22 controls x5), with all 39 T0 mutants caught x5,
including M-T0-NO-SIGTERM-HANDLER and M-T0-TERM-NO-CLOSE; the T0.2 upload-path cells ran on the box with
`0 host-skipped cells` x5; the rollback repoint is proven by the rehearsal above.

## Fixture test and tests/run_offline.sh

`tests/test_tape_t0_2_fixtures.py` stays **out of** `tests/run_offline.sh` (operator, 2026-12-11). Why: the operator's
2026-12-10 ruling that added steps 33-35 to that engine file named exactly three suites (T0.1, T0.2, gate;
`tests/run_offline.sh:188-196`), and the fixture test came later; it tests replay-gate tooling under `tests/`
(`tests/tape_t0_2/gen_tail.py`, `make_tail_copy` in `tests/tape_t0_2_live_replay.py`), not code that ships
(`install.sh:69` ships only `services/__init__.py` and `services/tape_runner`). Adding it is a separate operator ruling
(plan O-9).

## LF export hashes

Not taken on Local before the commit: `git archive` of an uncommitted tree cannot reproduce what the box will extract.
They are taken **after the commit**, from `git -c core.autocrlf=false archive <commit> services/__init__.py
services/tape_runner` (exactly the `install.sh:69` paths; plan section 4 step 6): the sha256 of every member, and a
recount of CR bytes in every member that must be **0**. The same command on the box after `git pull` must give the same
member hashes. `core.autocrlf=false` because this host's `core.autocrlf=true` makes `git archive` write CRLF (section
"Windows accommodations").

Taken 2026-12-11 from commit **`09367e5291b20e6b25f2502e9877aab971bd190b`** (Local, `tape/recorder-1545`, not pushed):
`git -c core.autocrlf=false archive --format=tar 09367e5 services/__init__.py services/tape_runner`, extracted into a new
scratch folder (log `lf_export_09367e5_20261211_1737.log`). Tar stream sha256
`e1436d625360334d0646858259617e7c35da960f065f14e3cb56d7d3e1f20bca` (143,360 bytes). **22 members**, the same list as
`git ls-tree -r --name-only 09367e5 -- services/__init__.py services/tape_runner`; **CR bytes 0 in every member, 0 in
total** (control: the same counter reports 1 on a one-CRLF sample).

| sha256 | CR bytes | member |
|---|---|---|
| `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | `services/__init__.py` (empty file) |
| `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | `services/tape_runner/__init__.py` (empty file) |
| `93cea0fcaa0adaf2b6825942fe55f05cdfcca1a4419b16f43bb495267e8785b7` | 0 | `services/tape_runner/__main__.py` |
| `cd5e8071c6266c294a851896c6d07d23ab5ca0daf6e186184195364f1770dcc0` | 0 | `services/tape_runner/clock.py` |
| `d0305ec8b16aa81648cf8e531358327ac8a022b578f5a1c5aa8ece35d879be88` | 0 | `services/tape_runner/config.py` |
| `4fd03a7baefb6e3be92c6ae3f8d5c9298206907d60ccb2b5aff2fe8c90d6f5b3` | 0 | `services/tape_runner/gate.py` |
| `688f28fcafe81432a40ce7d83aa1392f6cdb5043c0f7ff6187e6b6e849aab628` | 0 | `services/tape_runner/install.sh` |
| `d8f3ee571debf856d65c89c137fa9b427d8aa41b9137dcdf9c55e8f3c5a5d98b` | 0 | `services/tape_runner/instruments.py` |
| `a51d6672950a67eb570660c65dfa2432e968c3c31ffa50e8b81a2ef17007a6d8` | 0 | `services/tape_runner/recorder.py` |
| `56423cfa90e9e7fa006f5a6a33049aa841d843986e919217e55d87aaf3d9e57a` | 0 | `services/tape_runner/requirements.txt` |
| `018929a02e55662601a6d58f3892865fbf3cd4af5638e7e2aebe77cec0215a2b` | 0 | `services/tape_runner/rollback.sh` |
| `1b242da54e2c526b3e9928b53b89c44457e9b5dbe2923e4f2c76fd9059ac82f1` | 0 | `services/tape_runner/segments.py` |
| `6224da5810650e48ef8b79d8d8743779ad3567588fc2050a7a49f2ae1b629451` | 0 | `services/tape_runner/serialize.py` |
| `9df7ba9a9bfef021cc00f33b3e3ae41fdca0addf2fe58ad689ad92772c909b87` | 0 | `services/tape_runner/session.py` |
| `9d12fb6bbb4fcbdadc749e3147b4986917c5728fb77fcfae3024b7a45dcf2a44` | 0 | `services/tape_runner/smoke.py` |
| `570e788649d5beb549b5763971d7c2347d03c65e088b6bba8a9fcd97af3453bc` | 0 | `services/tape_runner/special_sessions.json` |
| `452ee38f570872f0dd2114171bdf0eaa1f4cdcf6bb9b8482a39c755162ef5dc6` | 0 | `services/tape_runner/stats.py` |
| `e065c1f78b42da6fe3e3fc19a97fe390e500497ffad3160a2b911addefdc701a` | 0 | `services/tape_runner/sync_special_timers.sh` |
| `d10654587df7b4884be859f8db16143aad3dfd9ed52b5b17d8a78ccfd9cb1550` | 0 | `services/tape_runner/tape-runner.service` |
| `7ccc4fbeb2b0f261ebc19951bfcb6673bd5203e0b38cf1313dd1cab7fc091280` | 0 | `services/tape_runner/tape-runner.timer` |
| `8651d840c1d9b1dd7bc096c90f507c534df6fc1b916b0244b7eea56af118cf42` | 0 | `services/tape_runner/ticker_glue.py` |
| `8081803ad9a1ac2e68b47e2f0508f14f2b5638da5c49ced79d7336ab822cc8f3` | 0 | `services/tape_runner/uploader.py` |

The box check (plan section 4 step 6): after `git pull` of this commit, the same command must give these 22 member
hashes. The tar stream hash depends on the git version's tar writer as well as the content, so it is recorded but the
member hashes are the comparison. This section was written after `09367e5` and is not part of it.

## Not tested (plan section 10)

- Live Kite after 15:30 (packets from expiring contracts, the index during the closing auction, heartbeat cadence while
  one symbol is quiet).
- Real upload latency vs the live runner's lag.
- Memory and spool over 15:30-16:10 on the box.
- A full stall starting after 15:44:45 (not caught by design, the same edge as today's 15:30).
- The offline G3 / cycle / scoring treatment of 15:30-15:45 (out of scope; only that it is unchanged).
- `kite_callback`'s 15:45 login guard against a recorder that now runs to 15:55 (O-4).
- A future special session with a close after 15:40 (still refused by `process_day.py:203`; unchanged).
- Rollback during a live session.
- The late case with `seg_1535` / `seg_1540` available before 15:45:20 (the 07:39 late run made them available at 15:50 /
  15:55, after the runner's last cycle, so they were never read).
