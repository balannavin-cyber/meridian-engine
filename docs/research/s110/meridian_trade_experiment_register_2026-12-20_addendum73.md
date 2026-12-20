# MERIDIAN TRADE experiment register — addendum 73 (Sun 20 Dec 2026, 17:56 IST, read from the clock)

**PM-1 stage 1 part 2 is itself built in two steps. Step 2a written, not yet run.**

Operator, 17:52 IST, on writing part 2: "lets go".

| Step | What | State |
|---|---|---|
| 2a — `run_pm1_stage1b.py` (this patch) | Section 4 A: the ENTRY-1 readings at every distinct moment, formed by the ENTRY-1 code itself (`run_read1_stage0.observe`) pointed at the checkpoint. Section 4 B: V2 net gamma sign and its agreement with the earlier stored figure. The expected move at the moment. Section 4 D **up to the premium test**: PUT, CALL or NO TRADE with the reason | written; test 4 cells, 13 planted faults |
| 2b — not written | A freshly quoted 0.30-delta spread at the moment and the premium test (which can only turn a PUT or CALL into NO TRADE); open interest and implied volatility at the wall; skew; V2 concentration; exposure by expiry | owed |

Why the split: the stored chain reader keeps calls only within 1 % of the index, so a fresh call spread cannot be quoted
from it; 2b needs its own wider read. Stage 1 stays incomplete, and stage 2 unfrozen, until 2b has run.

## Readings of the frozen text set before the run

1. **Time.** The reading is the one the ENTRY-1 code forms at the checkpoint (the first run at or after it within 10
   minutes, the run the position was valued on). It counts only if everything it used was stored by T + 5 minutes;
   otherwise LATE. **No step back is taken in this step** (part 1 stepped back up to three checkpoints).
2. **Breadth at a moment:** the latest row of the day from 09:20 at or before T + 5 minutes and no older than 30 minutes.
3. **The answer before the premium test** is computed by a short function that mirrors the frozen rules; at run time it
   is checked against `run_entry_apply.classify` on every stored entry of the registered sheet, and the run fails if
   one differs. A PUT or CALL at this step is a **candidate**, labelled "premium not yet tested".
4. No answer on the expiry day. GB and Z answers are reported apart.
5. The test replaces the database reader with a stand-in, so the real reader's path is first exercised on the box.
