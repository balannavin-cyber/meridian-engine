<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-08.md -->
# Tape live 2b day record: Tue 2026-12-08 (seventh live 2b day; first day after the latch clear)

Written Tue 2026-12-08 ~17:55 IST by the advisor (MR-OFL). Figures pasted by the operator from the production box (`ip-172-31-35-90`). Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, unit as installed 2026-11-30, timer start.

## Result: PASS

- Timer start 08:50:01 IST; no latch file at start (the 2026-12-07 clear held). Write `sent` from the open (read at 09:35). Ended itself 15:45:46 IST: `Result=success`, exit 0, `NRestarts=0`.

| Measure | Value | Bound |
|---|---|---|
| Cycles | 84 (08:50 to 15:45): 76 `sent`, 8 `none`, 0 `stopped` | |
| Rows sent, all four tables | 116,305 | |
| Missed grid points / write errors / errors / skips | 0 / 0 / 0 / 0 | 0 |
| Stop, sentinel, latch | none | |
| Slowest statement | 3.545 s (cycle not read) | 5 s |
| Largest write | 12,516 rows at 14:20 in 7.969 s | 30 s |
| Slowest cycle `wall_s` | 49.138 s at 14:20 | lag + `wall_s` 240 s |
| Full rebuilds | 0 | |
| Cycles with a chain wait over 60 s | 0 (ordinary wait about 13 s) | |
| Peak RSS | 526.6 MB | 800 MB |

- Seven live days: six with no stop; one stop (2026-12-07, item 7a on a chain wait, see that day's record). Slowest statement over the seven days 3.845 s.
- The item 7a measure is unchanged; the exposure described in the 2026-12-07 record stands. Operator ruling on it not yet given.

## Open (carried)

Ruling on the item 7a measure; R2 ruling on the read spec; weekly `raw/` prune under R10-C (next due about Mon 2026-12-14; 2026-12-03, 12-04, 12-07, 12-08 `raw/` on the box now); E-4 contract INSERT result; `/tape` page observation with live rows; holiday handling for the timer; file-only day records for 2026-11-23, 11-25, 11-26, 11-27.
