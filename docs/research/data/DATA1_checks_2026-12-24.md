<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_checks_2026-12-24.md -->

# DATA1: the read-only checks (Thu 24 Dec 2026)

Counts and spans only. **No statement touches a reserved index-day:** every table that holds days after 26 Nov 2026 is cut off before 27 Nov, and S01 to S03 read the catalog only. So nothing goes to the engine first. Each SQL statement ran without error on a scratch PostgreSQL 16 with stand-in tables; they have not run on the real ones. If one times out, leave it and go on.

## Batch S: Supabase, SQL editor

**S01.** Column names and types of the tables the build will read.

```sql
select table_name, count(*) as columns,
       string_agg(column_name || ' ' || data_type, ', ' order by ordinal_position) as column_list
from information_schema.columns
where table_schema = 'public'
  and table_name in ('fyers_chain_bars_1m','fyers_futures_bars_1m','hist_option_bars_1m','hist_spot_bars_1m',
                     'historical_option_chain_snapshots','option_chain_snapshots','gex_strike_v2','gex_run_v2',
                     'gex_cycle_history','market_breadth_intraday','breadth_indicators_daily','equity_eod')
group by table_name order by table_name;
```

**S02.** Their indexes, so that each later read uses one.

```sql
select tablename, indexdef
from pg_indexes
where schemaname = 'public'
  and tablename in ('fyers_chain_bars_1m','hist_option_bars_1m','hist_spot_bars_1m','option_chain_snapshots',
                    'historical_option_chain_snapshots','equity_eod','breadth_indicators_daily')
order by tablename, indexname;
```

**S03.** Sizes. Estimated rows only, from the catalog.

```sql
select c.relname, c.reltuples::bigint as estimated_rows,
       pg_size_pretty(pg_total_relation_size(c.oid)) as size_with_indexes,
       pg_size_pretty(pg_database_size(current_database())) as whole_database
from pg_class c join pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public'
  and c.relname in ('fyers_chain_bars_1m','fyers_chain_bars_3m','hist_option_bars_1m','hist_option_greeks_1m',
                    'historical_option_chain_snapshots','option_chain_snapshots','equity_eod')
order by pg_total_relation_size(c.oid) desc;
```

**S04.** gamma_metrics by month. Expected: first month 2026-06; first_ts about 10 Jun 2026.

```sql
select symbol, to_char(ts at time zone 'Asia/Kolkata', 'YYYY-MM') as month, count(*) as rows,
       min(ts) as first_ts, max(ts) as last_ts, min(created_at) as first_written
from public.gamma_metrics
where ts < timestamptz '2026-11-27 00:00+05:30'
group by 1, 2 order by 1, 2;
```

**S05.** The old greeks solve, by status. Expected: DONE and SKIPPED_EXPIRY, about 52 skipped days on NIFTY and 51 on SENSEX.

```sql
select symbol, status, count(*) as days, min(trade_date) as first_day, max(trade_date) as last_day,
       sum(rows_written) as rows_written, sum(rows_null_iv) as rows_without_iv
from public.hist_greeks_backfill_log
group by 1, 2 order by 1, 2;
```

**S06.** The older year at one minute a day (11:00). Expected: 0 days without a front expiry, except SENSEX 5 Jun 2025 and the short Muhurat session of Oct 2025.

