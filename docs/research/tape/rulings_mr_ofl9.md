<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/rulings_mr_ofl9.md -->
# MR-OFL9 rulings (Mon 2026-11-16 to Tue 2026-11-24)

Companion to `rulings_mr_ofl8.md` and `rulings_mr_ofl8_addendum_2026-11-15.md` (R8-A..R8-I). The three proposals the addendum left open (R8-J, R8-K, R8-L) were ruled by the operator in MR-OFL9 with "Go with your recco". Rulings are the operator's; the wording below is my record of what the proposal said at the time of ruling.

| Id | Ruling | Basis |
|---|---|---|
| R8-J (memory) | **Accepted.** `MemoryMax` 700M to **900M** in the 2b unit template (`MemorySwapMax=0`, `--rss-cap-mb 800`). Box flag-on criterion: peak RSS at or below 800 MB. Local criterion: flag-on peak working set within +100 MB of flag-off. The installed 2a unit keeps 700M until the 2b unit replaces it. | R8-G file-only day peak RSS 577.6 MB; the writer adds row batches; a `MemoryMax` kill is unconditional. |
| R8-K (latch write failure, L-j) | **Accepted as a known limit.** If the latch file cannot be written, the run continues, the writer stays stopped in memory, the sentinel and heartbeat `latch_write_failed` (with `cause`) are written, and a restart would write again. Runbook line (install note section 11, **not yet written**: see TD-OFL9-NEW-7): fix the disk or permission and read the heartbeat `cause` before any restart. The alternative (make `start()` honour the day sentinel) was not built. | Narrow failure (disk full or permission); the alternative adds mutants and a new x1. |
| R8-L (calibration margin) | **The R8-C 30 s bound for the largest re-emit stays; no widening for a write above 14,000 rows.** Added: in the calibration run, the 11,893-row 14:15 re-emit must write in **20.4 s or less**. I did not retain how 20.4 s was derived; confirm it against `2b_writer_plan.md` section 5 in OFL10 before the Saturday run. | Largest live re-emit seen 13,833 rows (2026-11-16); largest offline cycle re-emit 11,893 rows. |

## Other decisions recorded this session

| # | Decision | Date |
|---|---|---|
| D-9a | **Production box: no resize for now** (t3.small, 1,910 MB, no swap). Unused CC and tmux sessions on the production box are closed (stray `claude --resume` pid 960, 460 MB, removed). | OFL9 (operator) |
| D-9b | **When the advisor wants the engine stream to run something, the advisor gives the operator specific instructions for the engine stream.** Open-ended asks are not relayed. | OFL9 (operator) |
| D-9c | **The 2b unit is not installed before the Sunday gate run and cleanup.** Installing it earlier would let a manual start on Wed-Fri write live rows. Plan (`2b_writer_plan.md` section 12) as I stated it; not a separate operator ruling. | OFL9 |
| D-9d | **The 240 s bound (R8-C: lag + `wall_s`) and the 14:35 SENSEX `subscriptions` rebuild stay an open risk. No ruling, no loosening after a run.** | OFL9 |
| D-9e | Wed 2026-11-25 is a 2a (file-only) start day. No 2b run until the first live 2b day (earliest Mon 2026-11-30, under R8-D and R8-I). Plan as stated; not a separate operator ruling. | OFL9 |

## Unchanged (still binding)

R8-A..R8-I as in `rulings_mr_ofl8.md` and the addendum, including R8-D (stop rule on first write error) and R8-I (the stop latch carries across days, cleared only by `cli write-clear`, refused while the runner is alive, in no unit template).
