<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-23_addendum113.md -->

# MERIDIAN TRADE experiment register, addendum 113: MP-1 frozen; run allowed in market hours

Engine lane, Wed 23 Dec 2026. Clock read 09:47 IST before writing. Not yet in git.

## 1. The freeze

| Item | Record |
|---|---|
| Text | `claude/meridian_trade_MP1_managed_position_v0.1_FOR_FREEZE_2026-12-22.md`, sha256 `3fa8a6704e5167ed45a929c38d06e343142501075bc262cc30df0d98cf8d871a` |
| Code | `run_mp1.py` (`MP1-v1 (definition v0.1)`), `tests/test_mp1.py`, in `s110_mp1.patch`, sha256 `490C71ACBDA9A2AAC0BD7EBFD7EDC1189C463674C0237CD476249361EF85797E` |
| Frozen | Operator, in his own word: "Freeze.", message sent 09:47 IST, Wed 23 Dec 2026 |
| Before the freeze | Built and tested only (sandbox `MP1 PASS (4/4 cells; mutants caught 32/32)`); a dry run on planted weeks. No run on stored data, no result seen |
| Base | `main` is now `668a5a2` (PR #107, the fix lane's calendar change). The MP-1 commit applied on it in the sandbox: MP-1 test and the calendar test both pass |

The nine expectations and the arms stand as written in addendum 112 and the frozen text. Nothing in them is changed by this addendum.

## 2. Ruling: this run may go in market hours

| Item | Record |
|---|---|
| Rule | No test or research run on the production box 08:30 to 15:40 IST on trading days |
| Exception | Operator, 09:47 IST 23 Dec: "Lets check resource usage and run it with some checks during markethours" |
| Scope | The MP-1 test and run only, today |
| Conditions set by the engine | A resource reading before the start, with stop lines; `ulimit -v 700000`; lowest CPU and disk priority; a 20-minute time limit that ends the job; the start placed just after a 5-minute cycle; resource readings during and after |
| What the run touches | Files only: `runtime/s1/S1-paths-NIFTY.json`, `runtime/s1/S1-paths-SENSEX.json`, `docs/research/margin/stage4/L1_position_days.csv`. No database read or write. No reserved index-day is read (the stored paths end inside the research windows) |

## 3. Owed

The result, scored against the nine expectations, in addendum 114.
