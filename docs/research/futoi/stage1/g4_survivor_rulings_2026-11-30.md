<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/stage1/g4_survivor_rulings_2026-11-30.md -->
# FOI3: rulings on the 17 G4 survivors (lane review of 51eb78d, 30 Nov ~05:30 IST)

## The test applied

A mutant may be corrected (verdict A) only if, read from the code, the original substitution did not
produce the named defect. If the mutant was faithful and the guard missed it, the guard gets
strengthened (verdict B), whatever happens when a corrected mutant is run. Reshaping a mutant until
it fits what the guard happens to check is the failure this review exists to stop.

## Rulings

| # | Mutant | CC's verdict | Ruling |
|---|---|---|---|
| 1 | OFF-WRITES | A | **Accept.** The effective gate is in `runner.run_day`. The cli-level condition is a second line of defence, so mutating it alone is masked. |
| 2 | GATE-FAILS-CLOSED | C | **Accept.** Fail-open happens inside `core/trading_calendar_gate.py`, and nothing raises to the writer. This ties to the engine note that the gate fails open on any error. |
| 3 | LOT-INT-OF-TEXT | A | **Accept.** The name is literally `int('65.0')`. |
| 4 | COUNT-HARDCODED-3 | A, mutant becomes `rows[:3]` | **Reject.** `rows[:3]` is an ordering or selection defect, not "count fixed at 3". The faithful mutant forces the resolved count to 3 regardless of the data (e.g. `contracts_resolved` hardcoded to 3, or a resolver that always yields 3). If no G1 case has a number of eligible contracts other than 3, that is **B**: show which case can see it. The live `live-scripmaster-expired` case (2 per symbol) is a candidate; otherwise, a change request. |
| 5 | CRED-INTO-ENVIRON | A, rename the key | **Reject → B.** It survived because `DHAN_API_TOKEN` is already in the box's environment, and the guard only diffs key *names*. A real defect that overwrites an existing key would pass the same way. Change request: snapshot `dict(os.environ)` before and after, and require equality (keys **and** values). Keep the original mutant. |
| 6 | NO-FSYNC | A, re-target to the `_append_csv` fsync | **Accept the re-target**, but expect it to survive: the guard accepts *any* fsync call, and the heartbeat writer calls one every grid point. Pre-registered here as **B**: a change request to record the fd/path passed to `os.fsync`, and require one call for the CSV file. |
| 7 | CONFLICT-KEY-SYMBOL-TS | A | **Accept.** The defect is the conflict *target*; the original mutant changed the SET list. |
| 8 | SKIP-TIER-WIDENED | A, change the value to `"lock"` | **Reject → B.** The faithful mutant moves 42501 into the skip tier with its *own* category name. The defect is behavioural (the writer skips instead of stopping), and the guard only compares category strings. Change request: assert the tier (or the resulting action: latch written and stop) for 42501, not just the string. Keep the original mutant. |
| 9 | CHECK-DURING-SESSION | A, `check()` returns 0 unconditionally | **Reject → B.** `return 0` also removes the latch refusal, which is a different defect. The guard accepts any non-zero result, and a latch present in the same out-dir masks the removed clause. Change request: assert `rc_check == 2` (the session-alive code), or run this case in a fresh out-dir with no latch. Keep the original mutant. |
| 10 | HB-NOT-UPDATED | A, freeze all payload fields | **Accept, with a different mutant:** "the heartbeat is written only at the first grid point" (skip the `_write_heartbeat` call in `persist()` after the first point). That is the named defect. Freezing fields is a stand-in for it. |
| 11 | STOP-CLAUSE-MEMORY-ONLY | A, disable the latch check at the top of `run_day` | **Reject → B.** The new mutant is a different defect (the latch ignored at start). The named defect is "clause 3 of the *verdict* reads memory, not files", and the guard never reaches `_finalize_verdict`. Change request: drive X25 through to the verdict, with the latch on disk and no in-memory flag. Keep the original mutant. |
| 12 | DISTINCT-LTP-FROM-TALLY | B, change request | **Approve in principle.** The forced-exhausted second run reaches `_finalize_verdict`, which is the only place `distinct_ltp` is computed. Conditions: (a) build the bitmap the same way the runner does (not a hand-formatted `%095x` unless shown to round-trip through `runner._read` / union); (b) the mutant must compute distinct values *from what was sent* (the named tally), not a constant 1; (c) red-first: FAIL on the mutant, PASS clean. |
| 13 | CARRY-REPEATS | B | **Approved** (earlier). |
| 14 | MODEL-FROM-FILES | B | **Approved** (earlier). |
| 15 | CLOCK-ACCUMULATES | B | **Approved** (earlier). |
| 16 | LIVE-PW-IN-ARGV | → B | **Ruled** (earlier): check every captured argv. |
| 17 | HARDCODED-SECRET | → B | **Ruled** (earlier): scan the raw source text, including the two-constant form. |
| — | COUNT-ONLY-COMPARE | C | **Accepted.** |

## Tally

- **A accepted (mutant corrected):** 1, 3, 7, 10 (with its own mutant), and 6 (re-target, then B
  expected).
- **B (guard strengthened):**
  - in the G1-frozen file, by change request (approved here): 5, 6, 8, 9, 11, 12, 13, 14, and 4 if
    no existing case sees it;
  - in the live file, directly: 15, 16, 17.
- **C:** 2, COUNT-ONLY-COMPARE.

## Approval

The frozen-file change requests listed above are approved by the operator via this ruling. Each one
is applied as its own small diff, red-first against its mutant: it FAILS on the mutated copy and
PASSES on the clean copy. Every diff is recorded in `g4_survivors.md`.
