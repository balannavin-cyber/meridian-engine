# Tape live runner: stage 2a record (Thu 2026-11-12, MR-OFL7; Phase B install and rehearsal added Sat 2026-11-14, MR-OFL8)

All figures below were pasted by the operator from the production box (`ssm-user@ip-172-31-35-90`, Python 3.10.12, clock UTC) unless marked otherwise.

## Code state
- Branch `tape/live-l2-fix` on `tape-staging` and on engine `origin`: head `88912ef53081092e49b12f06e908b69b42adc987`.
  - `821f36a` tests only: `FakeShell` parses any timestamp fraction width (the box's Python 3.10 rejected `.5`); strict-3.10 stand-in; mutant M-R-FAKE-TS-UNPADDED (48 mutants).
  - `d170a38` runtime fix plus tests: `live_sources.s3_last_modified_iso` (S3 `LastModified` `...000Z` normalised to `+00:00` before `fromisoformat`; 3.10 rejects a trailing Z); mutant M-R-S3-LM-NOT-NORMALISED (49 mutants).
  - `88912ef` docs only: install note step 2 archive list (+ `merdian_compute/cycle.py`, `gamma.py`, `pin.py`, `volatility.py`), unit template `StartLimitIntervalSec`/`StartLimitBurst` moved to `[Unit]`, install step 5 read-only role check.
- **Phase B (epochs, DB-shaped files) is committed as `56bf0558e53c59772a316688bb7219233f3466d5`**: two parents, `670ea84` and `88912ef`. Pushed to `tape-staging tape/live-l2` and engine `origin tape/live-l2`; not on `main`. 23 guards, 61 mutants. Gate evidence, including the box suite and the Python 3.10 guard run at `56bf055` (both PASS, Sat 2026-11-14): `tape_phase_b_gate_record_2026-11-13.md`. **Installed on the box Sat 2026-11-14** (section "Phase B on the box" below).

## Box evidence (stage 2a, `88912ef` line)
- Full suite on `821f36a`: exit 0, `OFFLINE PASS`, 21/21 guards, 48/48 mutants caught x5, 21/21 controls x5, only the `DEX_RECOMPUTE` line matches `fail`; elapsed 2:16:12, max RSS 336,940 kB.
- 21 guards alone on `88912ef`: `TAPE LIVE GUARDS PASS (21/21)`, `rc=0`, 4:51.79, 58,100 kB.
- Full suite on `88912ef` (run 16:13 to 19:09 IST 2026-11-12, verdict pasted Fri 04:32 IST): exit file 0, `TAPE LIVE GUARDS PASS (21/21)`, `TAPE LIVE MUTANTS PASS` (49/49 caught x5, 21/21 controls x5), `OFFLINE PASS`; only `DEX_RECOMPUTE PASS (11 ok, 2 observed, 0 failed)` matches `fail`; elapsed 2:56:17, max RSS 337,068 kB.

## Install (stage 2a)
- User `tapelive` (uid 997, no shell, no sudo); code exported to `/opt/tape-live/88912ef...` (root-owned; an earlier `/opt/tape-live/821f36a...` export is also still there); `/etc/tape-live/tape-live.env` (`tapelive:tapelive` 600, copied from the read-only DSN, never printed); `tape-live.service` installed, `tape-live.timer` installed and NOT enabled.
- Role `merdian_ro`: the runner's start-up check refused (`default_transaction_read_only` was off, write privilege on `gex_strike_snapshots` false). Engine-stream ruling R-2: `ALTER ROLE merdian_ro SET default_transaction_read_only = on` (applied 2026-11-12 ~04:30 IST); box check now `('merdian_ro', 'on', 'f')`, `CHECK PASS`.

## Defects the rehearsal and box surfaced (none visible in the Local suite)
1. Test fake psql timestamp width (fixed `821f36a`).
2. Install note export list missing four `merdian_compute` modules (fixed `88912ef`).
3. Unit `StartLimit*` keys in `[Service]` are ignored by systemd (fixed `88912ef`).
4. S3 `LastModified` `...000Z` crashed `fromisoformat` on 3.10 (runtime; fixed `d170a38`).
5. `merdian_ro` session default not read-only (database side, R-2).

## Rehearsal, 2026-11-06 replay with simulated clock (`88912ef`, Nice=10, CPUQuota=50%, MemoryMax=700M)
- Exit 0, 84 rows, all error counters 0, `missed_grid_points` 0.
- Cycle wall max **293.0 s** (grid 300 s); `cpu_self_s` max 136.5 s, so the heaviest cycle was bound by the 50% CPU quota.
- Peak RSS max 510.5 MB; `db_s` max 13.6 s; `s3_list_s` max 5.1 s; `rebuilds` max 1 per cycle.

## Live day, 2026-11-12, manual start 08:58 IST (engine live, `88912ef`)
- Runner started 03:28:26 UTC; grid points 08:55 to 15:45; 83 rows; ended itself `state: done`, `Result=success`, `ExecMainStatus=0`, `NRestarts=0`; errors, `late_segments`, `missed_grid_points`, `rebuilds` all 0.
- Wall: median 54.1 s, max 85.9 s (15:30). CPU: median 17.4 s, max 28.9 s. Peak RSS: median 374.5 MB, max 453.7 MB (box used 883 MB at 14:15, 272 MB after exit).
- Chain read: `db_s` median 13.0 s, max 14.2 s (2 calls per cycle); `ready_lag_s` min 33.2, median 36.3, max 51.8 s (75 rows).
- Segment arrival vs S3 `LastModified`: n 162, min 20.0, median 23.0, p95 26.0, max 29.0 s.
- Chain-run arrival vs run timestamp, steady state: n 148, min 33.2, median 39.8, p95 45.2, max 58.5 s. The first chain read happened at the 09:20 grid point and picked up the 08:30 to 09:15 IST runs in one catch-up read.
- Output files under `/var/lib/tape-live/2026-11-12/`.
- `InactiveEnterTimestamp` read `n/a` after exit (unexplained, harmless).

## Phase B on the box (Sat 2026-11-14, MR-OFL8; rulings R8-B)
- **Before:** service inactive, timer disabled, env file `600 tapelive:tapelive`, 17 GB disk free, 1,441 MB memory available.
- **Export (install note step 2):** `/opt/tape-live/56bf0558e53c59772a316688bb7219233f3466d5` from `~/wt-tape-live` at that HEAD; `IMPORT OK`; `services/tape_live/dbshape.py` present. The `821f36a` and `88912ef` exports are left in place.
- **Unit (step 4):** `/etc/systemd/system/tape-live.service` regenerated from the template with the SHA substituted and **`CPUQuota=50%` replaced by `CPUQuota=100%`** at install (`sed`); read back: `WorkingDirectory=/opt/tape-live/56bf055...`, `Nice=10`, `CPUQuota=100%`, `MemoryMax=700M`; timer still `disabled`, service `inactive`. Previous unit kept as `/etc/tape-live/tape-live.service.88912ef`. `systemd-analyze verify` printed warnings for three unrelated units only. **Deviation:** the repo template still says 50%; it is corrected in the 2b build (the 2b template carries 100%).
- **Runner check (step 5):** `CHECK PASS (environment, code sha, database role)`, exit status 0, 2.918 s.
- **Rehearsal (step 7), 2026-11-06, simulated clock, detached** (`systemd-run --unit=tape-live-rehearsal-56bf055`, `RemainAfterExit=yes`, Nice=10, **CPUQuota=100%**, MemoryMax=700M, MemorySwapMax=0, out `/var/lib/tape-live/rehearsal_56bf055`), launched 00:43 UTC (06:13 IST), file-only (no database write): `SubState=exited`, `Result=success`, `ExecMainStatus=0`; heartbeat `state: done`, last cycle 15:45, all six error counters 0.

| Measure | `88912ef` at 50% (2026-11-12) | `56bf055` at 100% (2026-11-14) |
|---|---|---|
| Rows | 84 | 84 (08:50 to 15:45) |
| `wall_s` max | 293.0 s | **156.1 s** at 14:35 (the `subscriptions` rebuild, 7,044 rows re-emitted) |
| `cpu_self_s` max | 136.5 s | 139.1 s at 14:35 (`rebuild_s` 139.0 s) |
| `wall_s` median | not recorded | 31.5 s |
| Next-slowest cycles | not recorded | 39.5 s (12:05), 38.9 s (14:20), 38.4 s (15:30), 38.3 s (15:25) |
| Cycles over 220 s / over 280 s | at least 1 over 280 s | 0 / 0 |
| Peak RSS max | 510.5 MB | **556.8 MB** (cap 700 MB) |
| `db_s` max | 13.6 s | 14.9 s at 15:15 (sum 955 s of the 2,608 s total wall) |
| `s3_list_s` max | 5.1 s | 3.8 s |
| `missed_grid_points`, `late_segments`, errors | 0 | 0, 0, none |
| Rebuild cycles | 1 | 1 (14:35) |

  - **Epoch bumps on the box equal the Local gate:** `epoch_log` 25 entries = NIFTY `drop` 8, SENSEX `drop` 16, SENSEX `subscriptions` 1. Total `reemit_rows` 104,822, equal to the Local clean/late figure. (Counts compared; the bump times were not compared entry by entry.)
  - **Largest re-emit in one cycle is 11,893 rows (14:15)**, larger than the 8,796 "largest single re-emit" in the Q-1 plan, which is a per-symbol, per-bump figure. A 2b cycle writes one transaction for both symbols, so the per-cycle figure is the one threshold R8-C (ii) (largest re-emit <= 30 s) applies to: about 400 rows/s is needed, not the plan's 290 rows/s. That two bumps fell in the 14:15 cycle is an inference from the metric, not read from `epoch_log`.
  - Against R8-C (i), file-only: lag + `wall_s` max = 20 + 156.1 = 176.1 s, under 240 s, leaving about 64 s for upserts in the heaviest cycle. The advisor predicted 140 to 150 s for that cycle; it measured 156.1 s.
  - **Memory is the tight margin:** 556.8 MB peak against the 700 MB cap, before the 2b writer's in-memory table model is added. To be measured in the 2b real-day runs and re-read on the box.
  - The transient unit stays `active (exited)` until stopped (`sudo systemctl stop tape-live-rehearsal-56bf055`).

## Not measured
- Live rebuild cost and live drop-triggered epoch bumps with the engine running (2026-11-12 had none; Phase B has not run a live day).
- Live-versus-offline equality for 2026-11-12 (needs Local).
- The rehearsal-versus-`cli replay` byte comparison of install note step 7 for the `56bf055` rehearsal (not run).

## Open (updated Sat 2026-11-14)
- **Closed:** CPUQuota (R8-B, applied in the unit); Phase B box suite and 3.10 guards; Phase B install and rehearsal.
- Whether Monday 2026-11-16 is a file-only live day on the Phase B build (manual start, timer stays disabled): operator's call.
- 2b writer build (plan `claude/2b_writer_plan.md`), then the upsert gate on a Saturday (R8-A, R8-C, R8-E), then stage 2b; rulings in `rulings_mr_ofl8.md`.
- `tape_w` password step with the engine stream (variable `TAPE_LIVE_W_DSN`), then V2, V3, V5 and the login proof.
- `.gitattributes` for the 28 CRLF blobs, Lovable `/tape` page update, R-D stage 2, R-H, merge of `tape/live-l2` to `main` by the operator.
