<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum121.md -->

# MERIDIAN TRADE experiment register, addendum 121 (Thu 24 Dec 2026, 15:14 IST)

**ET-1 is frozen. Written before the run.**

Operator, 15:13 IST, quoting the engine's line "What I need now: the word 'freeze' for ET-1": "freeze".

| Item | Record |
|---|---|
| Definition | `meridian_trade_ET1_entry_time_map_v0.1_FOR_FREEZE_2026-12-24.md`, sha256 `b0337c83437dfa2cc3385fc3fd4d609e94b1697523c636c40914bb70ab67a601` |
| Code | `run_et1.py` (`ET1-v1`), `tests/test_et1.py`, on `main` `353e0ce` (PR #116, merged by the operator about 15:11 IST; verified identical to the engine's build) |
| Before the freeze | No figure of ET-1 had been produced on real data; it was tested on synthetic weeks only |
| When it runs | After 15:40 IST, outside the box rule's hours. No market-hours exception was asked for or given. Files only, under `ulimit -v 700000`, at lowest processor and disk priority, with a time limit, after a box reading |

Nothing in the text, its eight expectations or its code changes from here. The result is to be recorded against the expectations in the next addendum.

Also noted: the operator's check at 13:23 IST showed MP-1PM's log untouched by the mistaken command of 13:20 (written 11:38 IST, last line `all checks pass`, nothing running), as addendum 120 said.
