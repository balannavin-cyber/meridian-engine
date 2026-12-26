# R8-G: file-only live day on the Phase B build, Mon 2026-11-16 (MR-OFL8)

Ruling: `rulings_mr_ofl8.md` R8-G (manual start 08:50-09:20 IST, unit at `56bf055`, `CPUQuota=100%`, `Nice=10`, `MemoryMax=700M`, timer disabled, no database write, no write credential). Box: `ip-172-31-35-90`. Companion: `tape_stage_2b_build_gate_record_2026-11-15.md`.

## Result: PASS (file-only)

- Pre-check (07:3x IST): `/opt/tape-live/56bf0558...`, timer disabled, service inactive, `Nice=10`, `CPUQuotaPerSecUSec=1s`, `MemoryMax=734003200`, env file `600 tapelive:tapelive`, 16 GB disk free, 1,428 MB memory available.
- Started manually 09:02:41 IST (03:32:41 UTC). Ended itself 15:45:51 IST: `Result=success`, `ExecMainStatus=0`, `NRestarts=0`, `ActiveState=inactive`, 32 min 13.8 s CPU consumed.
- First grid row 09:00 (a 09:02 start skips 08:55); 82 rows, 09:00 to 15:45.
- Errors 0, late segments 0, missed grid points 0, rebuilds 0 (so **no epoch bump occurred today: epoch-bump behaviour was not measured**).
- Cycle wall: median 37.1 s, max 58.6 s (Thursday 11-12 at `CPUQuota=50%`: median 54.1 s, max 85.9 s). `ready_lag_s` about 29 to 30 s late in the day, `db_s` about 13 s per chain read (2 calls).
- Re-emit (U lines re-sent each chain run, about every 10 min): **total 151,351 rows, largest single cycle 13,833 rows** (11-06 offline measurement: 104,822 total, largest 11,893; plan figure 8,796 per symbol).
- Peak RSS **577.6 MB** at the end of the day (Thursday max 453.7 MB; 11-06 Local flag-off 546.7 MB). It rose through the day: 529.2 MB at 14:50, 540.1 MB at 15:00.
- Memory at close: 1,448 MB available with the engine running.

## Consequences for the 2b gate (to rule)

1. **Memory.** File-only peak is already 577.6 MB against `MemoryMax=700M` (122 MB headroom) and against the advisor-stated box criterion of 600 MB for flag-on. The 2b writer (TableModel, withheld-row bookkeeping, statement text) adds memory, so flag-on will likely exceed 600 MB and could approach the cap. Proposed (operator to rule, R8-B amendment): raise `MemoryMax` for the 2b unit (900M proposed) and re-set the flag-on box criterion from the measured baseline (peak RSS at or below 800 MB proposed), then measure on Saturday calibration. Box total 1,910 MB; used 883 MB with the runner at 540 MB.
2. **Largest write.** 13,833 rows in one cycle; at R8-C (ii) 30 s the writer needs about 461 rows/s (11,893 rows was about 400 rows/s). The Saturday calibration and N choice must have margin above 14,000 rows.
3. **Cycle time.** File-only wall max 58.6 s plus the writer's time must stay within lag + wall_s of 240 s (R8-C); the writer's share is measured only on the box suite and the Saturday run.
4. Epoch bumps: still unmeasured live; the first measure will come on a day with a late segment or subscription change.
