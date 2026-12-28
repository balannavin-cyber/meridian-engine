<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum38_2026-12-28.md -->

# Q1-R access record, addendum 38 (Mon 28 Dec 2026, 09:43 IST). Reads on 28 Dec, a reserved day for NIFTY

## 1. Chain capture outage, 08:30 to 09:10 IST (entered after the reads; a live fault)

The operator received a chain warning at 08:34 IST and a runner failure at 08:40. Four reads were made on the box between 09:06 and 09:17 IST to find the cause. **These were made before this entry was written, because the market opened at 09:15.** Each returned times, exit codes and counts only:

| Read | Returned |
|---|---|
| `run_ingest.sh` END lines in `cron.log` | time, symbol, mode, exit code. 08:55 to 09:10 IST `rc=1`; 09:15 `rc=0`, both indices |
| Error names and HTTP codes in the last 400 lines | one count: `401`, 12 times |
| Schedule fields and log names of the six ingest lines; newest files in `logs` | times and file names |
| `pull_token_from_supabase.py`, filtered | `updated_at`, `atomic write OK`, `status=200` twice. **The script's probe prints the NIFTY last price; the filter in the command kept that line off the screen.** No price reached the chat |

Cause: the Dhan data API subscription had lapsed. The operator renewed it. No price, level or reading of 28 Dec was seen by the engine.

## 2. FX-12 open watch, morning window (addendum 37)

Reported by the fix lane at about 09:40 IST: 32 rows, statuses only. Futures: 09:15 CLOSED, 09:20 to 09:30 OK. Tape (cycle, label, wall): 09:15 to 09:25 CLOSED, 09:30 OK. No `grid_absent` above zero, no MISSING. **Outcome: as intended; no rollback.** The afternoon window is read after 15:42.

**Correction to addendum 37:** it quotes `valid_from` 01:13:41 UTC. The rules were applied, rolled back in error and applied again; the value in force is `2026-12-28 01:22:33.614429+00`.

## 3. Not a read of a reserved day

DIM-1 (08:24 IST) and DIM-1R read ET-1's and READ-2's files, which end on 26 Nov (NIFTY) and 30 Nov (SENSEX).
