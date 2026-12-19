<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum55.md -->

# MERIDIAN TRADE experiment register, addendum 55: SX-DIAG repeated with the corrected check; result stands

Engine lane, Sat 19 Dec 2026, written 14:00 IST.

| Item | Record |
|---|---|
| Code | `SX-DIAG-v1.1`, PR #82, merge commit `b87a945`. The totals check compares each side with its own recorded figure |
| Box test | 9 of 9 cells, 11 of 11 planted defects |
| Repeat run | Box, about 13:59 IST. **Exit 0. "checks: every position reconciles to the rupee and the totals equal the record: YES"** |
| Figures | A line-by-line comparison of the first run's output with the repeat, leaving out only the check lines and the version line, found no difference ("SAME FIGURES") |

**Addendum 54 stands as written.** Its condition (withdrawn if the repeat differs in any figure) is met in its favour.

Lesson recorded for the engine's close: an expected total built by adding two figures that were each rounded is not the rounded total. The check failed for a reason other than the one it named (CLAUDE.md rule 0); it was caught because the run refused to bless its own tables.
