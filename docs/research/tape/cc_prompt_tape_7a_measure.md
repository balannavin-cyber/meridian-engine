<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/cc_prompt_tape_7a_measure.md -->
# CC prompt: item 7a measure = `wall_s − chain_wait_s` (MR-OFL, Wed 2026-12-09)

**For the operator, how to open CC on Local:** PowerShell, then `Set-Location C:\\wt-tape-live; claude -c`. The footer must show manual mode. At permission prompts answer with the option number only (never "don't ask again", never auto or accept-edits). Paste everything below the line.

---

You are working in `C:\\wt-tape-live` (Local, Windows), branch `tape/live-l2`. This is a small, ruled change to the stage 2b writer's stop rule. **Plan on Opus and STOP for review. Build on Sonnet only after the operator pastes "plan approved".**

## Ruling (operator, 2026-12-09 07:03 IST; source `claude/engine_to_ofl_2026-12-09.md`)

Item 7a (the slow re-send stop of R8-D, plan section 6) compares **`wall_s − chain_wait_s`**, not `wall_s`, on `drop` bump cycles. The running median it compares against uses the **same measure**. Everything else about item 7a stays as built: only cycles with an `epoch_log` trigger `drop` at T count; no flag before 6 cycles; evaluated after T's write; the factor (measure minus median greater than the median); the latch, the sentinel, the heartbeat reason `item_7a_drop_bump`, `write-clear`.

Why: on 2026-12-07 the 15:05 cycle was a drop bump cycle with `wall_s` 131.907 and `chain_wait_s` 99.309 (a SENSEX chain run that never became readable). The upload took 9.0 s. 7a fired on the wait, which is not write cost.

## Definitions to pin (overrule only with a reason in the plan)

- `m(T) = max(0, wall_s(T) − chain_wait_s(T))`, where an absent or empty `chain_wait_s` is 0.
- Rule: on a drop bump cycle T with at least 6 cycles so far, flag when `m(T) − median(m of all cycles so far, T included) > that median`.
- No new metrics column, no change to `METRIC_COLS`, heartbeat keys, file outputs or any SQL. With `--db-write` off, outputs stay byte-identical. With it on, files stay byte-identical; only the stop decision can differ.
- Whatever history 7a keeps in memory or in `state.json` for the median must hold `m`, and a same-day restart must reproduce the same decision as an uninterrupted run. Say in the plan exactly where the history lives today and what you change.

## 0. Housekeeping (print each PASS line; stop on any FAIL)

1. `git status --porcelain` : PASS empty, or only `?? _l2_logs/` (the untracked evidence-log folder). `git rev-parse HEAD` : PASS `d1f9ba243a4c1882ea72f28d42ed93249887bec1`. `git branch --show-current` : PASS `tape/live-l2`.
2. `git remote -v` and `git ls-remote tape-staging refs/heads/tape/live-l2` : quote both; PASS if the remote head equals local HEAD.
3. Read before designing, and quote file and line in the plan: where item 7a is evaluated, where `chain_wait_s` is measured and recorded, the guard and mutants that cover 7a today (`live-2b-stop` 5i and 5j and any others), and how the harness is invoked for one guard, for all guards, and for mutants with `--repeat`.

## 1. Plan (Opus): write `docs/tape/L2_7a_measure_plan.md`, then STOP

State: the lines to change; the new and changed tests; the new mutants; which existing mutants and guards are affected and why the counts move (guards and mutants before and after); the exact commands for each gate below; anything asserted but not proven able to fail. Do not edit code before approval.

## 2. Build (Sonnet), tester-first

**Red first.** Add the tests, run them against the unchanged code, and show each failing for the reason it names (not a crash, not an import error):