```sql
with days as (
  select i.id, i.symbol, s.trade_date
  from public.instruments i
  join lateral (select distinct trade_date from public.hist_spot_bars_1m
                where instrument_id = i.id and trade_date between date '2025-04-01' and date '2026-03-30') s on true
  where i.symbol in ('NIFTY','SENSEX')
), bars as (
  select d.symbol, d.trade_date, b.expiry_date, count(b.strike) as legs, count(b.oi) as legs_with_oi,
         dense_rank() over (partition by d.symbol, d.trade_date order by b.expiry_date) as rk
  from days d
  left join public.hist_option_bars_1m b
    on b.instrument_id = d.id and b.trade_date = d.trade_date and b.expiry_date >= d.trade_date
   and b.bar_ts = ((d.trade_date + time '11:00:59') at time zone 'UTC')
  group by 1, 2, 3
), per_day as (
  select symbol, trade_date, count(expiry_date) as expiries, sum(legs) as legs, sum(legs_with_oi) as legs_with_oi,
         coalesce(max(legs) filter (where rk = 1 and expiry_date is not null), 0) as front_legs,
         coalesce(max(legs) filter (where rk = 2), 0) as next_legs,
         bool_or(expiry_date = trade_date) as expiry_day
  from bars group by 1, 2
)
select symbol, to_char(trade_date, 'YYYY-MM') as month, count(*) as days, count(*) filter (where expiry_day) as expiry_days,
       count(*) filter (where front_legs = 0) as days_without_front, count(*) filter (where next_legs = 0) as days_without_next,
       min(expiries) as min_expiries, min(front_legs) as min_front_legs, min(next_legs) as min_next_legs,
       sum(legs) as legs, sum(legs_with_oi) as legs_with_oi
from per_day group by 1, 2 order by 1, 2;
```

**S07.** Does the 5-minute archive carry open interest? One expiry an index.

```sql
select symbol, expiry_date, source, count(*) as rows, count(distinct (ts at time zone 'Asia/Kolkata')::date) as days,
       count(*) filter (where oi > 0) as rows_oi_above_zero, count(*) filter (where oi is null) as rows_oi_null,
       count(*) filter (where spot > 0) as rows_with_spot, min(ts) as first_ts, max(ts) as last_ts
from public.historical_option_chain_snapshots
where (symbol = 'NIFTY' and expiry_date = date '2026-05-12') or (symbol = 'SENSEX' and expiry_date = date '2026-05-07')
group by 1, 2, 3 order by 1, 2, 3;
```

**S08.** The first week of our own snapshots. Expected: full days from 26 Aug.

```sql
select symbol, (ts at time zone 'Asia/Kolkata')::date as day, expiry_date, count(distinct run_id) as runs, count(*) as rows,
       count(*) filter (where oi > 0) as rows_oi_above_zero, min(ts) as first_ts, max(ts) as last_ts
from public.option_chain_snapshots
where ts >= timestamptz '2026-08-24 00:00+05:30' and ts < timestamptz '2026-08-29 00:00+05:30'
group by 1, 2, 3 order by 1, 2, 3;
```

**S09.** The futures hole, 30 Oct to 26 Nov. Expected: 18 sessions on DEC (both) and on SENSEX NOV; 16 on NIFTY NOV, which expired on 23 Nov; one more each if the Muhurat session of 8 Nov traded; 0 empty open interest. JAN and FEB start when first listed or traded.

```sql
select underlying, expiry_date, source, count(*) as bars, count(distinct (ts at time zone 'Asia/Kolkata')::date) as sessions,
       count(*) filter (where oi is null) as oi_null, min(ts at time zone 'Asia/Kolkata') as first_ist,
       max(ts at time zone 'Asia/Kolkata') as last_ist
from public.fyers_futures_bars_1m
where expiry_date between date '2026-11-01' and date '2027-02-28'
  and ts >= timestamptz '2026-10-30 00:00+05:30' and ts < timestamptz '2026-11-27 00:00+05:30'
group by 1, 2, 3 order by 1, 2, 3;
```

**S10.** Stored walls, repriced flip and max pain by month. Expected: walls from Oct 2026.

```sql
select symbol, to_char(ts at time zone 'Asia/Kolkata', 'YYYY-MM') as month, count(*) as rows,
       count(distinct (ts at time zone 'Asia/Kolkata')::date) as days, count(put_wall_strike) as with_put_wall,
       count(call_wall_strike) as with_call_wall, count(repriced_flip_level) as with_repriced_flip, count(max_pain_strike) as with_max_pain
from public.gex_cycle_history
where ts < timestamptz '2026-11-27 00:00+05:30' and session_gate_state = 'OPEN'
group by 1, 2 order by 1, 2;
```

**S11.** Breadth inside the day, by month.

