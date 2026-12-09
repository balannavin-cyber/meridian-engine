# L2 stage 2b: item 7a measures write cost, not chain wait (plan)

Status: PLAN APPROVED (operator, 2026-12-09) with the decisions in section 9; this text is updated to match them. Base:
`tape/live-l2` at `d1f9ba243a4c1882ea72f28d42ed93249887bec1` (equal to `tape-staging`).

Ruling (operator, 2026-12-09 07:03 IST): on drop bump cycles, item 7a (R8-D; replaced by R9-B, `L2_live_runner_plan.md` line 510)
compares `wall_s - chain_wait_s` instead of `wall_s`, and its running median uses the same measure. Everything else about 7a stays
as built.

Why: on 2026-12-07 the 15:05 cycle was a drop bump with `wall_s` 131.907 and `chain_wait_s` 99.309, because a SENSEX chain run
never became readable. The upload took 9.0 s, and 7a fired on the wait.

## 1. What the code does today (read at d1f9ba2)

### Where 7a is evaluated

`services/tape_live/dbwrite.py`:

- Constants, lines 50-57:
  - `REBUILD_TRIGGERS = ("late_segment", "subscriptions")`
  - `FROM_T_7A = tape_cycle.FIRST_T` (560 = 09:20)
  - `MIN_CYCLES_7A = 6`
  - `REL_EXCESS_7A = 1.0`
  - `MIN_EXCESS_S_7A = 30.0`
- History, line 327: `self.walls_seen = []`. It is set in `DbWriter.__init__` and is never persisted (`persist()` at line 400 returns
  only `write_skips` and `db_written`).
- The rule, `end_cycle(self, T, wall_s, lag, epoch_log)`, lines 526-541:
  - 528 (docstring): "walls_seen is the 7a window: wall_s of the cycles from FROM_T_7A on, in memory only (a restart starts it
    empty)."
  - 531-532: appends `wall_s` to `walls_seen` when `T >= FROM_T_7A`.
  - 533-535: overrun check, `lag + wall_s > OVERRUN_S`.
  - 536-537: the rule applies when the window holds at least 6 cycles and an epoch-log entry at `T` has a trigger not in
    `REBUILD_TRIGGERS`.
  - 538-541: `med = median(walls_seen)`, `excess = wall_s - med`. It stops `item_7a_drop_bump` when `excess > 1.0*med` and
    `excess > 30.0`.

### Where chain_wait_s is measured and recorded

`services/tape_live/live_runner.py`:

- 456-476 `_chain_wait(T)`: `t0 = perf_counter()` at 460, and at 473 `self.stats["chain_wait_s"] += perf_counter() - t0`. `_poll` is
  called only from here (line 466).
- 481 `_new_stats`: `chain_wait_s` is 0.0 for every cycle. Cycles outside `GRID_FIRST..GRID_LAST` never wait, so they stay 0.0.
- 518: `self.writer.end_cycle(T, time.perf_counter() - w0, self.last_lag, self.ld.epoch_log)`. The chain wait is not passed.
- 538: metrics row `"chain_wait_s": "%.3f" % s["chain_wait_s"]`. 533 writes `wall_s`, read later than the 518 value, after
  `_save_state`.

### The existing 7a tests (tests/test_tape_live.py)

- `_hand_7a(dbw)`, 4079-4114: hand-fed numbers, cases a, a2, b, b2, c, d, e, steady, non_drop, rebuild, sixth and early. These
  calls go straight to `end_cycle(T, s, 20.0, log)`, with no clock.
- `g_2b_stop`, 4117. Lines 4122-4124 return FAIL as soon as `_hand_7a` finds anything, so a mutant caught by hand-fed numbers costs
  seconds.
- 5i, 4188-4199: e2e on the epoch fixture, start 08:50, `slow` 60 s planted on the write scripts at 10:00, 10:50 and 14:35. It
  must stop at 14:35, the drop bump. The `slow` plant (`FakeWriteShell._apply`, 2955-2956) moves the perf clock inside the write
  call, which is after `_chain_wait`, so it lands in `wall_s` and not in `chain_wait_s`.
- 5j, 4200-4206: start 14:20, only 4 window cycles at 14:35, so no stop.

