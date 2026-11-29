<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/s109_runlist_stage2_and_checks_3_4.md -->
# Run list for S109: stage-one check, stage two, checks 3 and 4

**Written:** Sun 2026-11-29, at the S108 close. **Nothing here has been run.** Every step is the operator's; one
statement per block. Approved by ruling S108-D (27 Nov). Gate document:
`docs/research/s108/step11/engine_step11_gate_v3_2026-11-27.md`.

Where an expected value is given, its source is stated. 174 = 87 runs per symbol per day, the count on every day
from 26 Oct except 17 Nov, and the count of 26 Nov in `gex_run_v2`.

## A. Mon 30 Nov, after 15:40 IST: stage-one check (the patched script ran a live day with V2 off)

A1. Box, `ssm-user` bash. Counts each status printed by the hook in the runner log:

```bash
grep -o "gamma_v2_status=[A-Z_]*" ~/meridian-engine/logs/option_snapshot_intraday_runner.log | sort | uniq -c
```

Expect one line only, `gamma_v2_status=DISABLED`, count about 174. **Not verified:** that the runner log carries the
compute script's stdout. If the command prints nothing, stop; the line is then in another log and the engine finds
which before stage two.

A2. SQL editor. Expect `0`:

```sql
select count(*) as live_v2_runs from public.gex_run_v2 where rule_version = 'v2-1.2';
```

A3. SQL editor. V1 wrote the day as usual. Expect two rows, each about 87:

```sql
select symbol, count(distinct run_id) as runs from public.gex_strike_snapshots where ts >= '2026-11-30 00:00+05:30' and ts < '2026-12-01 00:00+05:30' group by 1 order by 1;
```

## B. Mon 30 Nov, after 16:30 IST (deploy window, S90-J): stage two

Only if A1 to A3 are as expected.

B1. Box. Append the flag to the engine's environment file. The compute script calls `load_dotenv()` on every run;
nothing is restarted:

```bash
printf '\nMERDIAN_GAMMA_V2=1\n' >> ~/meridian-engine/.env
```

B2. Box. Read the one value back (prints `1`; prints nothing else from the file; never `cat` or `grep` it):

```bash
cd ~/meridian-engine && python3 -c "from dotenv import dotenv_values; print(dotenv_values('.env').get('MERDIAN_GAMMA_V2'))"
```

If it prints `None`, the file is not at that path: stop and say so. **Assumed, not read:** that the engine's
environment file is `~/meridian-engine/.env` (the script calls `load_dotenv()` with no argument).

**Rollback at any time:** delete that one line from the file. No code change, no restart.

## C. Tue 1 Dec, about 08:40 IST: first V2 writes

C1. Box. Same command as A1. Expect `gamma_v2_status=OK` lines appearing beside Monday's `DISABLED` lines, and
**no** `TIMEOUT`, `WRITE_ERROR`, `INPUT_ERROR`, `THREAD_ERROR` or `HOOK_ERROR`. If any appears, paste it; V1 is
unaffected by design, and the rollback is B's.

## D. Tue 1 Dec, after 15:40 IST: checks 3 and 4, and the measurement

D1. SQL editor. Live V2 runs of the day. Expect two rows, each equal to that symbol's count from D2:

```sql
select symbol, count(*) as runs from public.gex_run_v2 where rule_version = 'v2-1.2' and ts >= '2026-12-01 00:00+05:30' and ts < '2026-12-02 00:00+05:30' group by 1 order by 1;
```

D2. SQL editor. V1 runs of the same day:

```sql
select symbol, count(distinct run_id) as runs from public.gex_strike_snapshots where ts >= '2026-12-01 00:00+05:30' and ts < '2026-12-02 00:00+05:30' group by 1 order by 1;
```

D3. SQL editor. **Check 3:** the per-view fingerprint, to compare with
`docs/research/s108/step11/R2_view_fingerprint_BEFORE_2026-11-27.json` (84 views, no materialized view). Paste the
result; the engine sorts both by name and compares. Any difference names the view:

```sql
select 'view' as kind, viewname as name, md5(definition) as def_md5 from pg_views where schemaname = 'public'
union all
select 'matview', matviewname, md5(definition) from pg_matviews where schemaname = 'public'
order by 1, 2;
```

D4. SQL editor. Check 3, second half. Expect 0 rows:

```sql
SELECT DISTINCT dep.relname AS dependent, src.relname AS depends_on
  FROM pg_depend d JOIN pg_rewrite r ON r.oid = d.objid JOIN pg_class dep ON dep.oid = r.ev_class
  JOIN pg_class src ON src.oid = d.refobjid
 WHERE d.refclassid = 'pg_class'::regclass AND src.relname IN ('gex_strike_v2', 'gex_run_v2')
   AND dep.oid <> src.oid AND dep.relname NOT LIKE 'v\_gex2\_%' ESCAPE '\';
```

D5. SQL editor. **Check 4:** the V1 checker's rows per day. Expect 1 Dec to look like the days before it:

```sql
select (ts at time zone 'Asia/Kolkata')::date as d, status, count(*) as n
from public.p3b_invariant_checks
where kind = 'check' and ts >= now() - interval '10 days'
group by 1, 2 order by 1, 2;
```

D6. SQL editor. The V2 checker over the live day (it writes check rows, as the hand sweeps did):

```sql
select public.p3b2_sweep('2026-12-02 00:00+05:30'::timestamptz, interval '24 hours', interval '3 minutes') as runs_swept;
```

D7. SQL editor. Its result. Expect V0, V2, V3, V4 `OK` on every run and V1 `OK` (chain rows are stored for live
days); no `FAIL`:

```sql
select symbol, check_id, status, count(*) as runs, coalesce(sum(n_fail), 0) as n_fail from public.p3b2_invariant_checks where kind = 'check' and ts >= '2026-12-01 00:00+05:30' and ts < '2026-12-02 00:00+05:30' group by 1, 2, 3 order by 1, 2, 3;
```

D8. SQL editor. The gamma step's duration with the hook on, against R4 of 27 Nov (p50 5.9 / 6.0 s, p99 7.8 / 8.0 s,
max 8.9 / 11.1 s, NIFTY / SENSEX):

```sql
select symbol, count(*) as n, round(percentile_cont(0.5) within group (order by duration_ms)) as p50_ms,
       round(percentile_cont(0.99) within group (order by duration_ms)) as p99_ms, max(duration_ms) as max_ms
from public.script_execution_log
where script_name = 'compute_gamma_metrics_local.py' and started_at >= '2026-12-01 00:00+05:30' and started_at < '2026-12-02 00:00+05:30' and duration_ms is not null
group by symbol order by symbol;
```

D9. Box, once during the session (any time 10:00 to 15:00 IST; allowed by S108-J). For the second ruling on
CPU-heavy jobs:

```bash
free -m; uptime; ps -eo pid,comm,rss,pcpu --sort=-rss | head -8
```

## What closes

Check 3 closes if D3 equals the saved fingerprint on all 84 views and D4 is empty. Check 4 closes if D5 shows no
change in the V1 checker's pattern on 1 Dec. The engine then reports and the operator rules on step 12.
