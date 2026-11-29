<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/step11/engine_step11_gate_v3_2026-11-27.md -->
# Step 11 gate, v3: the eight checks, evidence, and the run list

**Lane:** engine (MR-ENGINE). **v2 written:** Fri 2026-11-27, after the operator's rulings of 07:28 IST. Replaces `engine_step11_gate_2026-11-27.md`.
**Done this round, all offline, none on production:** the hook replay and fault-injection test, the patch round-trip test, the D1 scratch rehearsal. **Claude ran no SQL on production.** The files built are listed at the end.
**Sources read:** git `origin/main` `84fbe14`; `run_option_snapshot_intraday_runner.py`; `core/execution_log.py`; the pin lane's V-2 result and pre-registration (PK).

## Results of 27 Nov (this section supersedes the verdicts below where they differ)

All runs by the operator; Claude ran no SQL on production. Box runs from `~/v2-backfill` (`pin/v2-check` at `2574709`; script and `gamma_v2.py` identical to `main` `84fbe14`), engine `.env` sourced in a subshell.

| # | Check | Result | State |
|---|---|---|---|
| 1 | V1 identical with V2 enabled | Offline replay, 486 of 486 golden runs, with the time-bounded hook; mutant caught | Shown offline (Python 3.13; not run on the box's 3.10.12) |
| 2 | Run and expiry identity | R1, 08:05 IST: `run_id`, `symbol`, `ts`, `expiry_date` on all four tables, `gamma_metrics` included | **Closed** |
| 3 | No shared view changes source | R2b: 0 rows. R2 "before": 84 views, no materialized views, no `v_gex2_*` | Half. Closes when R2 is repeated after the hook has run a day and matches |
| 4 | V1 checks still work | Offline: contract, replay, self-test pass. Import-purity test not runnable in the sandbox | Closes with R3 after the hook has run a day |
| 5 | `p3b2` catches planted faults | D1 on production 18:28 IST: 7 of 7 PASS, every line equal to the scratch rehearsal. Count 19,224 before and after; no FAIL row left on 25 Nov | **Closed** |
| 6 | Interrupted write; second `--apply` | Dry run 174 runs, 32,934 strike rows, `already=0`. Kill at 45 s: 6,000 strike rows, 0 run rows. Recovery: 174 and 32,934 exactly, 85 s. Sweep: V0 to V4 OK on 174. Second `--apply` over 24 to 26 Nov: 348 `already`, nothing built or written; both fingerprints identical before and after | **Closed.** 24 Nov has no stored runs, so two written days were covered, not three |
| 7 | V2 failure cannot stop V1 | Time bound built (`write_v2_bounded`, `MERDIAN_GAMMA_V2_TIMEOUT_S`, default 10 s). Offline: 3 s hang with bound 1 s returns in 1.0 s, V1 unchanged; `BaseException` contained; 4 mutants caught | Shown offline. Not in git, not on the box |
| 8 | Rollback | Patch round trip byte-identical (LF, CRLF); ordered procedure accepted | Code half shown offline; database half is the procedure |

**Timeout value: 10 s stands.** R4 (10 days, 609 runs per symbol): the whole V1 gamma step takes p50 5.9 / 6.0 s, p99 7.8 / 8.0 s, max 8.9 / 11.1 s (NIFTY / SENSEX), against the runner's 240 s limit. With the bound, the worst case is about 21 s. The backfill wrote about 68 requests of up to 500 rows in about 59 s, so at most about 0.9 s per request; the hook makes 2 smaller requests. Per-request time is derived from those totals, not measured directly.

**The 26 Nov V2 rows are kept** (operator's ruling). `gex_run_v2` now holds 19,224 backfilled runs, 2026-05-25 to 2026-11-26.

**Not done:** the timeout patch and the two test files are not in git; nothing was run on the box's Python 3.10.12; checks 3 and 4 can only be completed after the hook is on.

## Rulings applied

| Ruling | Done |
|---|---|
| Offline builds approved | Built and run (checks 1, 7, 8 and D1). Results below |
| 26 Nov V2 write approved, keep rows if recovery passes | In the run list. Step 9 (delete) is now only for a failed recovery |
| `gex_strike_v2` fingerprint in step 8 | Added: count, sum of `net_cr`, latest `created_at` (both V2 tables have the column) |
| R1, R2, R2b approved; per-view R2 | R2 is now per view (view name and md5 of its definition) |
| D1 not on production until rehearsed | Rehearsed on scratch; **your prediction was right** (ambiguity error); fixed text below |
| Hook timeout required before live | Caller read; latency measured offline; value proposed (section "Hook timeout") |
| Rollback order accepted | Check 8 |
| Write nothing to PK | Nothing written |

## Summary

| # | Check | Evidence now | Verdict |
|---|---|---|---|
| 1 | V1 output identical with V2 enabled | **Replay test built and passing: 486 of 486 golden runs, A = B = C** on V1 payloads, exit code, stdout (hook lines named). Mutant caught | **Shown offline.** Not shown on the box or with production history reads |
| 2 | Run and expiry identity | V2 DDL; V1 `gex_strike_snapshots` DDL (2026-05-25) | V2 yes, V1 strike table yes; `gamma_metrics` open until R1 |
| 3 | No shared view changes its source | V2 SQL creates no view | Open until R2 before and after, and R2b |
| 4 | Existing V1 checks still work | Offline suite passes now (contract, replay, selftest); `p3b` rows (R3) | Offline suites cannot see the hook; R3 closes it |
| 5 | `p3b2` catches planted faults | **D1 rehearsed on scratch: 7 of 7 PASS; a mutated checker fails case 6** | Shown on scratch. Production run is yours, after you read this |
| 6 | Interrupted write recovers; second `--apply` idempotent | Design only | Operator run list below |
| 7 | A V2 failure cannot stop V1 | **Fault-injection cases passing; mutant caught.** Two findings: an unbounded hang does stop the V1 pipeline (caller read); a `BaseException` escapes | **Not safe live until the timeout is in** |
| 8 | Rollback stops V2 being read, deletes no history | **Patch round trip passing (LF and CRLF, byte-identical after revert)**; ordered procedure | Code half shown; database half is the procedure |

## 1. V1 output identical with V2 enabled

**Built:** `tests/test_gamma_v2_hook_isolation.py`. It runs the real `compute_gamma_metrics_local.main()` on every frozen golden chain with a fake database client, three ways: A the committed script; B the patched script with `MERDIAN_GAMMA_V2` unset; C patched, flag on. It compares, per run, every payload sent to `gamma_metrics` and `gex_strike_snapshots` (canonical JSON), the exit code, and stdout.
**Result (Python 3.13 here; the box is 3.10.12):** 486 runs, six golden days: A = B = C on all three; with the hook on, all 486 reached status `OK` (so the hook was exercised, not skipped).
**Control that can fail:** mutant M1, a hook that truncates the chain before V1 reads it: check 1 reports 10 problems on 3 runs.
**What it does not show:** the fake client, execution log and dotenv are stubs; V1's history reads return nothing, so values differ from production but A, B and C see the same inputs; fixtures hold the front expiry only, three of six days are expiry days.
**Two things the test names rather than hides:** (1) only `gamma_metrics.created_at` is blanked (it is `datetime.now()`); (2) **the hook adds one stdout line per run** (`gamma_v2_status=...`; with the flag on also `gex_strike_v2_rows_written=...`). The runner logs stdout and extracts a run id only from the ingest step, so I expect no effect; I did not run the runner.

## 2. Run and expiry identity

V2: `gex_strike_v2` `run_id`, `expiry_date`, unique `(run_id, strike, expiry_date)`; `gex_run_v2` unique `(run_id, symbol, expiry_date)`. V1: `gex_strike_snapshots` has both and `uq_gss_run_strike_expiry` (its 2026-05-25 DDL; later changes not read). `gamma_metrics` is upserted on `(symbol, ts)` and carries `run_id`; its DDL is not in `sql/`, so `expiry_date` there is unverified. **R1** settles it. R1 is validated on scratch (returns the identity columns of all four tables).

## 3. No shared view changes its source version

The V2 SQL creates two tables and grants, no view. **R2 (per view) before the hook runs, and again after it has run for a day; any difference names the view.** R2b (the ADR's 4c listing) expects 0 rows. R2b was validated on scratch with a planted case: a view named `v_gex2_demo` on `gex_run_v2` is ignored; a view named `v_bad` on it is listed.

## 4. Existing V1 checks still work

Run now on a clean extract of `84fbe14`: `tests/test_merdian_compute_contract.py` CONTRACT ALL PASS; `tests/test_gamma_v2_selftest.py` SELFTEST PASS, 28 mutants; `tests/replay/replay_contracts.py --check` REPLAY CHECK PASS. **They read frozen fixtures and cannot see the hook**; they show the V1 core and contract scoring are unchanged. The V1 database checker `p3b_invariant_checks` is untouched by ADR-033; **R3** shows its rows keep arriving per run after the hook is on.

## 5. `p3b2` catches planted faults: D1

**Rehearsed** on a scratch Postgres 16: the repo's V2 DDL and the `p3b2` file applied as written; one golden NIFTY day (2026-09-29: 78 runs, 11,208 stored strike rows, 44,388 chain legs) loaded; V2 rows built with the repo's `gamma_v2` stored-row builder (78 runs, 0 input errors); a clean sweep of all 78 gave V0 to V4 `OK` on every run. **Your prediction was right:** the text I sent fails with `column reference "n" is ambiguous` (the variable `n` and the column `n` of `pick`). Fixed: variables prefixed `v_`, the column renamed `rn`; each plant now counts the rows it changed and a case that changed none is a `FAIL`; a guard stops if fewer than 7 runs are in the window; the `gross_top_share` plant moves down when the share is above 0.5 so the 0-to-1 check cannot be violated.
**Rehearsal result:** 7 of 7 `PASS`; counts of both V2 tables, the sum of `net_cr` and the check table were identical before and after (the rollback held).
**Control that can fail:** with `p3b2_sweep` mutated to ignore a change in `oi_call`, D1 reported `FAIL` on case 6 and `PASS` on the others; the original function restored gave 7 of 7 again.
**The production text differs from the scratch text only by the date** (`2026-11-25` for `2026-09-29`; checked with `diff`). Window is NIFTY runs between 10:00 and 11:00 IST. The block deletes any stored check rows for the 7 runs it uses (inside the transaction, rolled back). One statement. After 15:40 IST.

```sql
DO $t$
DECLARE
  v_rid uuid; v_rts timestamptz; v_n int; v_res text; v_verdict text; v_swept int; v_out text := ''; v_planted int;
  v_must text[];
  v_labels text[] := ARRAY['control, no fault','strike net_cr +1','strike row deleted','run row deleted','run gross_top_share shifted 0.01','strike oi_call +1','strike gamma_legs both->call_only'];
BEGIN
  CREATE TEMP TABLE pick ON COMMIT DROP AS
  SELECT run_id, symbol, expiry_date, ts, row_number() OVER (ORDER BY ts) AS rn
  FROM gex_run_v2
  WHERE symbol = 'NIFTY' AND rule_version = 'v2-1.2-gss'
    AND ts >= '2026-11-25 10:00+05:30' AND ts < '2026-11-25 11:00+05:30';
  IF (SELECT count(*) FROM pick) < 7 THEN
    RAISE EXCEPTION 'P3B2 PLANTED-FAULT TEST: fewer than 7 runs in the window (found %); nothing was changed', (SELECT count(*) FROM pick);
  END IF;
  DELETE FROM p3b2_invariant_checks WHERE run_id IN (SELECT p.run_id FROM pick p WHERE p.rn <= 7);
  FOR v_rid, v_rts, v_n IN SELECT p.run_id, p.ts, p.rn FROM pick p WHERE p.rn <= 7 ORDER BY p.rn LOOP
    v_planted := 1;
    IF v_n = 2 THEN
      UPDATE gex_strike_v2 SET net_cr = net_cr + 1 WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.in_map ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 3 THEN
      DELETE FROM gex_strike_v2 WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.in_map ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 4 THEN
      DELETE FROM gex_run_v2 WHERE run_id = v_rid;
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 5 THEN
      UPDATE gex_run_v2 SET gross_top_share = CASE WHEN gross_top_share > 0.5 THEN gross_top_share - 0.01 ELSE gross_top_share + 0.01 END WHERE run_id = v_rid AND gross_top_share IS NOT NULL;
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 6 THEN
      UPDATE gex_strike_v2 SET oi_call = oi_call + 1 WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.in_map ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 7 THEN
      UPDATE gex_strike_v2 SET gamma_legs = 'call_only' WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.gamma_legs = 'both' ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    END IF;
    SELECT public.p3b2_sweep(v_rts + interval '3 minutes 30 seconds', interval '4 minutes', interval '3 minutes') INTO v_swept;
    v_must := CASE v_n WHEN 2 THEN ARRAY['V1','V2'] WHEN 3 THEN ARRAY['V1','V2'] WHEN 4 THEN ARRAY['V0'] WHEN 5 THEN ARRAY['V3','V4'] WHEN 6 THEN ARRAY['V1'] WHEN 7 THEN ARRAY['V1'] ELSE ARRAY[]::text[] END;
    SELECT string_agg(c.check_id || '=' || c.status, ' ' ORDER BY c.check_id) INTO v_res FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid;
    IF v_planted <> 1 THEN
      v_verdict := 'FAIL (fault not planted: ' || v_planted || ' rows changed)';
    ELSIF v_n = 1 THEN
      v_verdict := CASE WHEN NOT EXISTS (SELECT 1 FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid AND c.status = 'FAIL')
                         AND EXISTS (SELECT 1 FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid AND c.check_id = 'V0' AND c.status = 'OK') THEN 'PASS' ELSE 'FAIL' END;
    ELSE
      v_verdict := CASE WHEN NOT EXISTS (SELECT 1 FROM unnest(v_must) m WHERE NOT EXISTS (SELECT 1 FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid AND c.check_id = m AND c.status = 'FAIL')) THEN 'PASS' ELSE 'FAIL' END;
    END IF;
    v_out := v_out || v_n || ' ' || v_labels[v_n] || ' | swept=' || v_swept || ' | ' || coalesce(v_res, 'no rows') || ' | ' || v_verdict || E'\n';
  END LOOP;
  RAISE EXCEPTION E'P3B2 PLANTED-FAULT TEST (everything rolled back)\n%', v_out;
END
$t$;
```
**Expected:** an error whose text lists seven lines ending in `PASS`:
```
1 control, no fault | swept=1 | V0=OK V1=OK V2=OK V3=OK V4=OK V5=INFO | PASS
2 strike net_cr +1 | swept=1 | V0=OK V1=FAIL V2=FAIL V3=FAIL V4=OK V5=INFO | PASS
3 strike row deleted | swept=1 | V0=OK V1=FAIL V2=FAIL V3=FAIL V4=OK V5=INFO | PASS
4 run row deleted | swept=1 | V0=FAIL V1=OK V2=NOT_COMPUTED V3=NOT_COMPUTED V4=NOT_COMPUTED V5=INFO | PASS
5 run gross_top_share shifted 0.01 | swept=1 | V0=OK V1=OK V2=OK V3=FAIL V4=FAIL V5=INFO | PASS
6 strike oi_call +1 | swept=1 | V0=OK V1=FAIL V2=OK V3=OK V4=OK V5=INFO | PASS
7 strike gamma_legs both->call_only | swept=1 | V0=OK V1=FAIL V2=OK V3=OK V4=OK V5=INFO | PASS
```
(That is the scratch output; production should match on the asserted checks and on `swept=1`; the unasserted columns may differ on real data.) A `FAIL` anywhere means `p3b2` missed a planted fault. Afterwards, `select count(*) from gex_run_v2 where rule_version = 'v2-1.2-gss'` must equal its value before.

## 6. Check 6: run list

See "Run list" below.

## 7. A V2 failure cannot stop V1 (check 7)

**Built:** the same test file, cases with the flag on and the fake client misbehaving on the V2 tables only. All assert V1 payloads and exit code equal the baseline: strike upsert raises (status `WRITE_ERROR`); run-row upsert raises (strike rows written, no run row: the state `p3b2` V0 reports and the backfill repairs); import of `gamma_v2_writer` fails; `write_v2` itself raises (the hook's outer handler prints `HOOK_ERROR`); V2 input error, two spots (status `INPUT_ERROR`); `--shadow` (`SKIPPED_SHADOW`, no V2 write); flag unset (`DISABLED`). **All pass.**
**Control that can fail:** mutant M2, the hook's `except Exception` narrowed to `ZeroDivisionError`: the `write_v2 itself raises` case fails (V1's exit code and stdout change, no `HOOK_ERROR` printed).
**Findings, not assertions:**
1. **A hang is not contained.** In the test a 3 s V2 hang kept `main()` 3.0 s. V1 writes were already done and equal the baseline. In the real runner the effect is larger, read from `run_option_snapshot_intraday_runner.py`: the gamma step is blocking with `TIMEOUT_GAMMA = 240`; on timeout it tries the next argument variant (three variants), so a hang can cost up to 3 × 240 s; then it raises `RuntimeError`; `run_live_cycle_for_symbol` has no handler, so **the symbol's volatility, momentum, state and signal steps do not run that cycle and the other symbol is skipped**; `main()` logs `CYCLE ERROR` and waits for the next 5-minute boundary. V1 rows for that run are already written; the V1 pipeline downstream of gamma is what stops. I read the runner in git; I did not confirm on the box that it is the one in use.
2. **A `BaseException` from the V2 client escapes `main()`** (`SystemExit` in the test); V1 writes still equal the baseline. A kill by timeout is a signal and is not catchable in any case.
**Verdict:** the hook is not safe to enable until the timeout below is in.

## 8. Rollback (check 8)

**Code half, built:** `tests/test_gamma_v2_hook_patch_roundtrip.py`, on a scratch copy, LF and CRLF: dry run changes nothing; `--apply` changes it and it still compiles; a second `--apply` is refused; `--revert` restores the file **byte for byte** (sha256 equal); a second `--revert` is refused. Controls that can fail: a script missing an anchor is refused by `--apply`; a hand-edited insertion is refused by `--revert`; the hash comparison reports a difference on an altered file. Passing.
**Ordered procedure (accepted):** 1. `cron.unschedule('p3b2_invariants')`. 2. Unset `MERDIAN_GAMMA_V2` in the writer's environment. 3. Drop any `v_gex2_*` view (views only). 4. Only if the code must go: `python -B scripts/gamma_v2_writer_hook_patch.py --revert`. 5. Verify: V1 run count per day unchanged; `gex_run_v2` and `gex_strike_v2` counts stop growing and do not fall (step 8 fingerprints); R2 per-view list has no `v_gex2_*`. None of steps 1 to 4 deletes rows. The `DROP TABLE` and `DELETE` statements in the SQL headers are not rollback.

## Hook timeout (required before live)

- **Caller (read):** `run_option_snapshot_intraday_runner.py`, `run_with_fallbacks("compute_gamma_metrics_local.py", [[run_id, symbol], [symbol, run_id], [run_id]], timeout=TIMEOUT_GAMMA)`, `TIMEOUT_GAMMA = 240`, `non_blocking=False`, run once per symbol per 5-minute cycle, NIFTY then SENSEX. Effects of a stall: finding 1 above.
- **Normal latency, measured offline:** across the 486 golden runs the V2 build takes 1.5 ms median, 1.7 ms at the 95th percentile, 3.0 ms worst; **2 requests per run** (one strike upsert, one run-row upsert; 116 strike rows median, 176 maximum, 45 KB median and 66 KB maximum payload). **Network latency to the database cannot be measured from here.** Two ways to get it: R4 below gives V1's own script duration on the box (V1 makes several: the chain read, three history reads, a second chain read, two upserts); and step 6 of the run list prints the backfill's `elapsed_s` on real writes, from which an upper bound per request is `elapsed_s` divided by the number of requests (reads plus chunks).
- **Proposed value: 10 seconds**, as the bound on the whole V2 write, implemented by running `write_v2` in a daemon thread and joining it with that timeout; on expiry the hook prints `gamma_v2_status=TIMEOUT` and the script goes on. Reason: two requests of a few hundred milliseconds each would be a few percent of 10 s; the worst case adds 10 s per symbol per cycle (20 s of a 300 s cycle) instead of up to 720 s. Make it an environment value (`MERDIAN_GAMMA_V2_TIMEOUT_S`, default 10) so it can change without a code change. I will set the final figure only after R4 and the step 6 timing; if V1's own p99 is already near 100 s the bound must be tighter. A timed-out write can leave strike rows without a run row; V0 reports it and the backfill repairs it.
- **Not built.** It changes `gamma_v2_writer.py` and the patch script (the call in insertion I3). Your word to build it; the replay test already has `--expect-bound S` to assert it.
- **Pin lane conformance:** **the hook file was not inside the pin lane's check.** Their V-2 check (PASS at three commits; the last `a9b38bc`, `gamma_v2.py` sha256 `e71f4d73…`) compared `merdian_compute/gamma_v2.py` only: the rule's arithmetic and the chain-built against stored-row-built rows. `gamma_v2_writer.py` and the patch script do not appear in it; I found no reference in `docs/research/pin_proof`. A timeout changes only the writer and the patch, not `gamma_v2.py`, so **I do not think the check is re-run.** What it never covered, and still does not: how the writer assembles the stored row (identity columns, `dte`, `spot`, `rule_version`, `n_dup_legs`). That is covered by `p3b2` V1 (a SQL recomputation) once V2 rows land. If you want the pin lane to extend its check to the writer, that is a new check, not a re-run.

## Read-only runs for you (approved: R1, R2, R2b; R3 and R4 need your word)

**R1. Identity columns.** Validated on scratch.
```sql
select table_name, column_name, data_type
from information_schema.columns
where table_schema = 'public' and table_name in ('gamma_metrics', 'gex_strike_snapshots', 'gex_strike_v2', 'gex_run_v2')
  and column_name in ('run_id', 'expiry_date', 'ts', 'symbol')
order by table_name, column_name;
```
**R2. Per-view fingerprint (view name and md5 of its definition).** Paste now; run again after the hook has run for a day; sort both by name and compare; a difference names the view. Validated on scratch.
```sql
select 'view' as kind, viewname as name, md5(definition) as def_md5 from pg_views where schemaname = 'public'
union all
select 'matview', matviewname, md5(definition) from pg_matviews where schemaname = 'public'
order by 1, 2;
```
**R2b. ADR-033 dependency listing (4c).** Expect 0 rows. Validated on scratch (a `v_bad` view is listed, a `v_gex2_` view is not).
```sql
SELECT DISTINCT dep.relname AS dependent, src.relname AS depends_on
  FROM pg_depend d JOIN pg_rewrite r ON r.oid = d.objid JOIN pg_class dep ON dep.oid = r.ev_class
  JOIN pg_class src ON src.oid = d.refobjid
 WHERE d.refclassid = 'pg_class'::regclass AND src.relname IN ('gex_strike_v2', 'gex_run_v2')
   AND dep.oid <> src.oid AND dep.relname NOT LIKE 'v\_gex2\_%' ESCAPE '\';
```
**R3. V1 checker rows per day** (after the hook has run a day, against the days before). Column names are from `sql/2026-10-12_s96_p3b_invariant_checks.sql`.
```sql
select (ts at time zone 'Asia/Kolkata')::date as d, status, count(*) as n
from public.p3b_invariant_checks
where kind = 'check' and ts >= now() - interval '10 days'
group by 1, 2 order by 1, 2;
```
**R4. V1 gamma-step duration on the box**, for the timeout value. Column names from `core/execution_log.py`; the table's DDL I did not read.
```sql
select symbol, count(*) as n, round(percentile_cont(0.5) within group (order by duration_ms)) as p50_ms,
       round(percentile_cont(0.95) within group (order by duration_ms)) as p95_ms,
       round(percentile_cont(0.99) within group (order by duration_ms)) as p99_ms, max(duration_ms) as max_ms
from public.script_execution_log
where script_name = 'compute_gamma_metrics_local.py' and started_at >= now() - interval '10 days' and duration_ms is not null
group by symbol order by symbol;
```

## Run list for after 15:40 IST: check 6

Box, as the engine user, repo root, Fri 27 Nov after 15:40 IST. **Writes V2 rows for 2026-11-26** (stamp `v2-1.2-gss`) to production tables nothing reads. Approved; kept if recovery passes. Counts marked `<…>` are read from the dry run, not recalled.

1. Dry run; record N (runs), I (input_error), B (built), R (strike_rows), X (read_rows):
```
( ulimit -v 700000; python3 -B backfill_gamma_v2_from_gss.py --from 2026-11-26 --to 2026-11-26 )
```
   Expect `mode=DRY RUN (nothing is written) rule_version=v2-1.2-gss symbols=['NIFTY', 'SENSEX']`; `2026-11-26 runs=<N> already=0 input_error=<I> built=<B> strike_rows=<R> written_runs=0 read_rows=<X>`; `INPUT ERROR RUNS: <I>`; `BACKFILL DRY RUN FINISHED`. `already=0` is required.
2. Independent count of runs (expect N):
```sql
select count(distinct run_id) as runs from gex_strike_snapshots where ts >= '2026-11-26 00:00+05:30' and ts < '2026-11-27 00:00+05:30';
```
3. State of 26 Nov in both V2 tables (expect `0 | 0`):
```sql
select (select count(*) from gex_run_v2 where ts >= '2026-11-26 00:00+05:30' and ts < '2026-11-27 00:00+05:30') as run_rows, (select count(*) from gex_strike_v2 where ts >= '2026-11-26 00:00+05:30' and ts < '2026-11-27 00:00+05:30') as strike_rows;
```
4. Interrupted write (slowed so the kill lands in the write phase; hard kill after 45 s):
```
( ulimit -v 700000; timeout -s KILL 45 python3 -B backfill_gamma_v2_from_gss.py --from 2026-11-26 --to 2026-11-26 --apply --pause 2 )
```
   Expect `Killed`; no `BACKFILL APPLY FINISHED`.
5. State after the kill (step 3 statement). **Valid only if** `strike_rows` > 0 and `run_rows` = 0 (a symbol's run rows are written after all its strike rows). If `strike_rows` is 0 the kill came in the read phase: use `timeout -s KILL 90`. If `run_rows` > 0 the kill came late: delete the day (step 9) and repeat with a smaller timeout.
6. Recovery, no pause, no kill. **Record `elapsed_s`** (the hook-timeout input):
```
( ulimit -v 700000; python3 -B backfill_gamma_v2_from_gss.py --from 2026-11-26 --to 2026-11-26 --apply )
```
   Expect `2026-11-26 runs=<N> already=0 input_error=<I> built=<B> strike_rows=<R> written_runs=<B> read_rows=<X> elapsed_s=<s>` and `BACKFILL APPLY FINISHED`.
7. State after recovery (step 3 statement): expect `run_rows = <B>` and `strike_rows = <R>` exactly. Then the checker on that day (writes check rows, as your earlier hand sweeps did; duration not measured):
```sql
select public.p3b2_sweep('2026-11-27 00:00+05:30'::timestamptz, interval '24 hours', interval '3 minutes') as runs_swept;
```
   Expect V0, V2, V3, V4 `OK` on every run; V1 `OK` or `NOT_COMPUTED`.
8. Second `--apply` over written days. **Before and after, both fingerprints** (expect identical):
```sql
select (ts at time zone 'Asia/Kolkata')::date as d, count(*) as run_rows, sum(net_cr)::numeric(30,4) as sum_net, max(created_at) as last_created from gex_run_v2 where ts >= '2026-11-24 00:00+05:30' and ts < '2026-11-27 00:00+05:30' group by 1 order by 1;
```
```sql
select (ts at time zone 'Asia/Kolkata')::date as d, count(*) as strike_rows, sum(net_cr)::numeric(30,4) as sum_net, max(created_at) as last_created from gex_strike_v2 where ts >= '2026-11-24 00:00+05:30' and ts < '2026-11-27 00:00+05:30' group by 1 order by 1;
```
```
( ulimit -v 700000; python3 -B backfill_gamma_v2_from_gss.py --from 2026-11-24 --to 2026-11-26 --apply )
```
   Expect each day line `built=0 strike_rows=0 written_runs=0` and `already = runs − input_error`; `TOTAL` with `built=0 strike_rows=0 written_runs=0`. Re-run the two fingerprint statements: **identical** `count`, `sum_net` and `last_created` on every day in both tables (an unchanged `last_created` shows no row was rewritten). Any difference is a failure of idempotency.
9. **Only if recovery fails** (you keep the 26 Nov rows if it passes). Two statements, `gex_strike_v2` first:
```sql
DELETE FROM public.gex_strike_v2 WHERE rule_version = 'v2-1.2-gss' AND ts >= '2026-11-26 00:00+05:30' AND ts < '2026-11-27 00:00+05:30';
```
```sql
DELETE FROM public.gex_run_v2 WHERE rule_version = 'v2-1.2-gss' AND ts >= '2026-11-26 00:00+05:30' AND ts < '2026-11-27 00:00+05:30';
```
**Not shown by this test:** the live hook's own interruption path (the offline cases cover the failing run-row upsert, not a kill between the two writes); concurrency with the live writer (it is off).

## Files built (offline, in the delivery, not in git or PK)

| File | For | Result |
|---|---|---|
| `tests/test_gamma_v2_hook_isolation.py` | checks 1 and 7 (`--quick` is 72 runs in 10 s; full 486 runs in 20 s) | PASS, 2 mutants caught |
| `tests/test_gamma_v2_hook_patch_roundtrip.py` | check 8, code half | PASS, LF and CRLF, 3 controls |
| `d1_p3b2_planted_fault_REHEARSED.sql` | D1, production date | 7 of 7 on scratch |
| `d1_scratch_variant_2026-09-29.sql` | D1 as rehearsed | differs only by the date |

Both tests run from the repo root, standard library only; the first needs the `tests/golden` fixtures. I could not commit them (the clone is read-only); they need to go into the repo by your hand or a push I am allowed.

## What needs your word

1. Build the hook timeout (writer and patch), then rerun the replay test with `--expect-bound 12`.
2. R3 and R4 as database runs by you.
3. D1 on production, now that it is rehearsed.
4. Putting the two test files in git (I cannot push).
5. Still open, not asked: ADR-033 ACCEPTED; PUBLIC grants; box memory. No approval is assumed for the hook, the `p3b2` job, any `v_gex2_*` view or any Board tile.
