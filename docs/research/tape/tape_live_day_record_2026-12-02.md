<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-02.md -->
# Tape live 2b day record: Wed 2026-12-02 (third live 2b day)

Written Wed 2026-12-02 ~17:00 IST by the advisor (MR-OFL); rebuild read added 17:02 IST. Figures pasted by the operator from the production box (`ip-172-31-35-90`, t3.medium). Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, unit as installed 2026-11-30. Companions: `tape_2b_gate_and_first_live_day_record_2026-11-30.md`, `tape_live_day_record_2026-12-01.md`.

## Result: PASS

- Kite token written on the retail box 08:20 IST (`tape 600 54`), `PROFILE OK`.
- Manual start about 08:52:45 IST. Ended itself 15:45:51 IST: `Result=success`, exit 0, `NRestarts=0`, 29 min 58.884 s CPU.

| Measure | Value | Bound |
|---|---|---|
| Cycles | 84 (08:50 to 15:45): 76 `sent`, 8 `none` | |
| Rows sent, all four tables | 139,820 (11-30: 128,433; 12-01: 42,039) | |
| Missed grid points / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 |
| Stop, sentinel, latch | none | |
| Slowest statement | 3.476 s (cycle not read) | 5 s |
| Largest write | 10,603 rows at 13:30 in 7.089 s | 30 s |
| Slowest cycle `wall_s` | 118.320 s at 12:05 (3,869 rows; upload 5.079 s) | lag + `wall_s` 240 s |
| Peak RSS | 552.4 MB | 800 MB |
| Lag | 20.0 s at the final read; 167.0 s on the 08:50 cycle (start artefact; 169.2 s with `wall_s`) | |

- **Cycles over 240 s: 0.** The 12:05 cycle is about 138 s with a 20 s lag.
- Three live 2b days so far: slowest statement 3.567, 3.748, 3.476 s; peak RSS 551.4, 502.6, 552.4 MB; slowest cycle 153.5, 54.9, 118.3 s. No write error, skip or stop on any day.

## Long cycles are full rebuilds (read 2026-12-02 16:58 IST from `live_metrics.csv`, cycles with `wall_s` > 100)

| Day | Cycle | `wall_s` | `rebuild_s` | `cpu_self_s` | `reemit_rows` |
|---|---|---|---|---|---|
| 2026-11-30 | 13:20 | 153.451 | 126.319 | 122.948 | 5,201 |
| 2026-12-02 | 12:05 | 118.320 | 92.033 | 88.907 | 3,621 |

- The rebuild is CPU-bound and accounts for the long cycle on both days; the database write is about 5 s of each. These are the **first live measurements of rebuild cost** with the engine running (offline 2026-11-06 at 14:35: `rebuild_s` 139.0, `wall_s` 156.1 to 169.9).
- Both stayed under 240 s with a 20 s lag (173 s and 138 s). Rebuild time grows with the day so far, so a rebuild late in the session is the case to watch (the 14:35 replay case). The 240 s risk (D-9d) is unchanged and not caused by the write path.
- Which trigger fired (late segment or new `subscriptions` file) was not read; `epoch_log` in the run manifest has it.

## Open (carried)

E-4 contract INSERT result; `/tape` page observation with live rows; the slow 207-row statement on 12-01 14:25; rebuild trigger on the two days; R2 ruling on the read spec; file-only day records for 2026-11-23, 11-25, 11-26, 11-27.
