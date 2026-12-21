<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum99.md -->

# MERIDIAN TRADE experiment register — addendum 99 (Mon 21 Dec 2026, 11:32 IST, read from the clock)

**OPEN-READ-1: frozen by the operator at 11:28 IST ("freeze"), text sha256 `b0c72c44eaa290c877ff3545c65ba195d1ca387dd7678eb87dfcd9b2b4014dfd`. Built and tested. Not run.**

## 1. The build

`run_openread1.py` (sha256 `bd81d350ae57a85ed0890e39f228d6370395218dceddb3cfb2c0d1a09e058a12`), `tests/test_openread1.py` (`7e7a9b0043cb37421052d62ab276282138e6f2aff67c651578373fc9705626df`): 3 cells pass; 45 of 45 planted faults caught. It refuses to run unless the definition and the registered entry file match their hashes, and refuses any reserved day or any day on or after an index's window end. No query aliases a column `t` (tested). It writes `runtime/s1/OPENREAD1-result.json`.

## 2. Choices made in the build, before any result (none changes the text)

1. **Stored-at times.** Pin and wall rows, basis rows and wall open interest use their own stored-at time. A gamma run's stored-at time is that of its strike rows, as READ-1 took it; a run with none is not used. Breadth and index price rows are taken by their own time, because no earlier script reads a stored-at time for them.
2. **Price at a run** is the last index price at or before the run's time.
3. **A wall strike that changed** between the first and last row counts as moved, whatever the size (strikes are discrete). Open interest is read only when the strike is the same first and last, at that strike and on that leg (calls on green, puts on red).
4. **The pin part** needs at least four rows, like every series under the size rule.
5. **Gamma** needs at least one run with a sign.
6. **Futures** take the class and the contract from the stored entry sheet (the same as ENTRY-1) and the basis of that contract at five-minute marks; with no basis reading the family says nothing.
7. **Breadth** starts at 09:20, as the entry sheet does.
8. **"Too few"** is fewer than 8 entries in the CARRY or the FADE group of an index.

## 3. What it cannot see

A row stored late and so left out is counted and printed, not examined. Breadth's reliability over the period is unverified (V-BRD). Rows per window are few (a run every five minutes gives about eight), so the size rule rests on about seven steps.
