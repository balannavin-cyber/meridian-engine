<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-01.md -->
# Tape live 2b day record: Tue 2026-12-01 (second live 2b day)

Written Tue 2026-12-01 ~17:45 IST by the advisor (MR-OFL). Figures pasted by the operator from the production box (`ip-172-31-35-90`, t3.medium). Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, unit as installed 2026-11-30 (`--db-write --db-batch-rows 2000 --rss-cap-mb 800`, `MemoryMax=900M`). Companion: `tape_2b_gate_and_first_live_day_record_2026-11-30.md`.

## Result: PASS

- Kite token check on the retail box 06:33 IST: `PROFILE OK`.
- Manual start about 08:52 IST. Ended itself 15:45:46 IST: `Result=success`, exit 0, `NRestarts=0`, 27 min 6.726 s CPU.

| Measure | Value | Bound |
|---|---|---|
| Cycles | 84 (08:50 to 15:45): 76 `sent`, 8 `none` | |
| Rows sent, all four tables | 42,039 (2026-11-30: 128,433) | |
| Missed grid points / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 |
| Stop, sentinel, latch | none | |
| Slowest statement | 3.748 s at 14:25 | 5 s |
| Largest write | 8,385 rows at 15:30 in 6.804 s | 30 s |
| Slowest cycle `wall_s` | 54.925 s at 14:25 | lag + `wall_s` 240 s |
| Peak RSS | 502.6 MB | 800 MB |
| Lag | 20.0 s at three reads; 127.0 s on the 08:50 cycle (start at 08:52, start artefact; 128.9 s with `wall_s`) | |

- **Cycles over 240 s: 0.** No long rebuild-type cycle today (2026-11-30 had 153.5 s at 13:20).
- **Watch item: the 14:25 cycle.** 207 rows took 6.409 s to upload, with one statement at 3.748 s. Statement time did not follow row count (15:30 sent 8,385 rows with a 3.315 s slowest statement). Cause not read: server or network latency, or a lock wait under the 5 s `lock_timeout`. Margin to the 5 s gate bound is 1.25 s; the role's cancel is at 15 s. One instance; no ruled bound was crossed.

## Open (carried)

E-4 contract INSERT result; `/tape` page observation with live rows; cause of the 2026-11-30 13:20 cycle; R2 ruling on the read spec; file-only day records for 2026-11-23, 11-25, 11-26, 11-27.
