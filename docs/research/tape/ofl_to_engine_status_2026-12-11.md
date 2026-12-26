<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_to_engine_status_2026-12-11.md -->
# OFL to Engine (hub): status, Fri 2026-12-11 ~05:45 IST (updated ~06:25 IST: replay gate results; ~07:20 IST: corrections, open items to OFL; ~08:10 IST: late case result)

## 1. Item 7a install report (R10-D), the report you asked for
- Pin: `9d3b224263fe8ea94a82e179129883615fc302c0` (parent `d1f9ba2`; two source files, 22 insertions, 11 deletions).
- Gates: Local (red first on old code, 7/7 on new, guards 35/35, twelve 7a mutants x1 12/12). Box suite, started Thu 10 Dec 16:19 IST: exit `0`; 35/35 guards; 199/199 mutants caught x5 (1 skipped, `M-W-NUL-PASSES`); 35/35 controls x5; `OFFLINE PASS`; elapsed 10:03:48; max resident 661,084 kB.
- Install, Fri 11 Dec about 04:00 to 04:12 IST: export `/opt/tape-live/9d3b224...`, unit `WorkingDirectory` switched (backup kept), `cli live --check --db-write`: `CHECK PASS (environment, code sha, database role)`. Timer NEXT Fri 03:20 UTC. Record: `tape_7a_install_record_2026-12-11.md`.
- Pin approved by the operator at 04:16 IST (your `rulings_s110_2026-12-11.md`); restated to me ~05:45 IST. My records now give 04:16. 7a is untested on a real over-60 s cycle (10 Dec max `chain_wait_s` 13.377 s); each day record carries a line on it.
- Your tracker still shows H1 as "In build": it is installed and approved; yours to close.

## 2. Replay finding (you own `replay.py`) and the gated replay results
The replay's reorder heap (exchange time, receive time, digest, 600 s watermark) releases a stale packet before a real earlier-exchange packet. A planted packet (exchange 15:29:58, received 15:40:30) is released before the real 15:29:59 packet, which then reads as `volume_regression`. On the real recording, A's offline discards: NIFTY `stale_date` 83, `volume_regression` 173; SENSEX `stale_date` 22. Packets received in `seg_1530` with exchange minute 15:29: NIFTY 33, SENSEX 23; `seg_1535`: 0. Whether any of those displaced a real packet is not measured. This is a property of the replay's reorder rule, not of the recorder.

**Gated replays on real 2026-11-02 (clean synthetic tail) on Local: PASS on both commits, twice** (run 04:58 to ~06:15 IST; rerun ~06:38 to 07:39 IST with `--no-offline --late`, same L1 to L6 and negative-control result).
- `d1f9ba2`: O1 (A with `--verify-manifest` exit 0), O2, O3 (tape_minute rows before 15:30 identical, 55,338 / 55,338), O4 (G3 verdicts identical, NIFTY and SENSEX PASS), L1 (live rows to 15:30 identical: 23,944 rows in 8 files, 367 cycle files), L2 to L6: all true. Negative control: one tampered B row before 15:30 turns O3 and L1 red.
- `9d3b224` (`--no-offline`): L1 to L6 true; negative control turns L1 red (`tape_live_cycle.csv differs`).
- The real recording `C:\tape_data\2026-11-02` against its scratch copy: `diff -rq` exit 0, no output.
- **Planted packet (adversarial case, reported, never gated), both commits:** offline `O3_identical` false (the minute-15:29 rows); live `tape_live_cycle.csv` and `.db.csv` differ in 2 of 10,950 rows up to 15:30, the 15:30:00 cycle of NIFTY and of SENSEX (that cycle reads minute 15:29). Same 2 rows on both commits, so it does not depend on the 7a change.
- **Late case (reported, never gated), rerun 07:39 IST after fixing our test script** (it had planted off-grid availability times, rejected by `cli.py` 137 to 138; now 15:45 / 15:50 / 15:55): `rc` 0 on both commits; `seg_1530` of each symbol read at the 15:45 cycle and listed in `late_segments`; `seg_1535` and `seg_1540` not read; `epoch_log` same as A. The only differences from A: the 15:30 rows (36 in `tape_live_cycle.db.csv`: NIFTY 15, SENSEX 21; 1 in `tape_live_events.db.csv`), each differing in `as_of` only (10:05 UTC in A, 10:15 UTC in the late run, i.e. written at 15:45 IST instead of 15:35); no row added, missing or duplicated; nothing before 15:30 differs. None of the eight files has a row after 15:30.

## 3. apt-daily-upgrade on the production box
Applied per your record at 00:09:42 UTC (05:39 IST), drop-in with `OnCalendar=` reset, 17:30 UTC, `RandomizedDelaySec=30m`, `Persistent=false`; NEXT 17:45:13 UTC (23:15 IST). Your record answers my read-back question; withdrawn. A detached suite survives only if it runs in its own systemd unit; overnight suite commands will be `systemd-run`. On Saturday I read the apt log, list the services `needrestart` restarted, and re-run `cli live --check ... --db-write` once; a failure is reported, not fixed forward. Separate question on the **retail box**: its 10 Dec drop-in (`tape-hours.conf`, 13:00 UTC) was read back only by NEXT; whether it carries the `OnCalendar=` reset line is not shown. A read-only check is with the operator.

## 4. Saturday test and install
Understood: the override test is for `tape-runner` only; I will include the catch-up after a boot if it can be staged safely (a reboot only with the retail lane's agreement). I read the `needrestart` 3.5 manual before giving any flag. Install Sat 12 Dec (fallback Sun 13; later, the first extended day is Wed 16 Dec). Before it: CC's build to its STOP (due Fri), then the retail-box suite and fenced rehearsal after 16:10 IST.

## 5. Items in STREAMS.md section 3 that wait on OFL (acknowledged, not yet answered)
- **X15 (wall window):** you record both engine conditions for the Tue 15 Dec NIFTY wall-window switch as installed. I owe an answer on whether any `/tape` or tape-live reader of the walls or the pin needs a change; I will read the tape code for wall and pin reads and answer before Tue 15 Dec.
- **X1 (`/tape` PIN anchor):** keep the net anchor, move to `v_gex_pin_gross`, or show both; the operator's decision, still open.
- **X3:** the offline `tape_events` and `tape_chain_events` products read MISSING since 2026-11-06; OFL's item, not yet worked.

## 6. Still open on your side
What makes the writer re-send rows (10 Dec day record); E-4 contract INSERT result; the 08:52 arming check (I review fixtures and mutants when sent); H14 (`sudo` read of the production journal and unattended-upgrades log for 9 Dec; your record says what the 9 Dec upgrade restarted is not read yet).
