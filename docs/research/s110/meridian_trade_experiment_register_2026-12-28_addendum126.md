<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-28_addendum126.md -->

# MERIDIAN TRADE experiment register, addendum 126 (Mon 28 Dec 2026, 09:43 IST). DIM-1R registered: P9 on four lines. Built, not run

**Operator, 09:37 IST: "go".** Not frozen. No run command is given before the operator writes "freeze".

| Item | Value |
|---|---|
| Question | Does DIM-1's one lead, P9, stand when whole weeks are dealt, inside each side alone, in each third of the window, and with any one week left out? |
| Kind | EXPLORATORY. One reading, already named. It cannot find a new lead |
| Definition | `docs/research/s110/meridian_trade_DIM1R_p9_recheck_v0.1_FOR_FREEZE_2026-12-28.md`, sha256 `26fef42aa1a266f80c8b7d9f9629a1d0a608acc15072a28c522e4b245c005dbf` |
| Runner | `run_dim1r.py` (`DIM1R-v1`), sha256 `642d557e9950ca83ad1df44e347d126ef4bbe89fc3fa45de1efa86873042860f` |
| Test | `tests/test_dim1r.py`, sha256 `46a9e14703ecabf9fd3f3007ecceb3c06cb32eb3c83a76ad5156fb70671c69c9`: `DIM1R PASS (4/4 cells; mutants caught 24/24)` in the engine's sandbox |
| Inputs | DIM-1's four files, by DIM-1's hashes, and `run_dim1.py` at `ebe5ef0b…a4f2ae`. No database, no reserved day |
| Lines | L1 at most 10 of 1,000 week deals as strong; L2 all four side figures below zero and 5 points or more; L3 all six thirds below zero; L4 every week-out row below zero on both and 5 points or more |
| Expectations | Six, in section 5 of the definition. The engine expects "weakened, on L1 alone" |
| Seed | 20261228 |

**What the result may be used for.** If P9 stands, the test on the older year is worth building (registered separately). If it fails L2, P9 is recorded as not told apart from the side sold in these weeks, and the older-year build is not started on its account. Either way P9 stays a lead and not a rule.
