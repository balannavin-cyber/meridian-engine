<!-- pk: lane=fix; git=meridian-engine:docs/research/fix/fix_lane_register_v0.2_2026-12-23.md -->

# Fix lane (MR-FIX): defect register v0.2

Fix lane, Wed 23 Dec 2026, about 10:00 IST. Replaces v0.1 (engine, 19 Dec) as the working list. Evidence for every state is in `claude/fix/FIX1_checking_pass_2026-12-19.md` (sections 0 to 3) unless a line says otherwise. Code read at `main` `668a5a2`.

**New in v0.2:**
- The fix lane's own findings TD-FIX1-NEW-1 to 4, under FX numbers.
- The engine's seven S110 items (relay of 23 Dec): FX-06, FX-21, FX-22, FX-36, FX-37, FX-51 to FX-53.

Every item stays keep-alive. **R** marks an item that can compromise research.

## P0: dated, or can stop the system

| ID | Item | State 23 Dec | Next | R |
|---|---|---|---|---|
| FX-01 | Recorder has no calendar gate | Design in FIX1 §2. For 25 Dec: fallback F1 (no Kite login) agreed by the engine; operator's written confirmation owed | Code gate before the next weekday holiday; OFL builds from `f6c3b7e` | |
| FX-02 | Supabase invoices banner | Not checkable by the lane | Operator | R |
| FX-03 | Old Edge Functions and an exposed secret | Not checkable by the lane | Operator | |
| FX-04 (TD-FIX1-NEW-1) | Calendar lacked 25 Dec; table row open | **Fixed 23 Dec 09:14:** PR #107 `668a5a2` on the box, row `is_open` false | Closes on one read after Thu 24 Dec 08:00 | R |
| FX-05 (TD-FIX1-NEW-2) | No 2027 holidays in the calendar | Confirmed on the box: 26 Jan 2027 reads open | NSE 2027 list in before about 12 Jan; same patch shape as FX-04 | R |

## P1: silent, can corrupt data or research