### The existing 7a mutants (tests/tape_live_mutants.py 273-280, guard live-2b-stop)

The catching case is the one the harness comment names. Gate 4 re-proves each one.

| Mutant | Patch | Caught by (`_hand_7a`) |
|---|---|---|
| M-W-7A-IGNORED | the rule is `if False` | c, sixth (and 5i) |
| M-W-7A-EARLY | `MIN_CYCLES_7A = 1` | early, e |
| M-W-7A-WINDOW-ALL | `FROM_T_7A = 0` | a, e |
| M-W-7A-COUNT-5 | `MIN_CYCLES_7A = 5` | e |
| M-W-7A-NO-REL | drops the relative clause | d |
| M-W-7A-NO-ABS | drops the 30 s clause | b, b2 |
| M-W-7A-OR | `and` becomes `or` | b, d |

### How the harness runs

- **One guard:** `python tests/test_tape_live.py --only live-2b-stop`. Line 41 is `--only`, a single guard name. The last line
  reads `TAPE LIVE GUARDS PASS (1/1)`.
- **All guards:** `python tests/test_tape_live.py`, ending `TAPE LIVE GUARDS PASS (35/35)`. Rule 23 refuses a run 08:30-15:45 IST
  on a weekday unless `TAPE_RULE23_OVERRIDE_R1=1` (test_tape_live.py lines 60-63).
- **Mutants:** `python tests/tape_live_mutants.py [--repeat N] [--only NAME]`. `--only` takes a single mutant name (line 442).
  Each rep runs the control of every selected guard first, then the selected mutants. So `--only X --repeat 5` runs 5 controls
  plus X five times. Today a subset is only possible as one invocation per mutant, and each invocation repeats the control.

## 2. Where the prompt and the code disagree

Each item says which version is built. Items 1 to 3 are approved as built; item 4 is decided as option C.

1. **Trigger: the prompt says "trigger drop"; the code says "a trigger not in REBUILD_TRIGGERS".** The writer produces exactly three
   triggers (`writer.py` 214 subscriptions, 233 late_segment, 340 drop), so the two are equal today. The code's form is deliberate:
   `L2_live_runner_plan.md` line 583 says the word scan of the 2a modules forbids the literal. **Keep as built.**
2. **The pinned rule leaves out R9-B's 30 s clause.** The prompt pins "flag when m(T) - median > median". The built rule is that AND
   `excess > MIN_EXCESS_S_7A` (30 s); that is R9-B, and M-W-7A-NO-ABS guards it. The prompt also says "everything else about item
   7a stays as built". **Keep the 30 s clause.** Without it, any drop bump cycle with a 1 s median stops on a 2 s cycle (`_hand_7a`
   case b). This overrules the pinned wording, and this sentence is the reason.
3. **The pinned rule takes the median of "all cycles so far"; the code's window starts at 09:20.** `FROM_T_7A` = 560, so pre-open
   cycles never enter the median or the 6-cycle count, and M-W-7A-WINDOW-ALL guards it. **Keep the 09:20 window.** "6 cycles so
   far" means 6 window cycles, the current one included, as built.
4. **Restart: decided, option C (operator, 2026-12-09).** The prompt's restart requirement is withdrawn. The history stays in
   memory only, as built (`dbwrite.py` 327, 528): a restart starts it empty, so after any restart 7a is silent for 6 cycles. No
   state.json key, no change to `persist()` or `start()`. The docstring at 528 changes only to say that the window holds m. Options
   A (state.json key) and B (rebuild from `live_metrics.csv`) are dropped, and with them the restart test T-R and the mutant
   M-W-7A-RESTART-EMPTY.

## 3. The change (services/tape_live only)

`dbwrite.py`:

- Add the module function `measure_7a(wall_s, chain_wait_s)`. It returns `max(0.0, wall_s - w)`, where `w` is 0.0 if `chain_wait_s`
  is None or `""`, else `float(chain_wait_s)`.