```sql
select to_char(ts at time zone 'Asia/Kolkata', 'YYYY-MM') as month, count(*) as rows,
       count(distinct (ts at time zone 'Asia/Kolkata')::date) as days, min(universe_count) as min_names, max(universe_count) as max_names,
       count(pct_above_40dma) as rows_with_dma_share, min(ts) as first_ts, max(ts) as last_ts
from public.market_breadth_intraday
where ts < timestamptz '2026-11-27 00:00+05:30'
group by 1 order by 1;
```

**S12.** Daily stock closes, by month. Expected: from about Jul 2025.

```sql
select to_char(trade_date, 'YYYY-MM') as month, count(*) as rows, count(distinct trade_date) as days,
       count(distinct ticker) as tickers, min(trade_date) as first_day, max(trade_date) as last_day
from public.equity_eod
where trade_date < date '2026-11-27'
group by 1 order by 1;
```

**S13.** Daily breadth averages, by month.

```sql
select to_char(trade_date, 'YYYY-MM') as month, count(*) as rows, count(distinct trade_date) as days,
       count(dma40) as rows_with_dma40, min(trade_date) as first_day, max(trade_date) as last_day
from public.breadth_indicators_daily
where trade_date < date '2026-11-27'
group by 1 order by 1;
```

**S14.** The contamination register.

```sql
select contamination_id, contamination_start, contamination_end, affected_tables, symbols
from public.data_contamination_ranges
where contamination_start < timestamptz '2026-11-27 00:00+05:30'
order by contamination_start;
```

**S15.** Fyers chain, NIFTY, by month. Reads the whole table: run last. Expected total 17,293,259.

```sql
with d as (
  select (ts at time zone 'Asia/Kolkata')::date as day, expiry_date, count(*) as bars, count(*) filter (where oi is null) as oi_null
  from public.fyers_chain_bars_1m where underlying = 'NIFTY' group by 1, 2
)
select to_char(day, 'YYYY-MM') as month, count(distinct day) as days, count(distinct expiry_date) as expiries,
       sum(bars) as bars, sum(oi_null) as oi_null, min(day) as first_day, max(day) as last_day
from d group by 1 order by 1;
```

**S16.** Fyers chain, SENSEX, by month. Expected total 16,799,913, with 666,130 in November.

```sql
with d as (
  select (ts at time zone 'Asia/Kolkata')::date as day, expiry_date, count(*) as bars, count(*) filter (where oi is null) as oi_null
  from public.fyers_chain_bars_1m where underlying = 'SENSEX' group by 1, 2
)
select to_char(day, 'YYYY-MM') as month, count(distinct day) as days, count(distinct expiry_date) as expiries,
       sum(bars) as bars, sum(oi_null) as oi_null, min(day) as first_day, max(day) as last_day
from d group by 1 order by 1;
```

## Batch L: Local PC, PowerShell

**L1.** Who, where, when.

```powershell
whoami; hostname; Get-Date
```

**L2.** File names and sizes only.

```powershell
Get-ChildItem C:\fyers_test | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
```

**L3.** Rows by expiry from the November pull.

```powershell
Select-String -Path C:\fyers_test\fyers_chain_1m_out\chain_summary.txt -Pattern '^(NIFTY|SENSEX)\s+\d{4}-' | ForEach-Object { $_.Line }
```

**L4.** Structure of the two pull scripts; lines that could hold a key are left out.

```powershell
Select-String -Path C:\fyers_test\fyers_pull_chain_1m.py, C:\fyers_test\fyers_pull_repair_1116.py -CaseSensitive -Pattern '^def |^[A-Z_0-9]+ *=|range_from|include_oi|add_argument|sleep' | Where-Object { $_.Line -notmatch '(?i)secret|passw|token|app_?id|client|totp|pin|auth|key' } | ForEach-Object { '{0}:{1}: {2}' -f $_.Filename, $_.LineNumber, $_.Line }
```

**L5.** Free disk.

```powershell
Get-PSDrive C | Select-Object Used, Free
```

