# MR-OFL1 - T0.1 afternoon run list (after 15:45 IST, Tue 2026-11-03)

Copy of `docs/tape/T0_1_afternoon.md` at `staging/tape/t0-1` head `1682b52`, taken from the operator's `cat` on 2026-11-03 ~08:47 IST. The repo file is authoritative; if it differs, say so. **Nothing below has been run for this head.** Counts were counted from source, not measured; the criterion is `PASS` with numerator == denominator, and a printed denominator that differs from the one here is reported, not ignored. Run on the retail box (`ubuntu@ip-172-31-30-166`, bash), inside tmux. Start only after 15:45 IST. Stop at the first FAIL; read the failing cell text, do not re-run, and do not change an expected value to make it pass (Rule 0): fix the code or the belief. Report any red verbatim; do not install.

Preflight:
```bash
cd ~/meridian-tape-dev
git fetch -q staging && git rev-parse --short HEAD staging/tape/t0-1     # both lines identical (1682b52)
git status --short                                                          # only " M .claude/settings.json" (intentional, uncommitted)
mkdir -p ~/tape_reh
```

| # | Step | Command | PASS line |
|---|---|---|---|
| 1 | T0.1 suite (new cells `fo-close`, `frame-errors`; extended `timer-sync`, `special-day`, `processor-special`) | `( ulimit -v 700000; python3 tests/test_tape_t0_1.py ) 2>&1 \| tee ~/tape_reh/t0_1.log \| tail -40` | `TAPE T0.1 PASS (11/11 guards, 7/7 unit checks)` |
| 2 | T0 suite | `( ulimit -v 700000; python3 tests/test_tape_t0.py ) 2>&1 \| tee ~/tape_reh/t0.log \| tail -5` | `TAPE T0 PASS (G/G guards, U/U unit checks)`; `run_offline.sh` says 21 guards, the file docstring (12) is stale |
| 3 | T1a suite | `( ulimit -v 700000; python3 tests/test_tape_t1a.py ) 2>&1 \| tee ~/tape_reh/t1a.log \| tail -5` | `TAPE T1A PASS (12/12 guards, 9/9 unit checks)`; normal-day byte-identity guards prove the `bucket_of` change moved nothing on ordinary days |
| 4 | T0.1 mutants M1-M8 + extras X1-X12, each guard with a control | `( ulimit -v 700000; python3 tests/tape_t0_1_mutants.py ) 2>&1 \| tee ~/tape_reh/t0_1_mutants.log \| tail -30` | `TAPE T0.1 MUTANTS PASS (8/8 required caught x1, 12/12 extra caught, 10/10 controls x1)`; read rows `CAUGHT M7-ON-FRAME-RAISES guard=frame-errors 1/1`, `CAUGHT M8-INSTALL-GUARD-1-IS-OUTSIDE guard=timer-sync 1/1`, `CONTROL PASS ...`; `MUTANT NOT APPLIED` is a FAIL |

Step 5, P7 (silent socket, ~8 min) and P8 (special session, ~8 min), offline, fake S3, as `ubuntu`, nothing under `/var/lib/tape` or `/etc/tape`:
```bash
( ulimit -v 2000000; python3 tests/rehearsal/run_rehearsal.py --schedule 2x:6m --silence 120:40 --fake-s3 0.3 \
    --root ~/tape_reh/root --out ~/tape_reh/out7 --keep ~/tape_reh/keep ) 2>&1 | tee ~/tape_reh/p7.log | tail -3
python3 tests/rehearsal/verify_p7_p8.py --scenario silent --run "$(ls -d ~/tape_reh/out7/* | tail -1)"
```
PASS: `REHEARSAL DONE exit=0` in the driver log, then `REHEARSAL P7 VERDICT PASS`.
```bash
( ulimit -v 2000000; python3 tests/rehearsal/run_rehearsal.py --schedule 2x:9m --special --terminate-after 450 --fake-s3 0.3 \
    --root ~/tape_reh/root --out ~/tape_reh/out8 --keep ~/tape_reh/keep ) 2>&1 | tee ~/tape_reh/p8.log | tail -3
python3 tests/rehearsal/verify_p7_p8.py --scenario special --run "$(ls -d ~/tape_reh/out8/* | tail -1)"
```
PASS: `REHEARSAL P8 VERDICT PASS`. P8's expectation derives from its temp calendar (stop = close + 10 min, closed_check = open + 5 min); the real 15:40 -> 15:50 case is asserted by the `special-day` and `fo-close` guards in step 1. Optional verifier selftest: `python3 tests/rehearsal/selftest_p7_p8.py --p7 "$(ls -d ~/tape_reh/out7/* | tail -1)" --p8 "$(ls -d ~/tape_reh/out8/* | tail -1)"` -> `P7/P8 VERIFIER SELFTEST PASS (n/n)`.