- Lines 52-53, the comment: name the measure `m = wall_s - chain_wait_s` and cite this ruling.
- Line 327: `walls_seen` becomes `m_seen`, a list of floats (m of each window cycle).
- `end_cycle(self, T, wall_s, lag, epoch_log, chain_wait_s=None)`:
  - The overrun check (533) keeps raw `wall_s`, unchanged.
  - `m = measure_7a(wall_s, chain_wait_s)` is appended to the window when `T >= FROM_T_7A`.
  - `med = median(m of the window)`, `excess = m - med`. The conditions, the stop, the reason, the latch and the sentinel are
    unchanged.
  - The default `None` keeps every existing positional caller on the old numbers. All `_hand_7a` cases have no wait, so they still
    mean what they meant.
- The docstring at 528 changes only to say that the window holds m (`wall_s - chain_wait_s`) of the cycles from FROM_T_7A on, in
  memory only (a restart starts it empty). `persist()` and `start()` are not touched; state.json is unchanged.

`live_runner.py` line 518: pass `chain_wait_s=self.stats["chain_wait_s"]`.

Unchanged: `METRIC_COLS`, the metrics row, heartbeat keys, `live/` files, every SQL text, `classify.py`, the offline modules,
`ddl.py`, the unit templates and the install note. With `--db-write` off the writer does not exist, so no code path changes.

Estimated size: dbwrite.py about +12 / -6 lines; live_runner.py 1 line.

## 4. Tests (tests/test_tape_live.py, inside guard live-2b-stop; no new guard)

### Hand-fed tests

A new function `_hand_7a_m(dbw)` sits beside `_hand_7a` and is called from `g_2b_stop` right after it, with the same early return.

- **Calling it on the old code.** Before the change, `end_cycle` has no `chain_wait_s` parameter. The test checks for it with
  `inspect.signature`:
  - If it is missing, the test calls the old positional form. The old code then applies its own rule, and the test fails on the
    stop decision, with no `TypeError` or crash.
  - The run prints which form it used.
- **The numbers.** Cycles are 5 minutes apart from 560 (09:20); lag is 20.0; the last cycle carries `[{"trigger": "drop"}]`. Each
  expectation below was computed by hand before any run, and each test prints both medians:

| Test | Prior 6 cycles (wall_s / chain_wait_s) | Bump (wall / wait) | m window, median, excess | New | Old |
|---|---|---|---|---|---|
| T-A (7 Dec) | 42, 44, 46, 48, 50, 45 / 13.3 each | 131.907 / 99.309 | m 28.7 30.7 32.7 34.7 36.7 31.7 32.598, med 32.598, excess 0 | no stop | wall med 46, excess 85.9: **stops** (red) |
| T-B (control) | same | 131.907 / 13.3 | m … 118.607, med 32.7, excess 85.907 > 32.7 and > 30 | **stops**, latch + sentinel | stops |
| T-C (median uses m) | 3 x (140 / 99), 3 x (45 / 13.3) | 110 / 13.3 | m 41 x3, 31.7 x3, 96.7, med 41, excess 55.7 > 41 and > 30 | **stops** | wall med 110, excess 0: no stop (red) |
| T-D (empty wait) | 6 x 1.0 / `""` and `None` mixed | 32.0 / `""`, and 31.0 / `None` | equals old cases c and b2 | 32.0 stops, 31.0 does not | the same (control) |
| T-D2 (clamp) | 6 x 1.0 / 0 | 32.0 / 40.0 (wait > wall) | m = 0, med 1.0: no stop | no stop | 32.0 stops (red) |

- **T-A and T-B** also check the effects, not only the decision. In T-A, `stopped` is None and no `WRITE_LATCH.json` or
  `WRITE_STOPPED` exists under the temp out dir. In T-B both are written.
- **Red-first expectation on the unchanged code:**
  - T-A, T-C and T-D2 fail, each on its stop decision.
  - T-B and T-D pass on both versions by design: T-B is the control that the rule still bites, and T-D is equality with the old rule.
  - The prompt's "show each failing" therefore applies to T-A and T-C (and T-D2); T-B and T-D are shown passing on old.
- **No flag before 6 cycles, and non-drop cycles:** the existing cases early, e, sixth, non_drop and rebuild stay unchanged and must
  keep passing.

### T-E (e2e: the runner passes the wait)

- Same day and start as 5i (epoch fixture, start 08:50), with no write `slow`.
- A `plant=` context wraps `LiveRunner._poll` so that, on the first poll of the 14:35 cycle, it adds 60 s to
  `rmods()[1].RUN.perf_offset`, the fake's perf clock. `_poll` is called only inside `_chain_wait` (line 466), so the 60 s lands in
  both `chain_wait_s` and `wall_s`.
