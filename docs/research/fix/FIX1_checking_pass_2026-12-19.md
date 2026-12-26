<!-- pk: lane=fix; git=meridian-engine:docs/research/fix/FIX1_checking_pass_2026-12-19.md -->

# FIX1 checking pass: first report (Sat 19 Dec 2026, 13:53 IST)

Fix lane (MR-FIX), session FIX1. Read first: PK Protocol v1.1, the FIX1 brief, register v0.1, the 18 Dec list, `STREAMS.md` (git v0.8 has the fix row as "prepared"). Code read at `meridian-engine` `main` `8df7de1` (19 Dec 13:19 IST). No fix applied. Nothing run on any box or database yet: every "state" below is from a code or record read today, unless it says "check".

## 1. Headline: a new P0, bigger than FX-01

**`trading_calendar.json` does not list Fri 25 Dec 2026 (Christmas) as a holiday.** NSE circular NSE/FAOP/71777 (12 Dec 2025) lists it as holiday 15 of 15; the January 15 election holiday was added later, so 2026 has 16. The file holds 15 entries and Christmas is the one missing. The S60 rebuild of the file (tech-debt history) listed 01-15 and omitted 12-25.

What follows, by the code:
- The rule engine (`trading_calendar.get_session_config_for_date`) reads 25 Dec as **open**.
- The seeder (cron `30 02 * * 1-5`, 14 days ahead, open days only) has very likely already written an **open row** for 25 Dec. The shared gate reads that row and says "trading day". Check 1.1 confirms or refutes.
- So on 25 Dec every gated job on the production box runs as on a trading day: chain ingest on the automated Dhan token, gamma, history, contracts. The 2 Oct closed day (B4) gave 83 frozen cycles the same way.
- `morning_readiness.py kite_remind` uses the same gate, so the operator will be **reminded to log in to Kite at 08:00, 08:15 and 08:30 on Christmas**, and the 09:30 summary will report failures. The standing manual rule for FX-01 ("no Kite login that morning") runs against the system's own reminders.
- **Q1-R:** the NIFTY expiry of Tue 29 Dec takes its two controls from the data's front expiry. With 25 Dec closed they are Thu 24 and Mon 28 Dec. Phantom rows dated 25 Dec could make 25 Dec look like a session to anything that derives sessions from data.
- Even with the json fixed, the seeder cannot remove an open row (it writes open days only), and while the box json still lacks the date, its next run would upsert the open row back. So the json must be on the box before the Mon 21 Dec 08:00 IST seeder run, and the row needs one `UPDATE`, as in S60.

This is **TD-FIX1-NEW-1**. It must be fixed before FX-01 can mean anything, because FX-01's gate reads the same calendar.

**TD-FIX1-NEW-2:** the json has **no 2027 holidays**. NSE had not published its 2027 circular by the time the sources I found were written (tentative lists only). Tue 26 Jan 2027 (Republic Day) is a NIFTY expiry weekday inside the Q1-R window; the seeder's 14-day horizon reaches it about 12 Jan.

## 2. FX-01 design (recorder calendar gate)

**Rule.** At its first step, after the existing early-exit check and **before the first Kite call** (`kite.profile()`), the recorder decides whether today (IST) is a closed day:
1. If today is listed in the recorder's own `special_sessions.json`: record (a special session overrides; the rule engine reads a weekend Muhurat as closed by ADR-020 Amendment A, and the recorder does record Muhurat).
2. Else ask the shared gate's **offline** path: the V18E rule engine over `trading_calendar.json`, the authority the table is seeded from (CLAUDE.md rule 18). Computed closed: exit 0 with state `CALENDAR_CLOSED`, a heartbeat, spool drained, no Kite call, no daily report.
3. Any error (file missing, import failure, bad date): **fail open**, log `CALENDAR_GATE_FAIL_OPEN`, and carry on exactly as today. The 09:20 closed-day check (D-4) stays as the second line.

**Why offline, not the table:** the recorder runs on the retail box as user `tape` with no database credentials, and it must not get the service-role key. The gate already has an offline path (`_resolve_absent_day`, `previous_trading_day`). The design adds one public function, `is_trading_day_offline(date_iso)`, to `core/trading_calendar_gate.py` (engine-owned), so nothing rolls its own copy.

**Where.** Recorder: `services/tape_runner/recorder.py` (`step()`, first-step block) plus one constant in `config.py`. Packaging: `install.sh` ships `core/__init__.py`, `core/trading_calendar_gate.py`, `trading_calendar.py` and `trading_calendar.json` with the app. `trading_calendar.py` uses only the standard library; the gate's `requests` import is already in the venv through `kiteconnect`. **Base: the running build `f6c3b7e` on `tape/recorder-1545` (tape-staging), not engine `main`:** `main`'s recorder is the older 15:30/15:40 profile.

**Who keeps the holiday list:** the engine, in `trading_calendar.json`, checked against the NSE circular (rule 18). The recorder's copy is as fresh as its last install. A holiday added later is unknown to it, and that fails toward recording, which is today's behaviour.

