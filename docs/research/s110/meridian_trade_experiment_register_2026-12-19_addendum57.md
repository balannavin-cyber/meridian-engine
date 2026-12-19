<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum57.md -->

# MERIDIAN TRADE experiment register, addendum 57: PM-1 stage 0 frozen

Engine lane, Sat 19 Dec 2026, written 16:28 IST. Nothing has been run.

| Item | Record |
|---|---|
| Review | PM-1 v0.1 approved in principle with twelve amendments (relayed by the operator 16:16 IST): 1 to 8 for stage 0, 9 to 12 for stages 1 and 2. Stage 0 to be frozen and run on its own; no database access until stage 1 is separately authorised |
| Frozen text | `docs/research/s110/meridian_trade_PM1_stage0_v0.2_FOR_FREEZE_2026-12-19.md`, sha256 `275899fc8fb8ddaf87dd0769ca408a0ceddaf4cdbfa3482143610684d95a840d` |
| Operator | 16:24 IST, quoting the engine's request for "freeze" for the stage 0 text: "freeze". **Recorded as the operator's freeze of PM-1 stage 0 v0.2 only** |
| Not frozen | `meridian_trade_PM1_stages1-2_v0.2_DRAFT_2026-12-19.md`. No database access is authorised |
| State at the freeze | No code written; nothing run. The nine expectations of section 8 stand as written |
| Code, written after the freeze | `run_pm1_stage0.py` and `tests/test_pm1_stage0.py`. Sandbox test: 7 of 7 cells, 14 of 14 planted defects. File only |

## Readings of the frozen text made in the code (none changes a definition)

- A level point, GB or Z may fall on a planned exit's own checkpoint; it then has an incremental holding value of zero. It may never fall on the checkpoint at which the stop fires.
- "Chances left" counts usable checkpoints strictly between the observation and the exit checkpoint.
- An EOS sits at the last stored checkpoint at or before 15:15 of that session and is valued at the last usable one from 15:00; later improvement and deterioration are measured from checkpoints after 15:15.
- "Sessions ahead" at an EOS is counted from the calendar of the stored path to expiry day, not from how long the position lived.
- "Followed by a stop at the next session's first quote": the position was stopped on a later day with no usable checkpoint on any later day before the stop.
- The margin history, named among the inputs, is not used: no stage 0 measure needs it.
- Calendar-matched comparison: timestamps are matched on the 5-minute grid; a fall is measured from the level at the position's entry and is zero if the index never went below it.
- The run checks itself: totals by side equal the record (side by side); every final result equals the stop arm's own figure computed by the earlier code; value plus incremental holding value equals the final result; 92 positions an index. If any fails, exit 1 and the tables are not to be used.