| ID | Item | State 23 Dec | Next | R |
|---|---|---|---|---|
| FX-10 | No writer for official VIX closes | `india_vix_daily` 0 rows; no VIX line in crontab; live VIX fetched inside `compute_volatility_metrics_local.py` | Count and span of `india_vix_history` (batch 4) | R |
| FX-11 | `eod_health_check` failed 15 Dec | Not read | Batch 2 (held for the Q1-R entry) | R |
| FX-12 | 09:15 false MISSING for futures OI and tape | Cause found in code (one session open for every product) | Fix plan in FIX1 §3; batch 2 for evidence | |
| FX-13 | Stale SENSEX open interest | Guard deployed on the box; 0 firings in two logs. 16 to 19 Nov rebuild not done | Engine rebuild | R |
| FX-14 | Futures OI and tape miss 1 to 2 of 79 cycles | Not read | Batch 2 | R |
| FX-15 | 21 Oct: no capture | Not read | Batch 3 | R |
| FX-16 | Kite token cancelled 16 Dec; note to retail | Delivery not recorded | Engine | |
| FX-17 | FOI runs from an unmerged branch | Content on `main` equals the branch; the unit runs from `~/futoi-1m-code`, not from the worktree | Read what `~/futoi-1m-code` holds | R |
| FX-18 | 3 Dec breadth 31 rows short | Not read | Batch 2 | |
| FX-19 | 7 Dec zero price, runner failures | Not read | Batch 2 | |
| FX-20 | October SENSEX second-expiry no-bid | Not read | Batch 3 | R |
| FX-21 (S110 #3) | `market_breadth_intraday` and `market_spot_snapshots` have no stored-at time, so no "known by" rule can be applied | Breadth confirmed from the catalog (one time column, `ts`); spot table not yet read | Catalog read (batch 4); fix: a database-set `written_at`, as for the tape labels; nothing invented for old rows | R |
| FX-22 (S110 #5) | V2 gamma history lacks 27 and 30 Nov | Known as TD-S109-NEW-8. SENSEX: free days, backfill can run. **NIFTY 27 and 30 Nov are Q1-R reserved**: a load needs the engine's ruling | SENSEX run counts (batch 4); backfill out of hours | R |

## P2: known wrong, contained

| ID | Item | State 23 Dec | Next |
|---|---|---|---|
| FX-30 | Board on V1 net gamma | Unchanged | Engine step 13 |
| FX-31 | Flow and DEX split not stored per cycle | Ruling owed | Operator |
| FX-32 | Tape labels: no expiry column; re-send | OFL | OFL close |
| FX-33 | Branch rule does not bind admins | Operator | — |
| FX-34 | 11 Mar VIX row off by 0.145 | Not read | Batch 3 |
| FX-35 | Futures reading follows the nearest contract | Engine | — |
| FX-36 (S110 #4) | V2 stores no flip level | **Code: `merdian_compute/gamma_v2.py` computes no flip at all.** The V1 tables carry `flip_level`. A design gap: the Board's move to V2 (FX-30) would lose the flip | Engine decides: add a V2 flip in shadow, or keep the flip on V1 |
| FX-37 (S110 #6, was TD-FIX1-NEW-5) | `trading_calendar.close_time` 15:30 against the 15:45 session | **Likely not a defect.** Since 7 Dec the index (cash) closes 15:30 and index derivatives run to 15:45. The column is the cash close: the breadth runners read it, and the cash close is what they need. The derivatives end and the contract stop live in `check_contracts_shadow.session_close_on()` and `expiry_contract_stop`. Small residue: the local dashboard shows "09:15–15:30" as the session | Close as "meaning recorded" with a column COMMENT (engine), after the engine confirms no derivatives reader uses it |
| FX-38 (TD-FIX1-NEW-3) | Running recorder `f6c3b7e` is not on any engine branch | Confirmed by the records (tape-staging) | OFL: merge or record at its close |

## P3: what the Board shows

FX-40 to FX-50 unchanged from v0.1 (rows carried here on 26 Dec so v0.1 can leave project knowledge):

| ID | was | Item | Needs |
|---|---|---|---|
| FX-40 | A1 | Pin-state labels come from the netted ranking while the Pin tile shows the gross pin | Operator's ruling: relabel or note |
| FX-41 | A2 | Two different concentration numbers under one name | A tech-debt row; a rename |
| FX-42 | A3 | Regime words flip on a net gamma that cannot be told from zero; "-0.00 of gross" | Re-check; a near-zero band already exists in V2 |
| FX-43 | A4 | "Leader today" list does not reconcile with its own change count | Re-check; cause |
| FX-44 | A5 | On a SENSEX expiry day the Flows tab mixes two expiries | Fix |
| FX-45 | A6 | Pin and corridor can stay put while modelled net gamma changes sign ten minutes apart; nothing marks it | Design decision |
| FX-46 | A7 | Net DEX swings on flat open interest (stored vendor deltas); the DEX "gap" jumps late in the day | Re-check; a label that it is a modelled proxy |
| FX-47 | A8 | Loading states drawn as values ("no errors", "0 (0.00%)", "no run") | Fix (TD-S100-NEW-2) |
| FX-48 | A9 | The 3D IV surface still draws after the `authenticated` revoke | Operator's look |
| FX-49 | A10 | Board gamma is not time-scaled the way the parity target's is | Operator's ruling (R26) |
| FX-50 | A11 | Closing minutes: live spot stops at 15:15, no official close print, SENSEX net gamma flipped twice 15:15 to 15:30 | Re-check under the 7 Dec hours |

New:

| ID | Item | State 23 Dec | Next |
|---|---|---|---|
| FX-51 (S110 #1) | DEX "since 08:30": two near-equal values on two reserved NIFTY days | Code: the anchor is the **first chain snapshot of the session date before 09:15** in the front expiry (`v_oi_since_preopen`), and flow = delta × (OI now − OI at anchor). A blank anchor was the first suspect (since withdrawn, batch 5) | Batch 4: count zero and missing OI per snapshot 08:00 to 09:30, NIFTY today (free). If the anchor is blank, the fix is to anchor on the first snapshot with OI present, or the previous session's last snapshot |
| FX-52 (S110 #2) | dDelta/dt and dDelta/dsigma tiles show net/gross of exactly ±1.00 | Code: the view leaves a side NULL when its delta unit is missing, and the Board forms the ratio. One side missing gives ±1 | Batch 4: count NULL sides per window and status, NIFTY now. Fix: the tile shows "one side unpriced" instead of a ratio |
| FX-53 (S110 #7) | /tape SENSEX futures count unit unconfirmed (about 2,200 at 21 Dec 10:45) | Not read. 21 Dec is free for SENSEX | Batch 4: OI, volume and lot size for that minute. With the FOI lane |

## P4: small

FX-60 to FX-63 as in v0.1 (rows carried here on 26 Dec):

| ID | was | Item |
|---|---|---|
| FX-60 | C5 | The Kite callback writes four journal lines for five steps |
| FX-61 | C8 | `run_read1` exploration script crashes with no argument |
| FX-62 | D1 | The System Map says `expiry.status.enabled` exists; no such row |
| FX-63 | D2 | Older documents cite the bare-IP Board address |

FX-61's cause was found (FIX1 §3). New: **FX-64** (TD-FIX1-NEW-4): the Muhurat 2026 times in the calendar json (18:15–18:30) disagree with the recorder's file (14:20–15:40 F&O, NSE/FAOP/76940).

## Batch 4 results (Wed 23 Dec, ~09:49 IST; free days only)

- **FX-10:** `india_vix_history` has 1,957 rows, 2019-01-01 to **2026-11-26**. No official close since 27 Nov.
- **FX-17:** the unit's directory `~/futoi-1m-code` is a full repository copy (CLAUDE.md, pine files and the rest) with no `CODE_SHA`. Which commit it holds is the next read.
- **FX-21:** `market_spot_snapshots` **has `created_at`**: whether it is set by the database is the next read. `market_breadth_intraday` has `ts` only: confirmed.
- **FX-22:** `gex_run_v2` has symbol, ts and `rule_version`; per-day counts are next.
- **FX-36:** confirmed by the catalog. `gex_run_v2` has no flip column; `hist_gamma_metrics` (V1 history) has `flip_level`.
- **FX-51:** NIFTY, front expiry 29 Dec, 08:30 to 09:25: 630 legs per snapshot, 268 with OI 0, none NULL, **identical in every snapshot**. So the anchor is **not** blank compared with later snapshots, and the blank-anchor idea is withdrawn. Next: OI scale at the anchor against later snapshots (a unit mismatch would give a constant large flow), and the view's own anchor and settled OI totals.
- **FX-52:** `v_delta_drift_flow_vs_book`, NIFTY now: **all 315 strikes have status `UNMEASURABLE_R`** (call side NULL 126, put 156). The view itself says the drift cannot be measured. `n_r_rows` counts `index_futures_snapshots` rows from 09:20 to the run (6 needed). Next: is the futures snapshot writer writing? The Board must not draw a ratio when status is not OK.
- **FX-53:** SENSEX 21 Dec 10:43 to 10:47: OI is a quantity. Front 38,660 at lot 20 is 1,933 contracts; second month 7,150 at lot 25 is 286; third 575 at lot 25 is 23. The sum, 2,242, matches the "about 2,200" seen. **So /tape shows contracts summed over months**, and the lot size differs by month (20 and 25). FOI lane to confirm the sum is intended; it bears on FX-35.

## Batch 5 results (Wed 23 Dec, ~11:18 IST; free days only)

- **FX-52, cause found:** `index_futures_snapshots` for NIFTY starts at **09:30**, then writes every 5 minutes (22 rows from 09:30 to 11:15, none missing). The drift view needs 6 rows counted from 09:20, so it reads `UNMEASURABLE_R` **every day until about 09:55**. The Board draws the tiles anyway, and with one side NULL a ratio reads ±1. Fix (Board, engine via Lovable): no tile, or a "not measurable yet" line, when status is not OK. Second question for the engine: should the futures snapshot start at 09:20?
- **FX-51, unit mismatch ruled out:** the anchor OI and the settled OI are on the same scale (NIFTY 29 Dec: anchor 291,786,835 at 08:30; view's settled 387,182,300; snapshots rise steadily from 09:15). The OI really rose by about a third since 08:30, the day after a weekly expiry, when positions move to the new front. A large "since 08:30" is therefore plausible on its own. **New, smaller defect:** the vendor revised the pre-open OI at 08:40 (291,786,835 → 289,522,820, −2,264,015) and the anchor takes the **first** pre-09:15 row, so that revision counts as "flow". Fix: anchor on the **last** snapshot before 09:15.
- **FX-21, narrowed:** `market_spot_snapshots.created_at` defaults to `now()`, so spot has a database stored-at time. Only `market_breadth_intraday` lacks one.
- **FX-22, confirmed:** SENSEX V2 runs per day: 23, 25 and 26 Nov, 87 each (`v2-1.2-gss`); 24 Nov is a holiday; **27 and 30 Nov missing**. Backfill out of hours (free days).
- **FX-17:** `~/futoi-1m-code` is **not a git repository**, so the running code carries no commit. Next: compare its `services/futoi` with `~/meridian-engine` (at `668a5a2`). Fix: write a `CODE_SHA` into the export at install, as `tape-live` does.

## Batch 5b results (Wed 23 Dec, ~11:20 IST)

- **FX-51:** NIFTY today, leg flow since 08:30: call +39,035 Cr, put −26,485 Cr, **net +12,550 Cr**. It differs from the two S110 values, so those are not a constant. The engine confirmed they were NIFTY, 21 and 22 Dec, both reserved (access record addendum 29, Part A). No reserved-day figure is written here before the Q1-R look; the question of those two days goes to the expiry lane. The 08:40 vendor-revision defect (anchor on the first pre-09:15 row) stands.
- **FX-17, content settled:** `~/futoi-1m-code/services/futoi` is identical to `~/meridian-engine/services/futoi`, which is at `055d1bf` (MP-1 merge, 09:53 IST; it contains `668a5a2`). The copy was made 10 Dec 14:35. Remaining: no commit is recorded in the running copy. Proposed close: write a `CODE_SHA` at the next install, or run the unit from a `main` checkout.
- Box `~/meridian-engine` is now at `055d1bf`. It still holds 25 Dec as a holiday (checked: `055d1bf` contains `668a5a2`).

## Engine replies of Wed 23 Dec 11:30 IST (operator's rulings of 11:27 marked)

- **Q1-R:** the FX-51 values were NIFTY, 21 and 22 Dec, both reserved. They are removed from this register and recorded by the engine (addendum 29, Part A). Batch 2 is entered (Part B): counts, times, product and script names, and statuses only, run outside 08:30 to 15:55.
- **FX-51:** agreed, anchor on the last snapshot before 09:15. The fix lane drafts the SQL and tests; the engine files a decision note; applied out of hours.
- **FX-52:** the Board shows "not measurable yet" when status is not OK (next Lovable round). **Operator's ruling:** the futures snapshot start stays at 09:30 until after the Q1-R look. Check, report only: does the job stop before 15:45? The git crontab copy shows `*/5 04-09` UTC plus `0,5,10 10` UTC, i.e. 09:30 to 15:40 IST.
- **FX-53:** answered; the engine asks the FOI lane whether the sum over months is intended.
- **FX-21:** a database-set `written_at` on `market_breadth_intraday`; nothing for old rows.
- **FX-22:** the engine runs the SENSEX 27 and 30 Nov backfill out of hours; NIFTY 27 and 30 Nov held until after the Q1-R look.
- **FX-36:** the flip stays on V1, decided with FX-30.
- **FX-37:** close as not a defect with a column COMMENT. The engine read `055d1bf`: the readers are `run_ad_intraday_runner.py`, `merdian_live_dashboard.py`, `merdian_daily_audit.py` and `merdian_start.py`; no derivatives reader.
- **FX-17:** closes on `CODE_SHA` at the next install.
- **Register v0.1 and brief:** **operator's ruling:** copied into `claude/fix/` under the fix lane's header. The root copies stay until the operator's separate word.
- **FX-11, code note:** `eod_health_check.py` exits 1 on any WARN, and the cron line's `||` then sends "eod_health_check FAILED". So a WARN-only day is reported as a failure (also noted in TD history). Batch 2 shows which it was on 15 Dec.

## FX-52 stop-time check (Wed 23 Dec ~11:30 IST; report only, nothing changed)

- Box crontab: lines 9 and 10 `*/5 04-09 * * 1-5` (09:30 to 15:25 IST); lines 44 and 45 `0,5,10,15 10 * * 1-5` (15:30, 15:35, 15:40, **15:45** IST). So the job **does not stop at 15:25: it runs to 15:45**.
- SENSEX, Mon 21 Dec (free): 77 rows, first 09:30:08, last 16:00:05. That is 76 five-minute points (09:30 to 15:45) plus one 16:00 row, which is the post-market close capture (`capture_postmarket_1600.py` → `run_market_close_capture_once.py` → the same script).
- **Small doc drift:** the git copy `docs/registers/aws_crontab.txt` still shows lines 44 and 45 as `0,5,10 10`, without the 15:45 run. To be fixed in the engine's next crontab capture.

## Batch 2 results (Wed 23 Dec, ~11:43 IST)

Run in market hours as light reads, on the operator's word, after an index check. Every table read has an index on the filter used; for FX-19, `idx_sel_contract_fail` covers `started_at`. Counts, times, names and statuses only, as entered in access addendum 29, Part B.

- **FX-12, confirmed and wider than listed.** 14 to 17 Dec, every day: `futures_oi_1m` (both symbols) reads MISSING at 09:15 and OK at 09:20. **`tape_live_cycle`, `tape_live_label` and `tape_live_wall` (both symbols) read MISSING at 09:15 and also at 09:20.** `futures_oi_eod` and `tape_live_events` read OK throughout. (The 18 Dec rows were cut at the editor's 500-row limit.) So the false alarm covers two cycles for tape, because its first grid point is 09:20 and that row lands after the 09:20 check. Fix: a per-product start in `data_contracts` (futures OI 09:20; tape at the first cycle where it reads OK). Next: read that first OK cycle on a free day.
- **FX-14, the "1 or 2 of 79 missed" is not a data loss.** On the 5-minute grid 09:15 to 15:45, 16 and 17 Dec:
  - `futures_oi_1m` has **every point** for both symbols.
  - `tape_live_cycle` lacks 09:15 (by design: first point 09:20) and **15:35, 15:40 and 15:45** on both days, both symbols.
  - So the 78 and 77 of 79 match the FX-12 false MISSING at 09:15 (futures) and at 09:15 and 09:20 (tape).
  - **Proposed:** FX-14 folds into FX-12.
  - **New question for the OFL lane:** the tape live writer stops at 15:30, while derivatives trade to 15:45 since 7 Dec. Is that intended?
- **FX-18, not reproduced.** Breadth rows were 390 on each of 2, 3 and 4 Dec, 09:11 to 15:40 IST, so 3 Dec is not short today. The 31 rows were probably filled later. Still to check in code: whether the gap-fill repairs a partly filled date.
- **FX-19, cause not yet read.** 7 Dec, every 5 minutes from 15:05 to 15:30, four jobs ended `DATA_ERROR`, exit 1, status MISSING: `run_merdian_shadow_runner_aws.py`, `compute_gamma_metrics_local.py`, `compute_volatility_metrics_local.py` (SENSEX) and `write_gex_cycle_history_local.py` (NIFTY). 7 Dec was the first day of the new session timings. Next, needs an access entry: whether the same happens 15:00 to 15:45 on later days (counts by day), and the error text of one run.
- **FX-11, not found.** No run for "session 2026-12-14" in `eod_health_check.log` or `.log.1`. Next: list the log files and their header lines.

## Batch 2 follow-ups (Wed 23 Dec, ~11:51 IST)

- **FX-12, start times read (NIFTY 23 Dec, free).** First OK cycle per product: `futures_oi_1m` 09:20; `tape_live_cycle`, `tape_live_label` and `tape_live_wall` **09:25**; `futures_oi_eod` and `tape_live_events` 09:00. **Fix values:** a `session_start_ist` per product in `data_contracts`, 09:20 for futures OI and 09:25 for the three tape products. The checker reads CLOSED (not MISSING) before a product's start.
- **FX-11, the logs.**
  - The health-check log rotates daily at 00:00 UTC into `.gz` files. The 15 Dec run (00:45 UTC) is in `eod_health_check.log.6.gz`.
  - **`EOD_HEALTH_ALERTS.log` and its 7 rotations each hold one alert line, the latest written today at 00:45 UTC, and `EOD_HEALTH_FAILED` was rewritten today.** So the "FAILED" alert has fired on every run day shown, 13 Dec to 23 Dec, not just on 15 Dec.
  - Since the script exits 1 on any WARN, the likely cause is a standing WARN (see TD history: a check that warns every day on a normal count). The VERDICT lines settle it.

## FX-11 read (Wed 23 Dec ~11:53 IST)

The run of 15 Dec 00:45 UTC (session 14 Dec), check names and verdicts only:
- `[WARN] index_futures_snapshots`: 154 rows, 04:00 to 10:30 UTC, the check notes "~1/min capture". 154 is the normal day: 77 per symbol, 76 five-minute points plus the 16:00 close capture. So the check expects 1-minute capture against a 5-minute writer: a wrong floor (the TD history row about a check that warns every day on a normal count).
- `[WARN] gex view symbol coverage`: query error, HTTP 500 from the database API. A real fault: a view read failed. Whether it repeats is not yet known.
- `VERDICT: [WARN] 2 WARN`. **No FAIL.**

Alerts: one "eod_health_check FAILED" line on each run day read: 12, 15, 16, 17, 18 and 19 Dec, and 23 Dec. The 22 Dec run is in the uncompressed `.log.1`, not read.

**Cause of FX-11:** the 15 Dec "failure" was two warnings. The script exits 1 on WARN, and the cron `||` sends "FAILED". The standing WARN is the futures-snapshot floor, so the alert fires every day and no longer carries information.

Fix plan:
1. Set the `index_futures_snapshots` floor from the cron schedule (5-minute, 09:30 to 15:45 plus the 16:00 close capture: 77 per symbol).
2. Exit 2 on WARN and 1 on FAIL, with the cron line alerting "WARN" or "FAILED" to match.
3. Find out whether the `gex view symbol coverage` HTTP 500 repeats (verdict lines of the other runs, pending the engine's entry).

## Engine replies of Wed 23 Dec 12:10 and 12:25 IST

- **Entered** (access addendum 30, Part B): B1, the FX-11 verdict lines 12 to 23 Dec; B2, the FX-19 DATA_ERROR counts 8 to 22 Dec; B3, the FX-19 error text of 7 Dec 15:05, selected only with digits masked.
- **FX-11:** agreed. The fix lane drafted it (below), ahead of the other quick fixes.
- **FX-12:** agreed in shape. Start values are each lane's intended first grid point, confirmed by FOI (futures) and OFL (tape), not the first OK seen. Draft with the values as parameters.
- **FX-14:** folded into FX-12.
- **FX-18:** closed as not reproduced; the partial-date gap-fill is a P4 code item.
- **Tape rows 15:35 to 15:45:** passed by the engine to the OFL lane.
- **FX-51 / S95-B: settled by the operator.** The anchor stays the first pre-09:15 snapshot; no SQL. One count remains, free days only and out of hours: per session and index since 7 Dec, the first and last pre-09:15 front-expiry OI, the difference, and the legs changed. If NIFTY revises on most mornings, the engine takes it back to the operator; if not, FX-51's anchor part closes as a one-off. Free days used: NIFTY 9, 10, 16, 17, 23 Dec; SENSEX 7, 11, 14, 18, 21 Dec.

## FX-11 patch (drafted Wed 23 Dec)

`FIX1_fx11_eod_health.patch`, sha256 `590816372773121a99508bd791ae5f9798fdac6c3bb8e42d3603260bcef3a2f1`, commit `2b38a30` on base `055d1bf`. Three files:
- `scripts/eod_health_check.py`:
  - `index_futures_snapshots` floor 250 → 150, from 77 per symbol: 76 five-minute points plus the 16:00 close capture, with two missing points per symbol allowed. The cadence note is corrected.
  - New `exit_code_for()`: 1 on FAIL, **3** on WARN, 0 otherwise. **3, not the 2 the engine named:** argparse exits 2 on a bad argument, so 2 would make a broken invocation read as a warning.
- `bin/eod_health_run.sh`: runs the check and alerts "WARN" on rc 3 and "FAILED (rc=N)" on any other non-zero rc; always exits 0.
- `tests/test_eod_health_fx11.py`: E1–E4, F1–F4, W1–W5. Red on the old tree (E0, F1, F3, W0). Mutants caught: WARN = 2 (E1, E4); the wrapper treating 3 as FAILED (W2); floor 154 (F4).

**Needs the engine:** the crontab line becomes `45 0 * * 2-6 cd /home/ssm-user/meridian-engine && source .env && bash bin/eod_health_run.sh`.

**Unchanged and noted:** `eod_alert.sh` writes the sentinel `EOD_HEALTH_FAILED` for a WARN alert too. That name is now misleading, but nothing reads the sentinel in the repository, so it is left as is.

## B1 to B3 results (Wed 23 Dec, ~12:27 IST; access addendum 30, Part B)

**B1, FX-11, verdict lines of the runs for sessions 11, 14 to 18, 21 and 22 Dec.** URLs were masked.
- `index_futures_snapshots` WARN (154 rows, "~1/min capture") on **every** run; the patch fixes it.
- `gex view symbol coverage`: query error, HTTP 500, on 11, 14, 18 and 22 Dec (4 of 8).
- **`option_chain_snapshots`: query error, HTTP 500, → FAIL on 11 and 22 Dec.**
- Verdicts: FAIL on 11 and 22 Dec; WARN on the rest.

**New part of FX-11, (3):** the check's own database queries fail intermittently with HTTP 500. The chain count uses `Prefer: count=exact` over a full day of `option_chain_snapshots`. Likely a statement timeout, but that is not yet read. Next: on the next 500, log the response's error code (a timeout reads 57014), or read the API log at about 00:45 UTC on 22 Dec. Then the fix: a lighter count (planned count, per-symbol or per-hour windows) or one retry.

**B2, FX-19:** no `DATA_ERROR` runs of the four scripts between 15:00 and 15:45 on any day from 8 to 22 Dec. 7 Dec was a one-off.

**B3, FX-19, error text at 7 Dec 15:05 (digits masked):**
- gamma metrics: "No valid spot values found in option rows"
- volatility SENSEX: "ATM CE row not found for symbol=SENSEX, strike=#"
- cycle history NIFTY: "division by zero" in `build_row`
- cycle history (no symbol): "no gamma_metrics rows for run_id=…"
- shadow runner: the list of failed steps

**FX-19 cause:** from 15:05 to 15:30 on 7 Dec the chain rows carried no valid spot (the same day as the vendor zero price, B10). The rest failed downstream of that. 7 Dec was the first day of the new session hours, and the failure did not repeat on 8 to 22 Dec. The guards are in. **Proposed: close FX-19 as explained, one-off.**

## FX-11 merged; FX-12 drafted (Wed 23 Dec ~12:35 IST)

**FX-11 merged:** PR #109, merge commit `a084f69` (commits `407c2ab` and `2d2db7e`, which are the `git am` copies of `2b38a30` and `276443c`).
- Merged on the operator's word at 12:31:30 IST, before the engine's review and **about 20 seconds before** the full test ran on the box.
- That box test, from a scratch archive of the branch, printed `EOD FX-11 PASS` with no SKIP. So nothing failed, but the merge did not wait for the test. Recorded as it happened.
- Not live until the engine changes crontab line 62.

**FX-12 patch:** `FIX1_fx12_session_start.patch`, sha256 `ec279b18388a47a834eef7cd12eaf2b67d4002e0ce3971c31836d30856f06475`, commit `7da18ec` on base `a084f69`.
- `check_contracts_shadow.py` (`own_status`): an intraday product reads CLOSED for 5-minute cycle marks before its `session_start_ist`. From the start on, no row today is still MISSING.
- `sql/2026-12-23_fix1_fx12_session_start.sql`: step 1 adds the column with a COMMENT. Step 2 sets the values and is **commented out until the FOI and OFL lanes confirm** their intended first grid points (observed first OK: 09:20 and 09:25). Rollback file included.
- `tests/test_fx12_session_start.py`: cells S1–S8. Red on the old tree (S1, S5, S6). Mutants: `<=` on the start (caught by S6 and others); the start ignored (caught by S1, S5, S6). The existing `tests/test_check_contracts_shadow.py` still passes.

## Engine review of FX-11, 12:35 IST (relayed at 17:40)

The engine approved the approach but **held the merge on point 1, and asked for a pull request only, not a merge**.

**The merge had already happened** (PR #109, 12:31:30) before that reply was written or seen. So the floor of 150 went in before the census the engine asked for. Recorded as it happened.

**Point 1, floor, cause found in git:**
- Commit `99560c5` (S102, 2026-10-30 16:33 IST), "futures writer captures only the symbol its cron line names (was both: two rows per symbol per cycle)".
- Its message: the NIFTY and SENSEX cron lines each wrote both symbols, e.g. 27 Oct 150 rows over 75 minutes per symbol.
- So the 302-a-day census of 5 Sep counted every row twice, and the halving was deliberate.
- To confirm from the data: rows per day per symbol, 1 Aug to 26 Nov (all free days), the drop expected between 30 Oct and 2 Nov. If confirmed, 150 stands and the comment block is rewritten with the new census.

**Point 2, wrapper:**
- The code already passes `--date prev` and appends stdout and stderr (`>> logs/eod_health_check.log 2>&1`).
- New test cells: W6 checks the exact arguments; W7 checks that stdout and stderr are appended to the earlier log content.
- Mutants caught: `--date prev` dropped (W6); `2>&1` dropped (W7); `>` instead of `>>` (W7).
- Held on Local branch `fix/fix1-fx11-followup`, to go with the comment rewrite after the census, as a pull request **not to be merged before the engine reads it**.

**Point 4:** tech-debt line drafted for the engine: "TD (FIX1): bin/eod_alert.sh writes the sentinel EOD_HEALTH_FAILED for WARN alerts too (since FX-11, PR #109); the name misleads. No reader found. Rename or split when next touched."

**Part 3 (HTTP 500):** a separate patch. A query error gets its own verdict, "could not check", after one retry.

**FX-19:** closed by the engine as explained, one-off.

## FX-23 (new, P1, R): history writer lost 12 rows to a float underflow on 23 Dec (opened Thu 24 Dec 06:50)

**What happened** (engine, access addendum 31): on 23 Dec, at 14:25, 14:35, 14:50, 15:20, 15:25 and 15:35 IST, `write_gex_cycle_history_local.py` ended `DATA_ERROR` for NIFTY and SENSEX with "value out of range: underflow" (22003). Six rows were lost per index. 1 to 23 Dec, this happened on no other day apart from 7 Dec (FX-19). The 24 Dec end-of-day check did not detect it.

**Cause, by code read** (`a084f69`):
- Of the relations `build_row` reads, only `v_gex_repriced_flip` calls `exp()`: the term `exp(-0.5 * power(d1, 2))` in its 201-point sweep, in double precision. The other five views and `signed_gamma_exposure()` have no `exp`.
- Measured on scratch PostgreSQL 16: `exp(-745)` = 5e-324, while `exp(-746)` raises exactly this error. So it fails once |d1| exceeds about 38.6: a far strike, a low IV and under a day to expiry (SENSEX on the afternoon of 23 Dec, expiring 24 Dec).
- The view computes every symbol's latest run before the symbol filter (as F2 found on 7 Dec), so NIFTY's read failed too.
- **Expected to recur on the afternoon before an expiry. NIFTY's next is Mon 28 Dec**, so the fix is wanted by then. Fri 25 Dec, a holiday, is an out-of-hours window.

**Patch:** `FIX1_fx23_underflow.patch`, sha256 `5fca8dcdf490209892f4e6085abcd6f4f302149d66199c79558fc1e9b12127b0`, two commits on `a084f69`.
- **Commit 1, `04281c7` (step 1):** `build_row` wraps its 11 source reads. A failure raises `SourceReadError` naming the relation, symbol and expiry, with the original text kept, so the 57014 retry still matches.
  - Test `tests/test_fx23_build_row_names_source.py`: N1 to N3, red on the old tree (all 11 reads). A mutant that drops the original text is caught.
  - `tests/test_cycle_history_ts_parse.py` and `tests/test_backfill_cycle_scoping.py` still pass.
- **Commit 2, `8c334dc` (step 3), not applied:** `sql/2026-12-24_fix1_fx23_repriced_flip_exp_underflow.sql`.
  - It adds `public.exp_or_zero(x)` (= `exp(x)` for x ≥ −745, else 0), with EXECUTE for the view's reader roles and none for PUBLIC or anon.
  - A DO block replaces the view's single `exp(` with `exp_or_zero(`, in the F2 pattern. It refuses unless the live view is the F2 result (length 10301, md5 `aa75c0a9…`) and the token occurs once.
  - Read-back and rollback files are included.
- **Parity:** `exp_or_zero` equals `exp` bit for bit from 0 to −745 in 0.01 steps (0 mismatches). So every row the view returned before is unchanged; only a term below 5e-324 becomes 0 instead of an error.
- **Rehearsal (scratch, reduced view of the same expression):** before the change, the all-symbol read raised 22003. After it, both symbols return, the far leg gives 0, and the other symbol is identical bit for bit. Statement 1 runs; statement 2 refuses correctly on a view that is not the F2 one. The script is `tests/fx23_exp_or_zero_rehearsal.sql`.

**Step 4, the twelve rows of 23 Dec:** `backfill_cycle.py` can rebuild missing `gex_cycle_history` rows from the live view text scoped to one run. It runs the unchanged writer's `build_row`, proves against the rows that exist, then writes only the missing ones. But on today's view it would hit the same underflow on those runs. **So: rebuild after the view fix, not before.** NIFTY 23 Dec is a free day. **SENSEX 23 Dec is reserved:** the tool prints counts only, but the engine and operator rule on writing that day's rows before the Q1-R look.

**Thu 24 Dec ~06:55 IST:**
- **Precondition confirmed:** the live `v_gex_repriced_flip` is length 10301, md5 `aa75c0a9a5fd07043fa4f09171cb5440`, i.e. the F2 view.
- **PR #110 merged on the operator's word, before the engine's review** (commits `58e9cfe` and `33b9cab`, which are the `git am` copies of `04281c7` and `8c334dc`; merge `5ada0d5`). The lane had asked for a PR only. Recorded as it happened.
- **Effects:**
  - The writer change reaches production at the next `git pull` on the box. It is a capture-path file, so that pull belongs in the 16:30 to 07:45 window or on Fri 25 Dec.
  - The SQL is a file only; nothing is applied.

**Engine review of FX-23 (24 Dec; `claude/engine_review_FX23_repriced_flip_underflow_2026-12-24.md`):**
- `58e9cfe` (the error names its view) is accepted; pull it to the box in the capture-path window.
- **`33b9cab` (SQL) is cause accepted, NOT to be applied.** The −745 cut-off leaves a band, about −739 to −745, where the division after `exp()` comes out at exactly 0 and raises 22003. **Reproduced here:** `exp_or_zero(-739)` through the full expression raises. My rehearsal leg sat below −745, and my parity cell tested the function on its own, so neither caught it.

**FX-23b patch:** `FIX1_fx23b_cutoff700.patch`, sha256 `96859234233a3f1e6dc7379c769e442c948b0b4883554b54af556cf5b9707f22`, commit `ef5c2f6` on base `5ada0d5`.
- **New SQL file and rollback:** `sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700*.sql`, cut-off −700, the md5 precondition kept. The −745 pair is marked SUPERSEDED, DO NOT APPLY.
- **Rehearsal** `tests/fx23b_exp_cutoff700_rehearsal.sql`, all through the full expression:
  - E1: every integer from −700 to −760, 61 of 61 return.
  - E2: the engine's grid, 20001 of 20001 return.
  - E3: the −745 version raises in that band.
  - E4: bit-for-bit equal to `exp` from 0 to −700.
  - V1 to V3: the two-symbol reduced view raises before; after, both symbols return and the other symbol is identical.
- **Parity tool** `scripts/fx23_parity_repriced_flip.py`, read-only, through `bin/roq.sh`:
  - It runs the live view against the live view with its `exp(ARG)` written out as the function's inlined CASE, each scoped to one stored NIFTY chain run with `backfill_cycle.scope_repriced_flip`. Nothing is created in the database.
  - It prints counts only (runs, equal, mismatched, errors before and after), refuses in market hours, and refuses any NIFTY reserved day.
  - Offline test `tests/test_fx23b_parity_tool.py` P1–P7. P7 checks the expanded text against `exp_or_zero` on scratch Postgres: 20001 values equal.
- **Parity days proposed (NIFTY, all free):** 3 Nov (the day before the 4 Nov expiry), 12 Nov, 17 Nov (the day before 18 Nov), 21 Nov (the trading day before the 25 Nov expiry; 24 Nov was a holiday), 26 Nov.

**FX-11 floor, one line for the engine:** commit `99560c5`, 2026-10-30 11:03 UTC, engine session S102, "[OPS] futures writer captures only the symbol its cron line names (was both: two rows per symbol per cycle)". Each of the two cron lines had written both symbols, so every row was doubled. No ruling is named in the commit; its sibling `711f78b` is TD-S100-NEW-1. **So the halving was deliberate and the 150 floor stands.**

**Thu 24 Dec ~07:10 IST: PR #111 (FX-23b, commit `e011027`, merge `8aca70b`) and PR #112 (FX-12, commit `d1ce39c`, merge `9572138`) merged on the operator's word, before the engine's review.** Recorded as it happened.

The production box was pulled 01:40 UTC (07:10 IST, inside the capture-path window) from `055d1bf` to `9572138`, 17 files. Now live on the box:
- **FX-11:** script changes; the cron line is unchanged, so the "FAILED" wording stays until the engine edits line 62.
- **FX-23:** the writer names its failing source.
- **FX-12:** the checker change. It has no effect until the column exists, because a missing column reads as NULL.

**Not applied:** any SQL. That covers the FX-12 DDL and values and the FX-23b view change.

**FX-23c (24 Dec 07:12 IST):** the parity run on the box (01:41 UTC) stopped before reading anything: `expand_exp` refused because the live view's exp( argument holds a '...' literal. No query ran and nothing was compared. Fixed in `FIX1_fx23c_parity_literals.patch` (sha256 `b60a59b8aaf48b1b923059ac6ee22fb701cebb1d7cad6220d5709839a7cfe3ba`, commit `6aa7f89` on `9572138`). Quoted literals and identifiers are now skipped whole; E'...' and unterminated quotes are refused. Tests P8–P10 added; P1–P10 and P7 (scratch PG) pass. Mutants: old refusal caught by P8, no skip caught by P8–P10, identifiers not skipped caught by P9. The SQL file is unaffected, because its DO block replaces the `exp(` token and does not parse the argument.

**Engine review 07:50 IST 24 Dec:**
- Accepted: FX-23b (#111; decision note `claude/engine_decision_note_FX23b_repriced_flip_exp_cutoff_2026-12-24.md`), FX-23 writer (#110), FX-12 (#112), and the FX-11 floor (99560c5 deliberate; 150 stands).
- Apply condition: the parity run shows flip and status equal on every run compared, with no error after.
- FX-12 step 1 (the column) may be applied out of hours; step 2 waits for FOI and OFL.
- Operator's ruling 07:46: SENSEX 23 Dec is rebuilt along with NIFTY, after the view fix. SENSEX output comes back as counts and times only.
- Rehearsal echo-line quote fixed in `FIX1_fx23c_rehearsal_echo.patch` (sha256 `efda65687408f641fbe2693c0ee8efd7856639eb5fcf0adb06bf97154701f252`, commit `ca4145c` on `6aa7f89`). The rehearsal re-ran clean: no unterminated-string notice, and E1–E4 and V1–V3 are unchanged.

**FX-23b parity result (box, started 01:45:53 UTC 24 Dec, tool at `05c0bac`, PR #113 open):**
- Per day: 3 Nov runs 87, equal 87; 12 Nov runs 87, equal 87; 17 Nov runs 78, equal 78; 21 Nov runs 0; 26 Nov runs 87, equal 87.
- TOTAL: runs 339, equal 339, mismatched 0, errors before 0, errors after 0. `FX-23b PARITY PASS`.
- **Correction:** 21 Nov 2026 is a Saturday. My note called it "the trading day before the 25 Nov expiry", which was wrong, so four days were compared, not five.
- No run errored before the fix either, so these runs show the change leaves ordinary runs unchanged. The underflow case itself is covered by rehearsal V1–V3.
- The engine's apply condition is met.

**FX-23b applied and rebuild status (engine decision note 6a):**
- The operator applied FX-23b on 24 Dec, reported 07:59 IST. Read-back: length 10309, md5 `e3b0a6c261ca69a9494fee143ed5595c`, which is the new precondition for this view.
- The first NIFTY rebuild started at 08:00 and was stopped by the operator during the proof (82 rows), before the open. Nothing was written.
- Engine 08:45: rerun with `--proof-stride 2`, `python3 -u`, `nice -n 19`, a 90-minute limit, and a log at `runtime/fx23_rebuild_<SYMBOL>.log`. NIFTY first, then SENSEX, after 16:30 today or on 25 Dec. No code change.

**Tech-debt lines (engine 08:45):**
- `backfill_cycle.py history` checks market hours only at start, so a run started before 08:30 keeps going into market hours.
- It prints nothing per proof row, so its cost can't be read from a log.

**PR #113 (FX-23c: parity-tool literals and rehearsal echo line; commits `05c0bac`, `0f0ee0d`) merged as `69ca7e6`, reported Fri 25 Dec 08:27 IST.** The engine had asked for the PR so it could read it from origin. This register holds no record of the engine accepting it. It changes only the read-only tool and a test file; nothing in the capture path.

**FX-04 CLOSED (read Fri 25 Dec 08:32 IST, after the Thu 24 Dec seeder run):** the 2026-12-25 row reads `is_open` false, `holiday_name` Christmas, notes "closed (TD-FIX1-NEW-1, NSE/FAOP/71777)". The seeder's ignore-duplicates insert left the row as the UPDATE set it.

**FX-11 part 3 (24 Dec run):** option-chain FAIL (500) and gex-coverage WARN (500) again, plus the futures WARN. The end-of-day check does not look at `script_execution_log` for `DATA_ERROR` runs. **Proposed addition:** a check counting the day's `DATA_ERROR` runs per script (a WARN above 0), so a loss like 23 Dec is reported the next morning.

## Carried from v0.1 on 26 Dec (its sections 6 and 7, unchanged)

### Closed or not defects (v0.1 §6)

- **C9** (`gross_pin_parity` job): removed 19 Dec 12:36 IST. Twenty-five dead scheduled jobs removed the same day (register addendum 50).
- **A12** (rule card cannot judge "unchanged across cycles"), **B4** (2 Oct frozen cycles, excluded by rule), **B8** (history starts 5 Oct): accepted limits, not worked.
- Not defects: the Board is computed on the 5-minute cycle spot; SENSEX ΔOI is withheld by ruling; `equity_intraday_last` reads "not auditable" by design.

### What can compromise research, in one place (v0.1 §7)

| Research | Items |
|---|---|
| ENTRY-1F (forward, run in February from stored rows) | FX-02 (a suspended project stores nothing), FX-10, FX-11, FX-14, FX-17 |
| SENSEX diagnosis (used weeks) | FX-13, FX-15, FX-20 |
| Q1-R (window to 29 Jan) | FX-02, FX-11. **No fix may read a reserved index-day's values; see the brief** |

## Order of work (proposed)

1. FX-04: the closing read on Thu 24 Dec.
2. FX-05: when NSE publishes.
3. Batch 4 now (FX-51, FX-52, FX-53, FX-21, FX-22, FX-10, FX-17).
4. Batch 2 once the engine has entered it.
5. Batch 3.
6. Then the quick fixes: FX-12, FX-61, FX-37; then the silent ones: FX-10, FX-11, FX-14, FX-21.