- **T-A (the 7 Dec cycle):** at least 6 ordinary prior cycles (`wall_s` 42 to 50, `chain_wait_s` about 13.3), then a drop bump cycle with `wall_s` 131.907 and `chain_wait_s` 99.309. Old code: stops with `item_7a_drop_bump`. New code: does not stop, the write continues, no latch, no sentinel.
- **T-B (a slow write still stops):** the same history, then a drop bump cycle with `wall_s` 131.907 and `chain_wait_s` 13.3. Stops with `item_7a_drop_bump`, latch and sentinel written. (Passes on old and new code; it is the control that the rule still bites.)
- **T-C (the median uses the same measure):** a history in which several prior cycles carried a 99 s chain wait, then a drop bump cycle that is slow with an ordinary wait. Must stop. Design it so that a median computed on raw `wall_s` would NOT stop; print both medians in the test output.
- **T-D (absent wait):** `chain_wait_s` empty on the cycle and in history is treated as 0; behaviour equals the old rule on such data.
- Keep 5j (no flag before 6 cycles) and the non-drop-cycle case passing unchanged.

**Then** make the change and show T-A, T-C, T-D passing and T-B still stopping.

**Mutants** (each must be CAUGHT 5 of 5 by a named test, control 5 of 5 pass). Names as built, prefix `M-W-7A-`:
- `M-W-7A-WALL-BACK`: the cycle's measure is `wall_s` again.
- `M-W-7A-MEDIAN-WALL`: the median is taken over `wall_s`.
- `M-W-7A-WAIT-ADDED`: the wait is added instead of subtracted.
- `M-W-7A-NO-EMPTY-ZERO`: an empty `chain_wait_s` is not treated as 0.
- `M-W-7A-WAIT-NOT-PASSED` (added by the plan): the runner does not pass `chain_wait_s` to `end_cycle`.
- Every existing 7a mutant stays caught; list them with their catching test.

## 3. Gates on Local (run in this order; `Tee-Object` for logs, never `*>`; one heavy job at a time; Local free-memory floor 1,200 MB; `TAPE_RULE23_OVERRIDE_R1=1` as the harness requires)

1. Red-first evidence (the failing run on unchanged code, saved to a log).
2. The new tests and the whole `live-2b-stop` guard: PASS.
3. **All guards, once:** PASS, with the count.
4. **The new mutants and every existing 7a mutant, x5 with controls:** all caught.
5. The flag-off byte-identity check the suite already has: PASS.

Do **not** run the full x5 mutant matrix on Local; it runs on the production box tonight. Say so in the report.

## 4. Report, then STOP

Print: files changed with line counts; guard and mutant counts before and after; each gate's PASS line and log path; what was not tested; `git diff --stat`. **Do not commit and do not push.** The operator commits by explicit path and pushes `tape/live-l2` to `tape-staging` on their own word.

## Rules (binding)

- No change outside `services/tape_live/`, `tests/` for this guard, and the plan doc. No edit to `classify.py`, the offline modules, `ddl.py`, the unit templates or the install note.
- `C:\\tape_data` is read-only. No network calls, no credentials, no database.
- `git stash`, never `git checkout -- .`. No amend, no force.
- If a line of this prompt conflicts with what the code shows, stop and report; do not guess.

---

## As run (added Wed 2026-12-09 ~10:55 IST, after the build; the prompt above is unchanged apart from the two corrections noted)

- Corrections made to the text above after it ran: housekeeping 1 now allows `?? _l2_logs/`; mutant names are the built `M-W-7A-*` names, with `M-W-7A-WAIT-NOT-PASSED` added by CC's plan.
- Result: commit `9d3b224263fe8ea94a82e179129883615fc302c0` (8 files, 419 insertions, 23 deletions), pushed to `tape-staging` and engine `origin`. Record: `tape_7a_build_record_2026-12-09.md`.
- Gate 4 as run on Local: 12 of the `live-2b-stop` mutants, once (not x5), with a 1,300 MB free-memory precondition; the first attempt at 31 mutants x5 died for lack of memory and gave no valid result. The full 200 x5 runs on the production box.
- CC wrote logs with `tee`, not `Tee-Object` (only its Bash tool was available).
- CC added a `Co-Authored-By: Claude Sonnet 5.5` trailer to the commit message.
