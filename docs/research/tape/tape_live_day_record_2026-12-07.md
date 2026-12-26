<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_live_day_record_2026-12-07.md -->
# Tape live 2b day record: Mon 2026-12-07 (sixth live 2b day): WRITE STOPPED at 15:05; latch cleared 16:38

Written Mon 2026-12-07 ~16:35 IST by the advisor (MR-OFL); follow-up added 16:45 IST. Figures pasted by the operator from the production box (`ip-172-31-35-90`) and the engine SQL editor. Code `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, unit as installed 2026-11-30, timer start.

## Result

- **Runner: PASS.** Timer start 08:50:01 IST, exit 0 at 15:45:48, `NRestarts=0`, 84 cycles, 0 missed grid points, 0 errors, 0 write errors, 0 skips, 0 full rebuilds, peak RSS 533.7 MB.
- **Database write: STOPPED at the 15:05 cycle by the stop rule** (R8-D, item 7a on a `drop` bump cycle). 69 cycles `sent` (through 15:05), 9 `stopped` (15:05 flagged after its write; 15:10 to 15:45 not written), 6 `none`. 94,156 rows sent. Slowest statement 3.419 s. Largest write 12,799 rows at 14:40 in 8.275 s.
- **Latch as set:** `/var/lib/tape-live/WRITE_LATCH.json` = `{\"at\": 905, \"category\": \"item_7a\", \"day\": \"2026-12-07\", \"reason\": \"item_7a_drop_bump\", \"set_utc\": \"2026-12-07T09:37:31Z\"}`; sentinel `2026-12-07/WRITE_STOPPED` present.

## Cause: the runner waited for a SENSEX chain run that did not exist; the write was normal

| Cycle | `wall_s` | `cpu_self_s` | `db_s` / calls | `chain_wait_s` | ready lag NIFTY / SENSEX | upload `up_proc_s` | `reemit_rows` |
|---|---|---|---|---|---|---|---|
| 14:45 to 15:00 | 42.5 to 49.6 | 19.3 to 21.1 | 13.2 to 13.7 / 2 | 13.2 to 13.7 | 28 to 29 / 28 to 29 | 4.9 to 9.7 | 0 to 7,459 |
| **15:05** | **131.907** | 19.150 | 39.071 / 6 | **99.309** | 29.2 / **blank** | 9.048 | 6,029 |
| 15:10 | 39.512 | 20.963 | 13.324 / 2 | 13.331 | 29.0 / 29.0 | 0 | 0 |
| 15:15 to 15:30 (4 cycles) | 122.2 to 123.3 | 19.1 to 19.9 | 38.6 to 39.1 / 6 | 98.8 to 99.4 | 28.5 to 29.4 / **blank** | 0 | 0 |

- On five cycles (15:05, 15:15, 15:20, 15:25, 15:30) the chain read made 6 calls and waited about 99 s, with the SENSEX ready lag blank. NIFTY was normal. The heartbeat's `chain_timeout` counter stayed 0.
- **Confirmed in the database (operator, 16:38):** `gex_strike_snapshots`, 14:55 to 15:40 IST: NIFTY 9 runs, SENSEX 4 runs.
- **Engine lane's answer (S110, T17; relayed by the operator):** the SENSEX chain runs for those five grid points were present and on time with the right `ts` and both expiries, but the vendor's option-chain reply carried spot = 0.0 on every leg. The gamma step rejected them, so no `gex_strike_snapshots` rows exist for those runs. 15:10, 15:35 and 15:40 were normal.
- The 15:05 cycle was also a `drop` bump cycle (6,029 rows re-sent). Its `wall_s` of 131.9 s exceeded twice the running median, so item 7a fired. The upload took 9.0 s and the runner's CPU 19.2 s, both ordinary.
- **So the rule fired as built, on slowness that was not write cost.** Item 7a was ruled to catch a re-emit that slows a cycle (Q-1). As built it compares `wall_s`, which includes the chain wait. Candidate change (needs an operator ruling, a CC build with guards and mutants, a box suite and a new code pin): compare `wall_s − chain_wait_s` on drop bump cycles. Not changed.

## Latch cleared by the operator (Mon 2026-12-07 16:38 IST)

`cli write-clear --day 2026-12-07 --out /var/lib/tape-live --note \"item_7a at 15:05 on 2026-12-07 was a 99 s SENSEX chain wait, not write cost (upload 9.0 s); cleared by operator\"`, run as `tapelive` with the runner inactive: `write latch cleared (day 2026-12-07)`, exit 0; `WRITE_LATCH.json` absent afterwards. First use of `write-clear` on the box. The next timer start writes again.

## Effects and exposure

- `tape_live_*` for 2026-12-07 hold cycles through 15:05 only. 15:10 to 15:45 exist in the box files (`live/`), including the labels. `tape_w` can write only `trading_day = today`, so there is no later backfill path.
- **It can recur.** Any cycle where a chain run for one symbol is missing costs about 99 s of wait. If that cycle is also a `drop` bump cycle, item 7a stops the write for the rest of the day. Drop bumps are frequent (24 on the 2026-11-06 replay day), so a run of missing chain runs is likely to meet one.

## Also today

- Disk prune under R10-C at ~16:20 IST: 13 `raw/` folders deleted after the S3 count check (9 day folders 2026-11-12 to 12-02, 4 test folders), 2026-12-03, 12-04 and today kept. Free space 5,536 MB to 13,071 MB (82 % to 56 % used).

## Open

Ruling on the item 7a measure; plus the carried items in `tape_live_day_record_2026-12-04.md`.
