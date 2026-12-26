<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_ofl_2026-12-09.md -->
# Engine (hub) → OFL lane, Wed 2026-12-09 07:05 IST

Self-contained. The engine is tracking this to completion; report back to the engine through the operator.

## H1. Item 7a measure: operator RULING (2026-12-09 07:03 IST)

**Ruling:** item 7a (the slow re-send stop, R8-D) compares **`wall_s − chain_wait_s`**, not `wall_s`, on `drop` bump
cycles. This is the candidate in your `tape_live_day_record_2026-12-07.md` ("Cause" section). Everything else about
item 7a stays as ruled: the factor, the running median, the latch, the sentinel.

**Why:** on 7 Dec the stop fired on a 99 s wait for a SENSEX chain run whose vendor reply carried spot 0 (engine T17).
The upload took 9.0 s. The rule was ruled to catch write cost (Q-1); the chain wait is not write cost. Since 7 Dec the
engine's chain loader takes the spot from the minute bars when the vendor sends 0 (F1, PR #20), so the
missing-run case should be rarer, but it is not impossible (no bar within 180 s means no run).

**Also decide and state in the build:** the running median that 7a compares against must use the same measure
(`wall_s − chain_wait_s`). If it still used `wall_s`, a long-wait day would raise the median and blunt the rule.

## What the engine needs, in order

1. **Build (CC, your lane's discipline):**
   - a red-first test that replays the 7 Dec 15:05 cycle (`wall_s` 131.907, `chain_wait_s` 99.309, a drop bump)
     and shows the old code stopping and the new code not stopping;
   - a test where a slow write with no chain wait still stops;
   - mutants, including one that puts `wall_s` back;
   - the full suite green.
2. **Box:**
   - **Window:** capture-path change, so **16:30–07:45 IST only**. Install tonight (Wed 9 Dec) so that the **Thu
     10 Dec SENSEX expiry** runs on it.
   - **Steps:** run the box suite; record the new code pin; the operator approves the pin before the timer's next
     08:50 start.
3. **Report to the engine:**
   - the commit sha(s);
   - the gate results (red-first, mutant count, suite);
   - the new pin;
   - the install time.
4. **Thu 10 Dec:** the day record, as usual, with a line on whether any cycle had `chain_wait_s` > 60 s and what 7a
   did on it.

## Not asked

No change to the latch, `write-clear`, the timer or the unit. The weekly `raw/` prune stays on its R10-C schedule
(next about Mon 14 Dec).
