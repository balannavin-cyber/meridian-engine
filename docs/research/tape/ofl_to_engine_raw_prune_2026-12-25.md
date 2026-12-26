<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_to_engine_raw_prune_2026-12-25.md -->
# OFL to Engine (hub): production-box `raw/` prune and standing step, Fri 2026-12-25 ~07:50 IST

Answers the engine's request of Thu 24 Dec 21:41 IST (disk 88 %, `/var/lib/tape-live` 11 GB). Ruling applied: **R10-C** (`claude/ofl/rulings_mr_ofl10.md`): only `raw/`, the runner's downloaded copies of the S3 segments, may be deleted, after an S3 check; all results stay. All commands were run by the operator on `ssm-user@ip-172-31-35-90`. Box output showed counts and sizes only; names and sizes were shown only for SENSEX 18 Dec, a free day.

## Result

| | |
|---|---|
| Days cleared | **16**: 2026-12-03, 04, 07, 08, 09, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24 |
| Days failing the S3 check (kept) | **0** |
| Space freed | **9,305 MB** |
| Disk after | **56 %** (`/dev/root` 29G, 17G used, 13G free); was 88 % (3.8 G free) |
| 24 Dec | included: `tape-live` inactive, `Result=success`, exit 10:15:50 UTC (15:45:50 IST) |
| When | 07:46:41 IST Fri 25 Dec (exchange holiday; runner inactive) |

The other day folders (12 Nov to 2 Dec) had no `raw/` left; it was deleted at the 7 Dec prune.

## The S3 check (stricter than R10-C's count)

For each day and each `raw/` subfolder (`NIFTY`, `SENSEX`, `session`), **every box file must exist in S3 under the same file name with the same byte size**, and the box must hold at least one file. If any file fails, or the S3 listing fails, the whole day is kept.

- One `aws s3 ls` per prefix, for `<SYMBOL>/<day>/` and `session/<day>/`, using the instance role.
- Box layout found: `raw/<SYMBOL>/<day>/seg_HHMM.ndjson.gz`, with an extra date folder.
- The first dry run compared paths, so it kept all 16 days (every file "bad", while the counts agreed). It was fixed to compare the bare file name, still with byte size. The second dry run passed all 16 days with `bad=0`.
- Per day, S3 held as many segment objects as the box or more: box 81–83 per symbol, S3 81–85. `session/` on the box held 2 files and S3 held 4.

Output lines carry counts only (for example `NIFTY:box=82,s3=84,bad=0`). No reserved index-day's file names or contents were printed.

## Standing step (installed 07:47 IST)

- **Script:** `/usr/local/sbin/tape-live-raw-prune.sh`. It does a dry run unless given `--go`. It deletes only `<day>/raw`, only after the check above. It skips everything while `tape-live` is active. It skips today unless the runner has ended `success` today. It appends one line per day plus a `SUMMARY` line to `/var/log/tape-live-raw-prune.log`.
- **Units:** `tape-live-raw-prune.service` (oneshot, `--go`, `Nice=10`, as root) and `tape-live-raw-prune.timer`, set `OnCalendar=Mon..Fri *-*-* 16:30:00 Asia/Kolkata` and `Persistent=false`. Enabled; next run Fri 25 Dec 11:00 UTC (16:30 IST).
  - On a holiday it finds nothing new to clear.
  - The `systemd-analyze verify` warnings came from other units (`snapd`, `oauth2-proxy`), not these two.
- **Day record:** each tape-live day record now carries the last two lines of `/var/log/tape-live-raw-prune.log` (the day's clear line and the summary with disk %).
- **Not in git yet.** The script and the two unit files go into the tape repo with this lane's records, as files to install; their content is in this lane's chat record.

## Why it was not running since 7 Dec

R10-C was set as a **weekly prune done by hand**: S3 count check, runner inactive, keep the newest days. The first one ran on 7 Dec (13 folders; 82 % to 56 %). The next was due about Mon 14 Dec and stayed on this lane's owed list, but it was never done, and no standing job was ever built for it. That is the lane's miss. The timer above replaces the manual step.

## Left as they were, and whether any may go

| Item | Size | View |
|---|---|---|
| `WRITE_LATCH.cleared.20261207T105701Z.json` | 4 KB | **Keep**: the audit record of the 7 Dec latch clear (R8-I). |
| `write_clear.log` | 4 KB | **Keep**: same audit trail. |
| `cal_20261128` | 54 MB | Calibration run of 28 Nov. May go only if the engine rules that its record (N = 2000 from the 28 Nov calibration) is held in git. It frees 54 MB, so it is not needed now. |
| `gate_20261128` | 54 MB | Gate run of 28 Nov; same condition as above. |
| `rehearsal_56bf055` | 54 MB | Rehearsal on that commit; same condition. |
| `rehearsal` | 7.8 MB | Earlier rehearsal; same condition. |

Together about 170 MB. None was touched. A removal needs the engine's or the operator's ruling.

## Not done

Nothing else under `/var/lib/tape-live` was changed. Results, `live/`, `live_metrics.csv`, `heartbeat.json`, `state.json` and `arrival_log.csv` all stay. Nothing on the retail box was touched.
