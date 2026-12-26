<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-03.md -->
# Tape live 2b day record: Thu 2026-12-03 (fourth live 2b day; first timer start)

Written Fri 2026-12-04 ~06:35 IST by the advisor (MR-OFL); `rebuilds` read added 06:40 IST. Figures pasted by the operator from the production box (`ip-172-31-35-90`, t3.medium). Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, unit as installed 2026-11-30, timer enabled 2026-12-02 (R10-A).

## Result: PASS

- Kite token written on the retail box 08:46 IST, `PROFILE OK`.
- **Started by the timer at 08:50:00 IST** (journal `Dec 03 03:20:00` UTC). First cycle 08:50 with lag 20.0 s: no start artefact.
- Ended itself 15:45:47 IST: `Result=success`, exit 0, `NRestarts=0`, 30 min 13.761 s CPU.

| Measure | Value | Bound |
|---|---|---|
| Cycles | 84 (08:50 to 15:45): 76 `sent`, 8 `none` | |
| Rows sent, all four tables | 80,405 | |
| Missed grid points / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 |
| Stop, sentinel, latch | none | |
| Slowest statement | 3.845 s (cycle not read) | 5 s |
| Largest write | 8,585 rows at 15:25 in 6.569 s | 30 s |
| Slowest cycle `wall_s` | 60.528 s at 10:10 | lag + `wall_s` 240 s |
| Peak RSS | 513.5 MB | 800 MB |
| Full rebuilds | 0 | |

- **Cycles over 240 s: 0.** Slowest statement on the four live days: 3.567, 3.748, 3.476, 3.845 s. The margin to 5 s is 1.16 s at its smallest; no trend can be read from four values.

## Rebuild read (2026-12-04 06:29 IST; `rebuilds`, `late_segments` from `live_metrics.csv`)

| Day | Cycle | `wall_s` | `rebuilds` | `rebuild_s` | `late_segments` | `cpu_self_s` |
|---|---|---|---|---|---|---|
| 2026-11-30 | 13:20 | 153.451 | 1 | 126.319 | 0 | 122.948 |
| 2026-12-02 | 12:05 | 118.320 | 1 | 92.033 | 0 | 88.907 |
| 2026-12-03 | 09:45 to 10:25 (8 cycles) | 55.1 to 60.5 | 0 | 30.0 to 33.6 | 0 | 23.8 to 25.9 |

- **Confirmed:** the long cycles of 11-30 and 12-02 were full rebuilds (`rebuilds` = 1, one per day). This closes the correction below. `late_segments` is 0 on both, so by elimination the trigger was a new `subscriptions` file (the plan's other trigger); `epoch_log` was not read, so that is an inference.
- **Correction to `tape_live_day_record_2026-12-02.md`:** that record called them full rebuilds because `rebuild_s` was close to `wall_s`. `rebuild_s` is non-zero on ordinary cycles (about 20 s in the afternoon), so that ground was not sufficient. The conclusion is now supported by the `rebuilds` column instead.
- **2026-12-03, 09:45 to 10:25:** no rebuild. `rebuild_s` ran about 6 to 8 s above `cpu_self_s` for eight cycles, so the runner was waiting, most likely for CPU while another job ran on the box (2 vCPUs). Which job was not read. Effect: cycles of 55 to 60 s against about 48 s; no bound affected. Relevant to S108-J clause 2 (CPU-heavy jobs outside market hours).

## Open (carried)

E-4 contract INSERT result; `/tape` page observation with live rows; the slow 207-row statement on 12-01 14:25; what ran on the box 09:45 to 10:25 on 12-03; R2 ruling on the read spec; holiday handling for the timer; file-only day records for 2026-11-23, 11-25, 11-26, 11-27.
