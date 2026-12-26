# Stage 2b writer: build gate record, steps 1-2, fix-up and R8-I (Local, Sat 2026-11-14 to Mon 2026-11-16)

Companions: `rulings_mr_ofl8.md` (R8-A..R8-G, R8-F), `rulings_mr_ofl8_addendum_2026-11-15.md` (R8-H, R8-I; R8-J/K/L proposals), `2b_writer_plan.md` (revision 2), `cc_prompt_tape_live_2b_writer.md`, `MR_OFL8_close_inputs.md`. Working tree: `C:\wt-tape-live`, branch `tape/live-l2` at `56bf055`, **nothing committed, nothing pushed, no database touched**. Build by CC (Sonnet) in auto mode, advisor-reviewed step by step.

## Results

| Step | Result | Evidence (Local `_l2_logs\`) |
|---|---|---|
| 1. Guards | **34/34 PASS**, one log, `EXIT=0` (33 from the plan, plus `live-2b-restart-withheld`) | `2b_step4_all_guards.log` |
| 1b. Old guards untouched | Yes: the only removed line in `tests/test_tape_live.py` is the end of the `GUARDS` list (now `+ GUARDS_2B`); flag-off outputs byte-identical to `56bf055` | stop report, Sat 15:01 IST |
| 2. Mutants x1 (173) | **173/173 caught, 34/34 controls**, `EXIT=0` (61 existing + 112 new). Sat 16:27 to 19:28:30 IST, about 3.03 h | `2b_mutants_x1_20261114_1626.log`, `.exit` |
| 2b. Fix-up (Sun) | Two crash-caught mutants (`QUOTE-NAIVE`, `STOP-ENDS-RUN`) now caught on their intended assertions (3p, 5k); guard 3o split into `3o-ts` and `3o-num`; `DUP-TEXT-KEY` repointed; new `M-W-DUP-TS-TEXT-KEY`. 174 mutants, 34 guards, 0 bad anchors | `2b_fixup_failtexts.log`, `2b_fixup_red_*.log` |
| 2c. Suite after fix-up | **34/34 PASS**, `EXIT=0` | `2b_fixup_all_guards.log` |
| 2d. x1 re-run, `live-2b-statements` (22) + `live-2b-stop` (21) | **43/43 caught, 43/43 controls, 0 MISSED, `EXIT=0`** (Sun 09:51 to before 13:11 IST) | `2b_x1_stmt_stop_20261115_0951.log`, `.exit` |
| 3. R8-I build (Sun 13:12 to Mon 04:52 IST) | Latch is the root file `WRITE_LATCH.json` (R8-I); `live-2b-latch` guard (35th); changed 5a-e, 5l, 5o, 5t, 5u, 3o; new 1h, 7n-7p. 15 new mutants each run `--only` against real code: **all 15 caught on their intended assertion, controls passing**; 4 re-anchored (STOP-NOT-LATCHED, SENTINEL-REMOVED, CLEAR-NOOP, CLEAR-WHILE-RUNNING). `CLEAR-DAY-ONLY` first caught by a crash (FileNotFoundError); guard fixed with `_bytes_of`, then caught on L-d's own assertion | `2b_r8i_red_*.log`, `2b_r8i_green1_*.log`, `2b_r8i_mut_new.log`, `2b_r8i_mut_dayonly.log` |
| 3b. L-j (latch write fails) | Case L-j red first on the old `_latch()` (rc 1, state error, no sentinel); fix: narrow `except OSError` in `_latch()` (writer stays stopped in memory, sentinel still written with `cause`, heartbeat reason `latch_write_failed`, runner continues); L-j green; `M-W-LATCH-FAIL-CRASHES` caught on L-j's own assertion. Counts **190 mutants / 35 guards / 0 bad anchors** (stated by hand before the check) | `2b_r8i_lj_red.log`, `2b_r8i_lj_green.log`, `2b_r8i_lj_mutant.log` |
| 3c. Full suite on the final tree | **35/35 PASS, `EXIT=0`** | `2b_r8i_full_suite_final_20261116_0402.log`, `2b_r8i_full_suite_lj_20261116_0453.log` |
| 4. Full x1 (190 + 35 controls), Mon 07:35 IST start | **190/190 caught, 35/35 controls, `EXIT=0`**; last line `TAPE LIVE MUTANTS PASS (190/190 caught x1, 35/35 controls x1)`. The one `MISSED` text match is the mutant id `M-W-MISSED-NO-STOP`, verdict CAUGHT (5g). Finished by 10:05 IST (about 2.5 h) | `2b_x1_full_20261116_0735.log`, `.exit` |
| 5. LF export (Mon) | `C:\wt-tape-live-lfexport`, **1,553 files** (CC's 1,554 was wrong); anchor check (EXPECT 190 / 35, fails on mismatch) passed; 35/35 suites and self-tests from the export passed. A stray `.pyc` came from `python -I` (ignores `PYTHONDONTWRITEBYTECODE`); CC removed it and used `python -B` | `2b_lfexport_suite_20261116_1013.log`, `2b_lfexport_suite2_20261116_1127.log` |
| 6. `--write fake` and peak compare | `--write none\|fake` added to `tape_live_runner_equal.py` (FakeWriteShell over FakeTable; W0-W4); `tape_live_peak_compare.py` (+100 MB criterion, INCONCLUSIVE if the replay set the peak; flag-on includes FakeTable memory, upper bound). Self-tests red then green; first green failed on labels (expected state turned every empty into NULL; fixed to follow the DDL's NOT NULL set); full suite after: PASS | `2b_wchk_red.log`, `2b_wchk_green.log`, `2b_wchk_full_suite_20261116_1107.log`, `2b_peakcmp_selftest.log` |
| 7. Slice smoke (Mon) | `--write fake --slice-from HH:MM` (runner only, W0-W4 only; a slice PASS is not a gate PASS). Red then green on the fixture. **Real slices NOT run** (Local at 1,198 MB free vs the 1,200 MB floor at 18:21) | `2b_slice_red.log`, `2b_slice_green.log` |

## Calibration (Local, measured)

- First x1 (173): controls about 100 s each, mutants about 43 s each, about 3.0 h for 173 + 34. Full x1 (190 + 35, `--repeat 1`, one call): about 2.5 h.
- A `--only` loop repeats each guard's control per id (about 3.3 min per id on the 2b guards); the single `--repeat 1` call is the efficient form.
- Local launch needs free memory at or above 1,200 MB; refusals at 1,185 MB (Mon 07:32) and 1,109 MB were handled by freeing memory; the floor was never lowered.

## Changes made during the build (all test-side or recorded in plan section 16)

- Empty field = NULL only in nullable columns (`label.reason`, `events.side` are NOT NULL and render `''`); engine to confirm the offline path stores `''` there.
- Grain-unique prediction simulates statement order against the model and the rest of the write set.
- Item 7a: a drop bump is an epoch-log trigger not in `REBUILD_TRIGGERS = ("late_segment", "subscriptions")`. A new rebuild trigger kind in `writer.py` would be read as a drop: keep the two in step.
- `write-clear` also resets `write_skips`; its process-alive test runs on POSIX only.
- Restart on a day that withheld rows: `db_withheld.csv` carries the token; the rebuild skips a row only if its grain and its token are both listed.
- Hand-fed 7a check `5i0` in `live-2b-stop`.
- R8-I test changes since the red run: `_copy_latch` (L-c byte copy), `_bytes_of`, `_OsShim` and `_latch_write_fails` (L-j), findings caps raised for display only. No assertion loosened, no fake changed.

## R8-I (stop latch across days): BUILT Mon 2026-11-16, gated by step 4

- Latch file `<out>/WRITE_LATCH.json` directly under `--out` (`/var/lib/tape-live`); atomic write (temp, fsync, replace) before the day sentinel; unreadable latch fails closed (`latch_unreadable`). `state.json` no longer carries `write_stop`; the day sentinel is an informational copy.
- Start-up with a latch: no write-role connection, no CHECK_SQL; file outputs continue; heartbeat `write` carries `latch_day` and `carried`.
- `write-clear`: `--day` optional; refuses if a runner on the latch day or later is alive (pid alive on POSIX; else a starting/cycling/waiting heartbeat younger than `CLEAR_STALE_S = 600`); on success renames the latch to `WRITE_LATCH.cleared.<utc>.json`, resets `write_skips`, logs the note. In no unit template.
- Test-only re-dated runs use `WRITE_LATCH.redate.json`; `write-clear --test-redate` clears only that one.
- **Known limit (R8-K proposal, operator to confirm):** if the latch file itself cannot be written, the run continues, the writer stays stopped in memory, the sentinel is written and the heartbeat says `latch_write_failed` with `cause`, but the latch is not on disk, so a restart would write again (`start()` reads only the root latch). Needs one line in install section 11 (added by CC; plan section 16 "Not tested" paragraph still stale).
- Asserted, not proven able to fail: the POSIX pid-alive refusal in `write-clear` (no mutant; runs on the box suite only).

## Box: R8-G file-only live day, Mon 2026-11-16 (box `ip-172-31-35-90`, `56bf055`): PASS

- Pre-check PASS: `/opt/tape-live/56bf0558...` present, timer disabled, service inactive, `Nice=10`, `CPUQuota=100%`, `MemoryMax=734003200`, env file `600 tapelive:tapelive`, 16 GB disk free, 1.4 GB memory available.
- Started manually 09:02:41 IST (03:32:41 UTC). Final: 82 rows, errors 0, peak RSS 577.6 MB, largest re-emit 13,833 rows. Full record in `tape_r8g_live_day_record_2026-11-16.md`.
- No database write, no write credential on the box. Retail box recorder: Kite token refreshed Mon 07:2x IST, `PROFILE OK`.

## Open

1. **R8-J memory** (operator ruling owed): proposed `MemoryMax` 900M, box peak RSS at or below 800 MB, Local flag-on within +100 MB of flag-off. The earlier 600 MB box criterion left 22.4 MB margin on the file-only day.
2. Real slices (11-06 ooo, 11-04 clean, from 14:00), then the 35-guard suite from the export plus both self-tests, then three real-day runs one at a time (Local floor 1,200 MB), then x5.
3. Engine confirmations owed: `''` in `label.reason` / `events.side`; engine-stream items in `rulings_mr_ofl8.md` section 6; `tape_w_password.py` with `TAPE_LIVE_W_DSN`.
4. Operator decisions: R8-K (latch-write-failure limit) and R8-L (calibration margin above 14,000 rows).
5. Plan section 16 "Not tested" paragraph is stale: CC to correct it.

## Order from here

Real slices -> suite from the export plus self-tests -> three real-day runs with the fake writer (11-04 clean, 11-05 clean, 11-06 out-of-order) with the memory criteria -> operator x5 matrix on Local (about 12-16 h, `--repeat 5`, 190 + 35 controls) -> commit on the operator's word only after x5 passes -> push `tape/*` to `tape-staging` on word -> box suite at the committed head (Python 3.10; re-measure a `live-2b-statements` run first, Q-op-17 trigger above about 50 s per run) -> install note section 11, `cli live --check`, `cli db-literal-check` -> Saturday calibration and operator cleanup (earliest Sat 2026-11-21) -> Sunday gate run -> cleanup before Monday -> first live 2b day under R8-D and R8-I (earliest Mon 2026-11-23; 11-24 is an exchange holiday).