## Batch B: production box, SSM shell (ssm-user), bash

**B1.** Who, where, when.

```bash
whoami; hostname; date
```

**B2.** Disk, memory, load, and whether a research job is running (nothing between the load line and END means none).

```bash
df -h ~ | tail -1; free -m | head -2; uptime; pgrep -af 'python3.*run_[a-z0-9_]+\.py' | cut -c1-120; echo END
```

**B3.** File counts and sizes, and library versions.

```bash
du -sh ~/meridian-engine/runtime ~/expiry_data 2>/dev/null; ls ~/meridian-engine/runtime/chain_store | wc -l; python3 -c "import sys, numpy; print(sys.version.split()[0], numpy.__version__)"
```

## Added the same evening

**S17.** Depth of the next expiry in the older year, on the third session of each month at 11:00. About 24 days read. Free days only.

```sql
with days as (
  select symbol, id, trade_date from (
    select i.symbol, i.id, s.trade_date,
           row_number() over (partition by i.id, date_trunc('month', s.trade_date) order by s.trade_date) as n
    from public.instruments i
    join lateral (select distinct trade_date from public.hist_spot_bars_1m
                  where instrument_id = i.id and trade_date between date '2025-04-01' and date '2026-03-30') s on true
    where i.symbol in ('NIFTY','SENSEX')) x
  where n = 3
), legs as (
  select d.symbol, d.trade_date, b.expiry_date, b.strike, b.option_type, max(b.bar_ts) as last_ts,
         (array_agg(b.close order by b.bar_ts desc))[1] as px
  from days d
  join public.hist_option_bars_1m b
    on b.instrument_id = d.id and b.trade_date = d.trade_date and b.expiry_date >= d.trade_date
   and b.bar_ts >= ((d.trade_date + time '09:15:00') at time zone 'UTC')
   and b.bar_ts <= ((d.trade_date + time '11:00:59') at time zone 'UTC')
  group by 1, 2, 3, 4, 5
), pairs as (
  select symbol, trade_date, expiry_date, strike, min(last_ts) as older_ts, max(px) - min(px) as gap,
         dense_rank() over (partition by symbol, trade_date order by expiry_date) as rk
  from legs group by 1, 2, 3, 4 having count(*) = 2
), atm as (
  select distinct on (symbol, trade_date) symbol, trade_date, strike as k
  from pairs where rk = 1 order by symbol, trade_date, gap, strike
)
select p.symbol, p.trade_date, p.rk as expiry_rank, p.expiry_date,
       count(*) as pairs_since_open,
       count(*) filter (where abs(p.strike / a.k - 1) <= 0.02) as pairs_within_2pct,
       count(*) filter (where abs(p.strike / a.k - 1) <= 0.02
                          and p.older_ts >= ((p.trade_date + time '10:45:00') at time zone 'UTC')) as of_these_traded_in_last_15_min
from pairs p join atm a using (symbol, trade_date)
where p.rk <= 2
group by 1, 2, 3, 4 order by 1, 2, 3;
```

**L6.** Local PC. Lists the contracts the overlap pull would ask for; pulls no prices. Saved as `C:\fyers_test\data1_plan_only.py`.

```python
"""MR-DATA DATA1: lists the contracts of the overlap pull. Pulls no prices. Reuses fyers_pull_chain_1m unchanged."""
import fyers_pull_chain_1m as m

WINDOWS = [("A", "2026-10-05", "2026-10-30"), ("B1", "2025-06-16", "2025-06-20"), ("B2", "2025-09-15", "2025-09-19"),
           ("B3", "2025-12-15", "2025-12-19"), ("B4", "2026-03-09", "2026-03-13"), ("C", "2026-08-31", "2026-09-22")]
m.OUT = "data1_plan_only_out"
fy = m.login()
for tag, a, b in WINDOWS:
    m.START, m.END = a, b
    print("\n##### part", tag, a, b)
    try:
        m.run(fy, plan_only=True)
    except SystemExit as e:
        print("part", tag, "stopped:", e)
```