**Test cells** (offline, injected clock and calendar path, Kite stub that counts calls):

| Cell | Start | Expected |
|---|---|---|
| C1 | Fri 2026-12-25 08:50, valid-token stub | exit 0, `CALENDAR_CLOSED`, **zero** Kite calls |
| C2 | Sat 2026-12-26 11:50 (boot start) | same as C1 |
| C3 | Mon 2026-11-02 08:50 | records as today (profile called) |
| C4 | Sun 2026-11-08, listed in `special_sessions.json` | not refused; special window |
| C5 | calendar file missing or import error | fail open: records, `CALENDAR_GATE_FAIL_OPEN` |
| C6 | holiday, 08:10 start | early-exit path unchanged |
| C7 | holiday, 16:05 start | stop path, no Kite call |

**Red first:** on the unchanged tree, C1 and C2 must fail, because they call `profile()`. They also fail with the json as it is today (25 Dec open), which shows that TD-FIX1-NEW-1 comes first.

**Mutants:** gate removed; gate placed after `profile()`; special override removed (C4); fail-closed on error (C5); weekday-only rule with no holiday list (C1). One gap, stated: a UTC-date mutant cannot be caught, because inside 08:50 to 15:55 IST the UTC date equals the IST date.

**Risk.** A wrong closed verdict on a real trading day loses the day's raw tape, which cannot be recovered. The guards: closure only on a computed verdict, fail-open on error, special sessions first, and the calendar checked against the circular.

**Install window:** outside Mon to Fri 08:30 to 16:00 (the installer refuses inside it); capture-path rule 16:30 to 07:45 or weekends; retail rule: not before 16:10. The last slot before 25 Dec is **Thu 24 Dec after 16:30**.

**Fallback for 25 Dec if the gate is not in force** (recommended to be confirmed in writing either way):
- **F1 (no change, recommended):** no Kite login on 25 Dec. Thursday's token expires at 06:00 on 25 Dec, so at 08:50 the recorder gets `TOKEN_FAIL` (exit 78, no restart). This holds only if TD-FIX1-NEW-1 is fixed (so the 08:00 to 08:30 reminders stay silent) or the operator ignores those reminders.
- **F2 (only if a Kite login is needed that day):** stop `tape-runner.timer` on Thu 24 Dec after 16:30 and start it again on Fri 25 Dec after 16:10. `Persistent=true` then fires once, after the stop time, and the recorder stops before any Kite call.

## 3. P0 to P2: state today and the check that settles each

"Code" means read today at `8df7de1`; "check" means the command in section 4.

| ID | State 19 Dec (evidence) | Check | Fix plan (cause, change, test, who) |
|---|---|---|---|
| FX-01 | Open. The gate does not exist; the OFL plan asked for by Wed 16 Dec is not in PK or on any engine branch | 1.1, B3, B4, R2 | Section 2. OFL lane builds; engine applies gate and json; operator installs |
| FX-02 | Not checkable by the lane | Operator: Supabase billing page, banner present or gone | Operator pays or explains |
| FX-03 | Not checkable by the lane | Operator: Edge Functions list empty, or the secret changed | Operator deletes or rotates; no secret in chat |
| FX-10 | Code: VIX now comes from Dhan (`fetch_india_vix_dhan.py`, S109) as the **live** value; no writer stores the **official close**; `compute_volatility_metrics_local.py` and `run_read1_stage0.py` still look for `india_vix_daily` and `india_vix_history` | 1.2, 1.3, B8 | Writer: a daily post-close job writing the official close (Dhan previous-close field read the next morning, or a separate source) with a `data_contracts` row; fill from 27 Nov; drop or document `india_vix_daily`. Engine applies |
| FX-11 | Code: the check runs 06:15 IST Tue to Sat for the previous trading day and alerts via `bin/eod_alert.sh` (Telegram plus a sentinel file). The 15 Dec run judged Mon 14 Dec (NIFTY reserved) | 2.1 | Cause from the FAIL lines; then fix or recalibrate that floor |
| FX-12 | **Cause found in code:** `check_contracts_shadow.py` opens every intraday product at the one session open (09:15). Futures OI and tape have no row at 09:15, so their newest row is yesterday's and the age test says MISSING. `session_end_ist` already exists per contract; there is no start | 2.2 | Add `session_start_ist` to `data_contracts` (engine DDL), and in `own_status` return CLOSED before a product's own start. Test: the 09:15 cycle with no row today reads CLOSED; 09:25 with no row reads MISSING |
| FX-13 | **Partly closed in code:** `S110_OI_GUARD` in `ingest_option_chain_local.py` (from 15 Dec) refetches a stale reply twice and writes nothing if it stays stale. Still open: the rebuild of 16 to 19 Nov (167 runs) | B5 | Engine runs the rebuild (16 to 19 Nov is Q1-R free) and counts it; the guard needs box evidence that it is deployed |
| FX-14 | Open; not read | 2.3 | Cause per missing minute; whether the miss is recorded |
| FX-15 | Open; not read. 21 Oct is a free day | 3.1 | One read of that day's execution log; Fyers pull or register as lost |
| FX-16 | The note exists (`claude/engine_to_retail_kite_token_cancelled_2026-12-16.md`); delivery not recorded | Engine confirms | Engine passes it; retail fixes; five clean mornings |
| FX-17 | **Content merged:** `services/futoi` has the same tree hash on `main` and on `foi/live-ingest` (`00e0e0e`). Open: what the unit runs from | B7 | Repoint the unit to a `main`-based tree, or accept it in writing as identical content |
| FX-18 | Open. 3 Dec is a SENSEX expiry day (breadth carries no index values, but counts only) | 2.4 | Gap-fill repairs a partly filled date; test with a half day |
| FX-19 | Open. 7 Dec is NIFTY reserved | 2.5 | Statuses only; close as not reproducible if the log has nothing |
| FX-20 | Open; October is free | 3.2 | Count runs by day with zero bids on the second expiry |
| FX-30 | Unchanged (Board on V1); needs the operator's approval | — | Engine step 13 |
| FX-31 | Ruling owed | — | Operator |
| FX-32 | OFL lane | — | OFL close |
| FX-33 | Operator's GitHub setting | Operator: branch rule page | Change, or accept in writing |
| FX-34 | 11 Mar is free | 3.3 | Correct or explain, with FX-10 |
| FX-35 | Engine-owned shadow column | — | Engine |

