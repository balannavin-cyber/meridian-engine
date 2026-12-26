<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-04.md -->
# Tape live 2b day record: Fri 2026-12-04 (fifth live 2b day; box CPU baseline with no CC)

Written Fri 2026-12-04 ~17:15 IST by the advisor (MR-OFL). Figures pasted by the operator from the production box (`ip-172-31-35-90`, t3.medium, 2 vCPU). Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, unit as installed 2026-11-30, timer start (R10-A).

## Result: PASS

- Timer start 08:50:00 IST, first cycle lag 20.0 s. Ended itself 15:45:47 IST: `Result=success`, exit 0, `NRestarts=0`.

| Measure | Value | Bound |
|---|---|---|
| Cycles | 84 (08:50 to 15:45): 76 `sent`, 8 `none` | |
| Rows sent, all four tables | 102,070 | |
| Missed grid points / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 |
| S3 errors, late segments | 0, 0 | |
| Stop, sentinel, latch | none | |
| Slowest statement | 3.414 s (14:05) | 5 s |
| Largest write | **15,057 rows at 15:35 in 8.515 s** (largest of the five days) | 30 s |
| Slowest cycle `wall_s` | 48.150 s at 15:15 | lag + `wall_s` 240 s |
| Full rebuilds | 0 | |
| Peak RSS | 522.4 MB | 800 MB |

- Recorder (retail box): not read today. The runner's 0 S3 errors, 0 late segments and 76 written cycles show the segments arrived.
- Five live days: slowest statement 3.567, 3.748, 3.476, 3.845, 3.414 s; peak RSS 551.4, 502.6, 552.4, 513.5, 522.4 MB. No write error, skip or stop on any day.

## Box CPU, whole session, with no Claude Code activity (operator's statement)

Logger: `vmstat -t 15`, 1,700 samples, 08:45 to 15:50 IST. \"Busy\" = 100 − idle, over both vCPUs (50 % = one full core).

| Measure | Value |
|---|---|
| Average busy | 19.2 % |
| Half-hour averages, 09:30 to 15:30 | 19.3 to 22.0 % (flat) |
| Samples over 50 % | 87 of 1,700 (5.1 %) |
| Samples over 80 % | 0 |
| Largest run queue | 9 |
| Largest steal | 6 % |

- Busiest moments: 12:27:20 to 12:28:05 (55 to 62 %, cause not read; not on a 5-minute mark), and about 35 to 65 s after 5-minute marks late in the day (14:36, 15:11, 15:16, 15:35, 15:40), which is the tape cycle running with the other 5-minute jobs.
- **This is the no-CC baseline.** With it, 2026-12-03 reads as: Claude Code work 09:45 to 10:25 added 6 to 8 s to each tape cycle (55 to 60 s against about 44 to 48 s today at later, heavier hours).
- **Credit note, not verified:** a t3.medium earns CPU credits at a baseline of 20 % per vCPU. The box averaged 19.2 % with no extra work, so it sits at about the baseline. The instance's credit mode and `CPUCreditBalance` were not read.
- For the engine lane: this and 2026-12-03 are tape-side inputs to the measurement that ruling S108-J clause 2 waits on. Whether the gamma V2 hook was on today was not confirmed here.

## Open (carried)

Credit mode and balance; what ran at 12:27; E-4 contract INSERT result; `/tape` page observation with live rows; the slow 207-row statement on 12-01 14:25; R2 ruling on the read spec; holiday handling for the timer; file-only day records for 2026-11-23, 11-25, 11-26, 11-27.
