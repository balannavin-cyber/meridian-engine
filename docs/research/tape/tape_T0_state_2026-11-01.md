# Tape T0 — state at Sun 2026-11-01 19:30 IST (day-0 complete and load-rehearsed; recorder armed for Mon 2026-11-02 08:50 IST)

Companion to `claude/tape_design_v0.1.md`, `claude/tape_preregistration_v0.1.md` / `v0.2.md`, `claude/cc_prompt_tape_t0_raw_runner.md`.

## 1. What exists

| Item | State |
|---|---|
| Pre-registration | v0.1 committed on `meridian-tape-staging` `main` as `c6c5cea` (file sha256 `286374121339b80d9bc90c0ee3b6975f0f4909faa71f4c53bfa7bcfefcb1e873`). **v0.2 drafted 2026-11-01 evening** (sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`; H-B only: merged events, nearest-preceding lead, lead null, minimum 300 merged events over ≥ 15 days; H-A byte-identical) after a chain-side count of 501 (NIFTY) / 548 (SENSEX) events in 19 October sessions. **v0.2 committed on `meridian-tape-staging` `main` as `6d1c947` at Mon 2026-11-02 05:27 IST, before any tape was recorded; it is the binding version.** v0.1 stays on record. Scoring SQL not yet written; its hash must be recorded before the first tape-vs-outcome query. |
| Code | `meridian-engine` `main` **`a269408`** (fast-forward of `tape/t0-rehearsal` on top of the T0 merge `be93086`): runner `services/tape_runner/`, library `merdian_compute/tape/classify.py` (not imported by the runner), tests `tests/test_tape_t0.py` and `tests/tape_mutants.py` (**21 guards, 37 mutants, each caught 5/5**), `tests/rehearsal/` (not shipped by install.sh), docs `docs/tape/T0_plan.md`, `T0_install.md`. Added since the first merge: rehearsal hooks `TAPE_KEY_PREFIX` / `TAPE_REHEARSAL_KEEP` (unset in production, refused unless `_rehearsal/<id>/`), segment fsync moved off the recorder lock (upload thread fsyncs the `.closed` file before gzip), install.sh reads `requirements.txt` as root (no `chmod` on `/home/ubuntu` needed), verifier P6 returns NOT EVALUATED / INCOMPLETE instead of a vacuous PASS. Engine offline suite is 32 steps; on the retail box it still ends OFFLINE FAIL for 10 environmental steps (missing dotenv etc.) that fail identically on the base commit. |
| Repos and fence | Retail box `~/meridian-tape-dev` (engine clone): `origin` = engine over a **read-only** deploy key (alias `github-meridian-engine-ro`); `staging` = `balannavin-cyber/meridian-tape-staging` over a write key (alias `github-meridian-tape`). Rulesets cannot fence a deploy key on a personal repo (probes bypassed `protect-main`), hence the read-only key plus a separate staging repo. `main` changes only by the operator from Local. Worktrees `~/wt-tape-0` and `~/wt-tape-1` hold the build branches. |
| Credentials | `/etc/tape/kite_api.env` (ZERODHA_API_KEY), `/etc/tape/kite_token.env` (ZERODHA_ACCESS_TOKEN, refreshed by hand each day), `/etc/tape/aws.env` (AWS keys, region eu-north-1). All owned by user `tape`, mode 600. |
| S3 | `s3://meridian-tape-raw` (MERIDIAN account 156510750183, eu-north-1, encrypted, public access blocked). Write-only for the retail-account IAM user `tape-runner-retail` through a bucket policy; GetObject denied (proven). Junk objects: `_probe/`, `_smoke/`, `_rehearsal/` (delete from Local with the MERIDIAN CLI). |
| Install | `/var/lib/tape/app/a2694081d1fe` (current symlink), venv `/var/lib/tape/venv` (kiteconnect 5.2.2, boto3 1.43.123), unit `tape-runner.service`, timer `tape-runner.timer` (08:50 IST Mon–Fri, plus OnBootSec=60). Next run Mon 2026-11-02 03:20 UTC. |

## 2. Proven

- Closed-day run (Sun 12:00 IST): START → CLOSED_CHECK verdict=CLOSED → STOP; segments, `CLOSED`, `MANIFEST.sha256`, daily report and subscriptions file reached S3.
- Smoke test on `a269408`: S3 PUT with ETag == md5, profile OK, NIFTY front expiry 2026-11-03 and SENSEX 2026-11-05 resolved, 148 subscribed tokens (NIFTY 82 + SENSEX 62 + 2 indexes + 2 futures), connected. Clock-skew section NOT_EXERCISED on a closed day.
- **Fenced load rehearsal (Sun 18:22–19:12 IST), real S3, user `tape`, MemoryMax 400M, CPUWeight 20, Nice 10, LimitAS 2 GB, schedule 2x for 35 min then 4x for 15 min (1x = 58,000 packets per symbol per 5-minute segment, measured open rate):** verdict **PASS**. 3,015,080 packets, 0 missing, 0 duplicated; on_ticks max stall 122 ms (p99 27 ms, none ≥ 200 ms); process peak RSS 72.8 MB (cgroup memory.peak reached the 400 MB cap, which is reclaimable page cache from writing up to 232 MB segments; no OOM); mean CPU 15.9 % at 2x and 31.2 % at 4x; 26/26 uploads ETag-verified on the first attempt; PutObject p50 2.4 s, max 4.5 s; gzip per segment mean 3.8 s, max 6.8 s on the upload thread; upload queue max 2; spool troughs flat at 2x (≈ 10 MB), peak 501 MB at 4x. Monday's real load is 1x.

## 3. Not proven yet (watch on Monday)

1. Live ticks on a trading day: real packet rates (the 1x figure is an estimate), classified share (library not wired live), memory.
2. Clock-skew conversion on live packets (UTC box vs IST exchange stamps): read the skew section of `daily_report_2026-11-02.json`. Do not re-run the smoke during market hours (it opens a third websocket on the token beside the engine's breadth feed and the recorder).
3. The real Kite 403 / token-expiry path (matched by exception class name; never seen end to end).
4. First live S3 upload cadence and the daily MANIFEST.

## 4. Monday 2026-11-02 operator checklist

0. **Before 09:00 IST:** (v0.2 committed 05:27, done.) Close the idle retail Claude Code sessions (about 565 MB between them) from the MR-S4 side; the box has 1834 MB total and about 950 MB available with them running.
1. After the 06:30 MALPHA Kite refresh (before 08:50): retail box token steps 4 and 5 (write `/etc/tape/kite_token.env`, then the profile check). A token written after 08:50 does not reach the running process; restart with `sudo systemctl start tape-runner.service`.
2. ~08:52: `systemctl is-active tape-runner.service`; `sudo -u tape cat /var/lib/tape/heartbeat.json`; `journalctl -u tape-runner --since today --no-pager | grep -E 'TAPE (START|EARLY_START|TOKEN_FAIL|FATAL)'`. Expect active, a START line, no TOKEN_FAIL / FATAL.
3. ~09:25 from Local: `aws s3 ls s3://meridian-tape-raw/NIFTY/2026-11-02/` and `.../SENSEX/2026-11-02/` (segments of the order of megabytes at the open), and `session/2026-11-02/`.
4. 15:50 from Local: fetch `session/2026-11-02/daily_report_2026-11-02.json` (completeness, gaps > 10 s / > 60 s, reconnects, uploads ok/retried/failed, spool high-water, clock skew). Gate G2: completeness ≥ 99 % of minutes and no gap > 60 s. Skew: median 0–3 s, never negative.
5. No heavy retail jobs on the box 08:45–15:45 IST (see the MR-S4 guard message).

## 5. Cleanup and follow-ups (not blocking Monday)

- Rehearsal leftovers: **cleaned 2026-11-01 19:37** (local kept copies removed with `sudo bash -c 'rm -rf …/*'` because `/var/lib/tape` is private to `tape` and a plain glob expands to nothing; S3 `_rehearsal/` deleted; tape Claude Code scratch cleared; disk 7.4 GB free). Remaining junk objects `_probe/` and `_smoke/` in S3 are a few bytes each.
- Remove the unused second access key on IAM user `tape-runner-retail` (retail account 411293421742); one key is in `/etc/tape/aws.env`.
- Delete the stale branch `tape/probe` on `meridian-engine`; `~/meridian-tape-dev/.claude/settings.json` is locally modified (permissions edit through the dialog): `git restore` it before any pull that touches it. `~/wt-tape-0/.claude/settings.json` carries a local permissions edit that must never be committed.
- Scoring SQL (H-A, H-B) per the pre-registration; hash before first use. A scorer test with planted truth is recommended before Monday's data is scored.
- Phase T1: database sidecar tables (`tape_minute`, `tape_strike_cycle`, `tape_events`, `tape_daily_report`), contract and heartbeat row, live classification (shadow), operator `/tape` page in Marketview. Deploy only after the market closes.
- Special-session override for the runner (Muhurat Sunday 8 Nov 2026, 14:20–15:30 IST, NSE circular of 19 Oct 2026; Tuesday 10 Nov is a holiday). The timer is weekday-only and the closed-day rule would treat a pre-open start as closed.
- Move of the runner to the production box: after G5 and the t3.medium resize (ruling T-5).
- Token refresh is manual (MALPHA → engine → retail box); automate later.

## 6. Slips recorded by the build and review

Build ran on Opus (not Sonnet); code written before tests (must-fail run against an empty tree); closed-day rule amended (≥ 09:20, 60 s connected feed, index and future witnesses stale for both symbols, REST quote must confirm, any error keeps recording); a start before 08:50 IST exits 0 without calling Kite; gzip moved off the websocket thread; mid-session token probe exits 1 for a restart; SIGTERM handler; OnBootSec=60 (activating the timer fires one immediate run); review found and fixed a segment-boundary overwrite race and the segment fsync stall; the first install needed a temporary `chmod o+x /home/ubuntu`, removed by the installer fix.