**FX-61 (P4), found in passing:** `run_read1_stage1.py` with no arguments opens `...-vixofficial.jsonl`, but `run_read1_stage0.py`'s default writes `...-vixstored.jsonl`. So it crashes with file-not-found. Fix: give stage 1 the same `--vix` option and default.

## 4. Checks, by machine

**Batch 1: now (no reserved index-day value)**

Supabase SQL editor, one statement per run:
- 1.1 `select trade_date, is_open, open_time, holiday_name, notes from public.trading_calendar where trade_date between '2026-12-21' and '2027-01-31' order by trade_date;`
- 1.2 `select table_name, column_name, data_type from information_schema.columns where table_schema = 'public' and table_name in ('india_vix_history','india_vix_daily','cycle_health','futures_oi_1m','tape_live_cycle','market_breadth_intraday','script_execution_log') order by table_name, ordinal_position;`
- 1.3 `select count(*) from public.india_vix_daily;`

Production box (`ssm-user@ip-172-31-35-90`, bash): B1 identity and time; B2 repo head; B3 json has 25 Dec and any 2027; B4 what the rule engine decides; B5 guard present and firing (counts); B7 FOI tree and unit; B8 VIX cron lines.

Retail box (`ubuntu@ip-172-31-30-166`, bash): R1 identity and time; R2 installed app and timer.

**Batch 2: touches reserved index-days. Counts, times and statuses only. Sent to the engine for the access register before it runs.**
- 2.1 FX-11: `eod_health_check.log` lines with VERDICT, [FAIL] or [WARN] for the 15 Dec run (judges 14 Dec: NIFTY reserved).
- 2.2 FX-12: `cycle_health` product and status at the 09:15 and 09:20 cycles, 14 to 18 Dec, for futures-OI and tape products.
- 2.3 FX-14: minutes or cycles present per day, 16 and 17 Dec, futures OI and tape (SENSEX reserved both days).
- 2.4 FX-18: breadth row count, 3 Dec (SENSEX expiry).
- 2.5 FX-19: runner statuses 15:05 to 15:30 on 7 Dec (NIFTY reserved).
The statements for 2.2 to 2.5 are written after 1.2 gives the column names.

**Batch 3: free days, after 1.2.** 3.1 FX-15 (21 Oct execution log, counts by script); 3.2 FX-20 (October SENSEX, counts by day); 3.3 FX-34 (11 Mar official VIX row).

## 5. For the engine

1. **TD-FIX1-NEW-1 before Mon 21 Dec 08:00 IST:** add `{"date": "2026-12-25", "name": "Christmas"}` to `trading_calendar.json`, with a test that `get_session_config_for_date('2026-12-25').is_open` is False and that 2026 holds the 16 dates of the circular (red on today's tree). Then merge, pull on the production box and Local, and run one `UPDATE` of the 25 Dec row to `is_open = false` after 1.1 shows it.
2. TD-FIX1-NEW-2: the 2027 holidays, once NSE publishes, before about 12 Jan.
3. Q1-R: enter batch 2 in the access register; confirm that the NIFTY 29 Dec controls are Thu 24 and Mon 28 Dec.
4. STREAMS: the fix row is "prepared". The operator opened the lane today (13:21 IST). Move the register and brief to `claude/fix/` (engine's files).
5. TD-FIX1-NEW-3: the running recorder (`f6c3b7e`) is not on any `meridian-engine` origin branch; FX-01's patch must be cut from tape-staging.
6. TD-FIX1-NEW-4 (low): the json gives Muhurat 2026 as 18:15 to 18:30; the recorder's file gives 14:20 to 15:40 F&O and cites NSE/FAOP/76940. One of them is wrong.