- New code: no stop at 14:35, writes continue after 14:35, and `live_metrics.csv` at 14:35 shows `chain_wait_s >= 60`. The metrics
  check proves the plant landed where it should.
- Old code: it stops `item_7a_drop_bump` at 14:35 (red).
- 5i stays the e2e control that a slow write still stops.

## 5. Mutants (guard live-2b-stop)

| New mutant | Patch | Caught by |
|---|---|---|
| M-W-7A-WALL-BACK | the cycle's measure in the comparison is `wall_s` again; the window still holds m | T-A (131.907 - 32.598 > 30: stops) |
| M-W-7A-MEDIAN-WALL | the window holds `wall_s`; the cycle's measure is m | T-C (96.7 - 110 < 0: no stop) |
| M-W-7A-WAIT-ADDED | `wall_s + w` instead of `wall_s - w` | T-A (med 59.3, excess 171.9: stops) |
| M-W-7A-NO-EMPTY-ZERO | an empty or None wait gives m = 0 instead of w = 0 | T-D (all m 0, excess 0: the 32.0 case does not stop) |
| M-W-7A-WAIT-NOT-PASSED (added: Rule 0, the runner wiring) | live_runner 518 does not pass `chain_wait_s` | T-E |

A clamp mutant (no `max(0, ...)`) is **not proposed**. T-D2 does not tell it apart: with m = -8 the median is still 1.0 and the
excess is -9, so there is no stop either way. T-D2 proves only that the wait is subtracted. I found no history in which a negative m
changes the decision while the 6-cycle median holds (two negative entries out of seven leave the median on the ordinary cycles). A
negative m also never occurs on live data, because the wait is measured inside the cycle, so wall >= wait. The clamp is listed in
section 7 as asserted, not proven able to fail.

All seven existing 7a mutants stay; each still patches an anchor that exists after the change. The build re-checks every anchor with
the harness's own `MUTANT NOT APPLIED` test, and updates any anchor the change edits (lines 270-280 of the harness). An updated
anchor is listed in the report.

The header comment `# live-2b-stop (21)` (harness line 260) becomes the true count, 26 today and **31** after the change. The line
163 comment (134 over 12 guards) and the docstring line 12 (195, 61 + 134) are updated to match (139 over 12 guards, 200, 61 + 139).

### Counts

| | Guards | Mutants | live-2b-stop mutants |
|---|---|---|---|
| Before | 35 | 195 | 26 |
| After (option C, no clamp mutant) | 35 | **200** | **31** |

Python < 3.11 still skips 1 mutant (M-W-NUL-PASSES).

## 6. Gates on Local, in order

