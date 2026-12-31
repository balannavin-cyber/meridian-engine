-- MR-DATA step 4, SENSEX: the two counts that come before any gate (page DATA1_SENSEX_step4_2026-12-31.md, section 7; engine, 31 Dec 2026, point C).
-- READ ONLY. Supabase SQL editor, one statement at a time, before 08:30 or after 15:55 IST. Counts, times, dates and expiries only:
-- no price, no open interest, no volume, no strike. No day after 26 November 2026; no hold-out, reserve or Q1-R day.

-- COUNT 2: our own chain, SENSEX, 8 October to 13 November 2026. Which sessions we hold, and whether they have runs after 15:35.
with s as (
  select ts, (ts at time zone 'Asia/Kolkata')::date as day, (ts at time zone 'Asia/Kolkata')::time as clock, expiry_date, oi is null as no_oi, iv is not null as has_iv
  from public.option_chain_snapshots
  where symbol = 'SENSEX' and ts >= timestamptz '2026-10-08 00:00+05:30' and ts < timestamptz '2026-11-14 00:00+05:30'
)
select day, to_char(day, 'Dy') as weekday, min(clock)::time(0) as first_run, max(clock)::time(0) as last_run,
       count(distinct ts) filter (where clock between time '09:20' and time '15:11') as runs_0920_1510,
       count(distinct ts) filter (where clock between time '15:35' and time '15:46') as runs_after_1535,
       bool_or(expiry_date = day) as expiry_day,
       string_agg(distinct expiry_date::text, ', ') as expiries,
       string_agg(distinct expiry_date::text, ', ') filter (where clock between time '15:35' and time '15:46') as expiries_after_1535,
       count(*) filter (where no_oi) as rows_without_oi, round(100.0 * count(*) filter (where has_iv) / count(*), 1) as rows_with_iv_pct
from s group by day order by day;

-- COUNT 3: the SENSEX future as referee. Every day on which the front option and a future expire together:
--   V  the older vendor's options, 1 April 2025 to 27 March 2026;   Q  our own chain, 26 August to 26 November 2026.
-- A mark (09:20 to 15:10, 71 a day) counts if the future has a bar with volume that began 1 to 5 minutes before it, so a finished bar, and no copy.
-- "judged" is the page's rule: 30 such marks or more. "out" names a day that is left out of every gate.
with v_days as (
  select d.trade_date as day, min(b.expiry_date) as front
  from (select distinct s.trade_date, x.id                  -- the sessions are NIFTY's, because SENSEX has no stored spot on 28 April 2025
        from public.instruments i join public.hist_spot_bars_1m s on s.instrument_id = i.id cross join (select id from public.instruments where symbol = 'SENSEX') x
        where i.symbol = 'NIFTY' and s.trade_date between date '2025-04-01' and date '2026-03-27') d
  join public.hist_option_bars_1m b
    on b.instrument_id = d.id and b.trade_date = d.trade_date and b.expiry_date >= d.trade_date
   and b.bar_ts >= ((d.trade_date + time '11:00:00') at time zone 'UTC') and b.bar_ts <= ((d.trade_date + time '11:04:59') at time zone 'UTC')
  group by 1
), q_days as (
  select (ts at time zone 'Asia/Kolkata')::date as day, min(expiry_date) as front
  from generate_series(date '2026-08-26', date '2026-11-26', interval '1 day') g
  join public.option_chain_snapshots c
    on c.symbol = 'SENSEX' and c.ts >= ((g::date + time '11:00') at time zone 'Asia/Kolkata') and c.ts < ((g::date + time '11:06') at time zone 'Asia/Kolkata')
  where c.expiry_date >= g::date
  group by 1
), fut as (
  select distinct expiry_date from public.fyers_futures_bars_1m
  where underlying = 'SENSEX' and expiry_date between date '2025-04-01' and date '2026-11-30'
), days as (
  select 'V' as source, day, front from v_days union all select 'Q', day, front from q_days
), co as (
  select d.* from days d join fut f on f.expiry_date = d.front
), bars as (
  select co.source, co.day, (extract(epoch from (b.ts at time zone 'Asia/Kolkata')::time) / 60)::int as minute
  from co join public.fyers_futures_bars_1m b
    on b.underlying = 'SENSEX' and b.expiry_date = co.front and b.volume > 0
   and b.ts >= ((co.day + time '09:15') at time zone 'Asia/Kolkata') and b.ts < ((co.day + time '15:10') at time zone 'Asia/Kolkata')
), marks as (
  select b.source, b.day, count(distinct m) as n
  from bars b join generate_series(560, 910, 5) m on b.minute between m - 5 and m - 1
  group by 1, 2
)
select co.source, to_char(co.day, 'YYYY-MM') as month, co.day, to_char(co.day, 'Dy') as weekday, co.front as expires, co.day = co.front as expiry_day,
       coalesce(marks.n, 0) as marks_with_a_fresh_future, coalesce(marks.n, 0) >= 30 as judged,
       case when co.day in (date '2025-10-21', date '2026-09-25', date '2026-09-28', date '2026-09-29', date '2026-10-02')
              or co.day between date '2026-11-16' and date '2026-11-19' then 'out' end as left_out
from co left join marks using (source, day)
order by co.source desc, co.day;
