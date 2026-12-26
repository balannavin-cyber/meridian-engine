# MR-OFL3 close inputs - order-flow (tape) layer. Series MR-OFL (this stretch = MR-OFL3; next = MR-OFL4). Written Thu 2026-11-05 ~07:00 IST

Supersedes `claude/MR_OFL2_close_inputs.md` for state (that file still holds the build table for T0.1 / T1b / T1-db / scoring and the findings list; not repeated here). Companions: `tape_preregistration_v0.3.md` (binding; v0.2 restated plus section 0a), `tape_preregistration_v0.2.md` (history), `claude/cc_prompt_tape_exploration.md`, `rulings_mr_ofl2.md`, `muhurat_2026-11-08_checklist.md`, `anon_plug_RESULT_S104.md` (binding for data access).

Not verified at close (written from the session record, not re-read from the boxes): whether `load_day` for 2026-11-04 landed in the sidecar (the 11-04 T1a/T1b outputs exist on Local and the exploration extract manifest verified, so processing is done; the load is to be confirmed with the six-table count), and the Wed 4 Nov daily report values.

## 1. State

| Item | State |
|---|---|
| Recorder | T0.1 `0b29f9e7d14c` installed. Weekday timer 08:50 IST (03:20 UTC). Thu 5 Nov: Kite token updated and profile check PASS (`PROFILE OK Navin Balan`) before the open. NIFTY front expiry **2026-11-09** (not 11-10: the OFL2 expectation was wrong); SENSEX expires Thu 2026-11-05. Muhurat timer Sun 2026-11-08 13:55 IST unchanged. |
| Pre-registration | **v0.3 binding**: file `docs/tape/tape_preregistration_v0.3.md` on `meridian-tape-staging` `main` **`072aa38`**, sha256 `5bb20731394b77311ff2d23915ec31d4de66982dc8b1b5c48e2c294d363c4252` (project copy `claude/tape_preregistration_v0.3.md`). v0.2 `6d1c947` sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`. Scoring hash ledger `802a779`. Section 0a: 2026-11-02/03/04 are the exploration set and are never scored; definitions may change by a hashed v0.4 before any confirmatory day is joined; section 5 thresholds and the one-run rule may not change. Confirmatory counting starts 2026-11-05. **No tape-vs-outcome scoring run has happened.** |
| Exploration | 3 days (tape x board strikes x spot) run by CC on Local, committed and pushed: head **`bc14f18`** on `tape-staging/tape/exploration`, `docs/tape/exploration_2026-11-02_04/` (REPORT.md, PLAN.md, 44 cards, 41 tables, 7 plots, `run_all.py`, `xlib/`, `SHA256SUMS`). Run twice, byte-identical. Extract on Local `C:\tape_data\explore_1102_1104\` (27 files, manifest verified). |
| S-window study | **In progress, not landed.** CC (Local, `C:\wt-tape-x`, resumed with `claude -c`) created `xlib/swindow.py` (windows 15/30/60/90 min; group counts only; asserts no spot/price/straddle/outcome column is read; asserts w=30 reproduces the S30 table row for row; writes `tables/E3_candidate_S_window_counts.csv`). Wiring into `run_all.py` and `report.py` and a test run on cached state was awaiting a permission answer (`1` given). **Owed:** summary rows pasted (strata qualifying out of 12; median sign changes per window), full `run_all.py`, byte-identical check except the new table/section, update `SHA256SUMS`, commit "tape: exploration - S-window group counts (15/30/60/90), counts only", push to `tape-staging` `tape/exploration`, head sha reported. |
| `/tape` page | **Live** (task done). Role `tape_ro` (NOLOGIN, NOINHERIT; SELECT on the six tape tables; RLS `tape_ro_select`), HS256 JWT expiring **2027-11-04**, nginx `^~ /tape/rest/v1/` gated by `/oauth2/auth_tape?allowed_emails=balannavin@gmail.com`, GET/HEAD only, rpc 403. Lovable project "Meridian Connect" (repo `balannavin-cyber/meridian-connect`), promoted at `c95e62f`; live bundle `index-CgD9LbGF.js`; backup `/var/www/marketview.bak-pre-tape-20261104_1221`; promote script `~/mv_promote_s105_tape.sh` on the engine box. Staging at `/staging/` holds the same `c95e62f` build. |
| Sidecar | Days 2026-11-02 and 11-03 loaded (OFL2). 11-04: confirm with the six-table count. `merdian_ro` read via `roq.sh` still owed (OFL2 item). |
| Local worktrees | `C:\wt-tape-a/b/c` (merged, removable), `C:\wt-prereg-v03` (branch `tape/prereg-v03`, pushed to staging `main`; removable), `C:\wt-tape-x` (live: S-window work). |

## 2. Findings from the exploration (3 days; n is small; nothing here is scored)

Plain-language reading agreed with the operator: the tape and the board are different axes. The board (OI walls, GEX) is the stock of positioning; the tape is the flow against it. The OI head start is the same quantity read about a minute sooner. A flip (sign change of net directional flow between bins) happens before almost everything, so a flip alone carries no information about a pivot. The build is judged on added value (triangulation, a confirming or earlier read, conviction), not on "go live or not". Value case: triangulation, not timing. The REPORT.md v0.4 candidate list (six items) is the input to v0.4; S30 is not Session 30/ICT, it is the sign of flow over the trailing 30 minutes, an early Meridian-dev construct that the S-window study is testing.

## 3. Rulings and decisions this stretch

- Exploration set per v0.3 section 0a (operator chose "Exploration set via v0.3").
- Order agreed Thu 5 Nov 06:50 IST: (a) Thursday recorder routine then T1a -> T1b -> `load_day` 2026-11-05 after 15:45; (b) S-window group-count study (15/30/60/90 min), counts only, then v0.4; (c) SENSEX subscribed-band ruling (+/- 20 or +/- 25), recorder change installs after 15:45, applies from Fri 6 Nov; (d) flow-vs-book per wall for the EOD `/tape` page. Operator: the S-window question needs deeper study before action; the flow-vs-book build is worthwhile even on an EOD basis.
- **Open ruling:** SENSEX band (+/- 20 or +/- 25). Not yet given.

## 4. Next actions, in order (MR-OFL4)

1. **Thu 5 Nov recorder routine** (SENSEX expiry): 08:52 liveness (`systemctl is-active tape-runner.service`, `heartbeat.json`, journal START/RESOLVED; NIFTY `front_expiry=2026-11-09`), 09:25 S3 listing, 15:50 daily report, then T1a -> T1b (`cycle_day`, `export_chain` both symbols, `chain_events_day`) -> `load_day` 2026-11-05 (first confirmatory day). Same for Fri 6 Nov. Sun 8 Nov Muhurat per checklist (token by 13:30; T1a `NOT EVALUATED (special session)`).
2. **Land the S-window study** (section 1), decide the window from the counts, then **draft v0.4**: the six candidates plus the group-count evidence, hashed and committed before any confirmatory day (2026-11-05 onward) is joined to an outcome. Same change set: correct the `score.py:285-290` one-bar-late defect and record the defect in v0.4.
3. **SENSEX band ruling**, recorder config change installed after 15:45, effective Fri 6 Nov.
4. **Flow-vs-book per wall spec + Lovable prompt** for the EOD `/tape` page: reads only `tape_strike_cycle`, `tape_events`, `tape_chain_runs`; states HIT / ABSORBED / THINNING / QUIET; OI build; depth. Tape-only, no spot or chain overlays until scoring. Stage with `--base=/staging/`, guard-scan, promote after 15:45.
5. Owed read-backs: `roq.sh` six-table count as `merdian_ro`; dry `run_extract.sh --from 2026-11-02 --to 2026-11-03` on the production box (extraction allowed, scoring not).
6. Live classification in shadow: deprioritised by the exploration findings; revisit after v0.4.
7. Housekeeping: register T0.1 in `run_offline.sh`; narrow `.gitignore` `_*.py`; token-aware scans; `chain_events_day` unmerged count; `tape_chain_runs` ceiling; delete `tape/probe`; IAM second key; S3 `_probe/_smoke`; remove Local worktrees `wt-tape-a/b/c`, `wt-prereg-v03`, `wt-tape-x` when done.
8. December: one scoring run at >= 6 expiries per index or >= 30 trading days counted from 2026-11-05 (v0.3).

## 5. Items filed for the record

- NIFTY expiry correction: 2026-11-09, not 11-10.
- SENSEX skew outlier (3,596 s packet, OFL2): T1a `stale_ts` exclusion reason owed.
- Pre-open heartbeat evidence is needed to decide earlier watchdog arming.
- `hist_spot_bars_1m` coverage: 15:15-15:28 bars absent; the 15:29 CAS bar arrives out of order. Which code path drops the 15:15-15:28 bars is unverified.
- Unverified (listed by CC): what schedules the chain ingest; the timestamp of OI inside Dhan's response; how long a run takes to become readable.
- `tape_ro` token expires 2027-11-04 (renewal date to diarise).
- Duplicate `apikey` line in the Marketview snippet; 237 `authenticated` public grants; nginx http2 change by the engine stream.
- Staging-build lesson: build with `--base=/staging/`; the scan must gate the rsync (my first script rsynced before the scan; corrected).
- Lovable-copy incident: the hosted copy `meridian-welcomer.lovable.app` was found live again; operator unpublished; verified 404. Never click Publish in Lovable.
- A classified early/late x100 display bug fixed in Lovable (`c95e62f`), verified on staging (99.6 % / 99.4 %).
- `score.py:285-290` one-bar-late defect (fix goes with v0.4, defect recorded).

## 6. Working notes

- Slips by Claude this stretch: presented the "13:20/13:22 +5.3 %" example as concrete when it was illustrative (corrected); the first staging script rsynced before the scan gated it (corrected); a broken PowerShell line in a read block; the first v0.2 lookup was in the wrong repo (v0.2 is on `meridian-tape-staging`). The operator pasted commands without output twice; ask for the output, since DONE needs PASS evidence.
- Chrome tooling: `browser_batch` unavailable; network tracking starts at the first `read_network_requests` call, so reload after; close tabs after use.
- CC on Local: one session at a time; allow `Bash(python *)` per session; Local may run CC at any hour.
- Session close is when the operator says so; no reminders. Never mention sleep or rest.