PowerShell. Logs go under `_l2_logs\` with Tee-Object (never `*>`). One heavy job at a time. Before each run:
`[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)` must be at least 1200.
`$env:TAPE_RULE23_OVERRIDE_R1 = "1"` is the operator's to set, as before; I do not set it.

| Gate | Command | PASS line |
|---|---|---|
| 1. Red first (tests added, services unchanged) | `python -B _l2_logs\7a_red.py 2>&1 \| Tee-Object _l2_logs\7a_g1_red_<stamp>.log`, a scratch script that loads the test module and prints each of T-A, T-B, T-C, T-D, T-D2 and T-E with want and got; then `python -B tests\test_tape_live.py --only live-2b-stop 2>&1 \| Tee-Object -Append …` | T-A, T-C, T-D2 and T-E FAIL, each naming its stop decision; T-B and T-D pass; no traceback |
| 2. New tests and the whole guard | `python -B tests\test_tape_live.py --only live-2b-stop 2>&1 \| Tee-Object _l2_logs\7a_g2_stop_<stamp>.log` | `TAPE LIVE GUARDS PASS (1/1)`, guard line naming the m rule |
| 3. All guards, once | `python -B tests\test_tape_live.py 2>&1 \| Tee-Object _l2_logs\7a_g3_guards_<stamp>.log` | `TAPE LIVE GUARDS PASS (35/35)` |
| 4. Every live-2b-stop mutant, x5 with its control | see the note below | `TAPE LIVE MUTANTS PASS (31/31 caught x5, 1/1 controls x5)` |
| 5. Flag-off byte identity | `python -B tests\test_tape_live.py --only live-2b-off 2>&1 \| Tee-Object _l2_logs\7a_g5_off_<stamp>.log` | `TAPE LIVE GUARDS PASS (1/1)`, the form-2 golden over 407 files. Also 5k inside live-2b-stop (`_same_outputs` against the flag-off run, gate 2) |

Gate 4 note:

- `--only` takes one name, so 31 mutants x5 would rerun the live-2b-stop control 155 times.
- The comma-separated `--only` is approved. In `tape_live_mutants.py`, `sel` becomes
  `[m for m in M if a.only is None or m[0] in a.only.split(",")]`. Evidence the build must show: with no `--only` and with one
  single name, the selected list equals today's, name for name (the old expression on the same `M`).
- Gate 4 is then one invocation:
  `python -B tests\tape_live_mutants.py --repeat 5 --only <the 31 names, comma-joined> 2>&1 | Tee-Object _l2_logs\7a_g4_mutants_<stamp>.log`
- Duration: 5 controls plus 155 mutant runs. A mutant caught by hand-fed numbers returns in seconds (the early return at 4122-4124).
  The others run the full guard until their cell fails. I time gate 2 and state the estimate before starting gate 4.

**Not run on Local:** the full 200-mutant x5 matrix. That runs on the production box tonight.

## 7. Not tested here, or asserted but not proven able to fail

- **The clamp `max(0, ...)`.** Kept, with T-D2. Unreachable on live data (wall >= wait), and no test can tell it from its absence.
  Asserted, not proven able to fail (operator decision 3).
- **A restart empties the 7a history** (option C, as built): after a same-day restart 7a is silent for 6 cycles. This is a stated
  limit, not a tested behaviour.
- **Real-time behaviour on the box.** On 2026-12-07 data, re-running the 15:05 cycle is not possible offline; T-A is the hand-fed
  stand-in.

### Wording-only edits outside services/ and tests/ (scope widened, operator decision 6)

Only these lines, wording only:

- `docs/tape/L2_live_runner_install.md` line 219: 7a compares `wall_s - chain_wait_s`.
- `docs/tape/L2_live_runner_plan.md` lines 510 and 614: the R9-B text and the guard-5 description name the measure.
- `tests/run_offline.sh` lines 216 and 220: the labels read 200 mutants.

## 8. Build order

1. Add the tests and the T-E plant. Run gate 1 on the unchanged services and save the log.
2. Make the change to `dbwrite.py` and `live_runner.py`.
3. Add the mutants, correct the counts, make the comma `--only` change, and make the wording-only edits.
4. Run gates 2, 3, 4 and 5, in that order.
5. Report: files and line counts, counts before and after, each gate's PASS line and log path, what was not tested, and
   `git diff --stat`. No commit, no push.

## 9. Operator decisions of 2026-12-09 ("plan approved")

1. Sections 2.1, 2.2, 2.3: keep as built.
2. Section 2.4: option C. The restart requirement is withdrawn. The history stays in memory only. No state.json key. T-R and
   M-W-7A-RESTART-EMPTY are dropped. The docstring says only that the window holds m.
3. No clamp mutant. The clamp and T-D2 stay. The clamp is listed in section 7 as asserted, not proven able to fail.
4. M-W-7A-WAIT-NOT-PASSED and T-E stay.
5. The comma-separated `--only` is approved; a single name and no `--only` must select exactly what they select today.
6. Scope widened, wording only: `tests/run_offline.sh` lines 216 and 220; `L2_live_runner_plan.md` lines 510 and 614;
   `L2_live_runner_install.md` line 219. No other line in those files.
7. Expected counts after: 35 guards, 200 mutants, live-2b-stop 31.

Names as built (two corrections to this text, no change of substance): the plan's T-D is the two cases T-D1 (32.0 with an empty
wait stops) and T-D2 (31.0 with no wait does not), and the clamp case that the plan calls T-D2 is T-D3 in the tests; the class that
holds `_poll` is `Runner` (`services/tape_live/live_runner.py` 214), not `LiveRunner`.
