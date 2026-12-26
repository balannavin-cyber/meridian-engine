# MR-OFL8 rulings addendum (Sun 2026-11-15; updated Mon 2026-11-16)

Companion to `rulings_mr_ofl8.md` (R8-A..R8-G, R8-F table). Operator ruling Sun 2026-11-15 09:53 IST: "Go with your recco", on the two open decisions listed in the advisor's message of 09:51.

| Id | Ruling |
|---|---|
| R8-H (E-3, token remap) | **No second statement.** Remapped-token rows are handled by the grain_uq prediction: withheld, counted once per key per day, listed in `db_withheld.csv` (R8-F Q-op-4). A lone remap raises at `cycle.py:92` in the offline code, so the remap case in the gate fixture is a test-side plant at `LiveDay._db_rows`. The advisor's first recommendation (replace semantics in a second statement) is withdrawn. |
| R8-I (stop latch, R8-D (2) refined) | **The latch carries across days.** A stop on trading day D keeps database writes stopped on D+1 and later until the operator clears it by hand with `cli write-clear` (refused while the runner is alive, in no unit template). The runner keeps producing file outputs while stopped (R8-D (1) unchanged). **BUILT and gated at x1 on Mon 2026-11-16** (root file `<out>/WRITE_LATCH.json`; see the gate record). |

## Proposals awaiting the operator's ruling (Mon 2026-11-16; advisor's, not rulings)

| Id | Proposal | Basis |
|---|---|---|
| R8-J (memory) | `MemoryMax` 700M to 900M in the 2b unit template. Box flag-on criterion: peak RSS at or below 800 MB. Local criterion: flag-on peak working set within +100 MB of flag-off (stated earlier, never confirmed). | R8-G file-only day peak RSS 577.6 MB against the earlier 600 MB criterion (22.4 MB margin) and the 700M cap; the writer adds row batches on top. |
| R8-K (latch write failure, L-j) | Accept the known limit: if the latch file cannot be written the run continues, the writer stays stopped in memory, the sentinel and heartbeat `latch_write_failed` (with `cause`) are written, but a restart would write again. Install section 11 line: fix disk or permission and read `cause` before any restart. Alternative not built: `start()` also honours the day sentinel. | Narrow failure (disk full or permission); the alternative adds mutants and a new x1. |
| R8-L (calibration margin) | Decide the margin for a largest write above 14,000 rows (about 461 rows/s for R8-C's 30 s). | Largest re-emit seen 13,833 rows (11-16 live day), 98.8% of the 14,000 figure. |

## Still open

Engine stream: `tape_w_password.py` (attachment not visible to the advisor), the "Read 1" SQL result, cleanup SQL, E-1/E-2/E-4 reads, E-6 comment, the `''` confirmation for `label.reason` and `events.side`. Real slices and real-day runs on Local; x5; commit.