Step 6, fenced real-S3 rehearsal P1-P6 (user `tape`, the unit's fences, real `aws.env`, bucket `meridian-tape-raw`; about 51 min; refuses IST midnight and Mon-Fri 08:30-15:45; stages the committed HEAD; writes junk under `_rehearsal/<id>/` that the write-only key cannot delete; installs nothing):
```bash
cd ~/meridian-tape-dev
sudo bash tests/rehearsal/stage.sh                      # last line: STAGED <12-char sha> -> /var/lib/tape/rehearsal_app (sha == HEAD)

sudo systemd-run --unit=tape-rehearsal --uid=tape --gid=tape \
  -p EnvironmentFile=/etc/tape/aws.env \
  -p Environment=TZ=Asia/Kolkata -p Environment=PYTHONDONTWRITEBYTECODE=1 -p Environment=PYTHONUNBUFFERED=1 \
  -p Environment=HOME=/var/lib/tape -p WorkingDirectory=/var/lib/tape \
  -p MemoryMax=400M -p CPUWeight=20 -p Nice=10 -p LimitAS=2000000000 \
  -p ReadWritePaths=/var/lib/tape -p ProtectSystem=strict -p NoNewPrivileges=true -p PrivateTmp=true -p ProtectHome=true \
  /var/lib/tape/venv/bin/python /var/lib/tape/rehearsal_app/tests/rehearsal/run_rehearsal.py --schedule 2x:35m,4x:15m
journalctl -fu tape-rehearsal | grep -vE 'TAPE (HB|SUBSCRIBE)'      # ends with: REHEARSAL DONE exit=0   (Ctrl-C to leave)

sudo -u tape /var/lib/tape/venv/bin/python /var/lib/tape/rehearsal_app/tests/rehearsal/verify_rehearsal.py --latest
```
PASS: `REHEARSAL VERDICT PASS` (exit 0). `INCOMPLETE` (exit 3) is not a pass. Afterwards: `sudo rm -rf /var/lib/tape/rehearsal_{root,keep,out}`.

After all six are green: tell the operator the head sha. Then, in order: operator merges `tape/t0-1` to engine `main` from Local; on the retail box `git switch main && git fetch -q origin && git merge --ff-only origin/main`; `sudo bash services/tape_runner/install.sh` (outside Mon-Fri 08:30-15:45 and outside 13:20-16:10 on 2026-11-08; writes the 2026-11-08 timer); check `readlink /var/lib/tape/app/current` (new sha, not `a2694081d1fe`), `systemctl list-timers 'tape-runner*' --no-pager`, `systemctl cat tape-runner-special-2026-11-08.timer` (`OnCalendar=2026-11-08 13:55:00 Asia/Kolkata`, `Persistent=false`). Rollback: `sudo ln -sfn /var/lib/tape/app/a2694081d1fe /var/lib/tape/app/current`.

Follow-ups recorded in the repo file, not done:
1. Watchdog not armed before 09:15 (decision); arm earlier only if `frames_hb` shows heartbeats through the pre-open. Same for a special session's 14:05-14:20 pre-open.
2. `tests/run_offline.sh` (34 steps) does not call `test_tape_t0_1.py` or `tape_t0_1_mutants.py`; add them at the next step-count revision.
3. Whether packets dated today arrive before 14:05 on Muhurat is unmeasured; forced options open at 14:20 (`special_open_forced`) is the cover.
