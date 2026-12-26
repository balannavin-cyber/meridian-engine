-- MR-DATA: why SENSEX's next expiry fails gate G1a's side line. READ ONLY, October 2026, free days. A diagnosis: it changes no verdict.
-- Same rows and definitions as DATA1_G1a_compare.sql, judged cells only. Every leg-run is put in one group by the age of the bar used.
--   diff_share  the group's part of all absolute differences (the groups of one expiry add to 100)
--   oi_share    the group's part of the stored open interest
--   net_pct     (bar OI - stored OI) / stored OI of the group: negative = the bars are behind
with params as (select 'SENSEX'::text as sym),
runs as (
  select distinct s.ts, date_bin('5 minutes', s.ts, timestamptz '2026-10-01 00:00+05:30') as mark,
         (s.ts at time zone 'Asia/Kolkata')::date as day
  from public.option_chain_snapshots s, params
  where s.symbol = sym and s.ts >= timestamptz '2026-10-05 00:00+05:30' and s.ts < timestamptz '2026-10-31 00:00+05:30'
), r as (
  select *, (mark at time zone 'Asia/Kolkata')::time as clock from runs
  where ts - mark < interval '60 seconds' and day <> date '2026-10-21'
    and (mark at time zone 'Asia/Kolkata')::time between time '09:20' and time '15:10'
), sess as (
  select day, lead(day) over (order by day) as next_day from (select distinct day from r) d
), earlier as (
  select distinct on (ss.day, b.expiry_date, b.strike, b.option_type) ss.day, b.expiry_date, b.strike, b.option_type, b.oi, b.bar_ts
  from sess ss join params on true join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts < ss.day::timestamp at time zone 'Asia/Kolkata'
    and b.asof_ts >= timestamptz '2026-10-05 00:00+05:30' and (b.asof_ts at time zone 'Asia/Kolkata')::time = time '15:30'
  order by ss.day, b.expiry_date, b.strike, b.option_type, b.asof_ts desc
), snap as (
  select r.ts, r.mark, r.clock, r.day, s.expiry_date, s.strike, s.option_type, coalesce(s.oi, 0) as oi,
         dense_rank() over (partition by r.day order by s.expiry_date) as rk
  from r join public.option_chain_snapshots s on s.ts = r.ts, params
  where s.symbol = sym
), k as (
  select x.*, x.expiry_date = x.day as expiry_day, extract(minute from x.clock) in (0, 30) and x.clock <= time '15:00' as half,
         ss.next_day
  from snap x join sess ss using (day)
  where x.rk <= 2 and (x.expiry_date <> x.day or x.clock <= time '15:00')
), j as (
  select k.rk, k.day, k.oi, coalesce(b.oi, p.oi, 0) as bar_oi,
         case when b.oi is null and p.oi is null then '6 no reading at all'
              when b.oi is null then '5 carried from an earlier day'
              when k.mark - b.bar_ts <= interval '5 minutes' then '1 traded in the last 5 minutes'
              when k.mark - b.bar_ts <= interval '30 minutes' then '2 5 to 30 minutes ago'
              when k.mark - b.bar_ts <= interval '120 minutes' then '3 30 to 120 minutes ago'
              else '4 over 2 hours ago, same day' end as bar_age
  from k cross join params
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = k.mark
    and b.expiry_date = k.expiry_date and b.strike = k.strike and b.option_type = k.option_type
  left join earlier p on p.day = k.day
    and p.expiry_date = k.expiry_date and p.strike = k.strike and p.option_type = k.option_type
  where exists (select 1 from earlier e where e.day = k.day and e.expiry_date = k.expiry_date)
)
select case rk when 1 then 'front' else 'next' end as which, bar_age, count(*) as leg_runs,
       round((sum(abs(oi - bar_oi)) / sum(sum(abs(oi - bar_oi))) over (partition by rk) * 100)::numeric, 1) as diff_share,
       round((sum(oi) / sum(sum(oi)) over (partition by rk) * 100)::numeric, 1) as oi_share,
       round((sum(bar_oi - oi) / nullif(sum(oi), 0) * 100)::numeric, 2) as net_pct,
       round((sum(abs(oi - bar_oi)) / nullif(sum(oi), 0) * 100)::numeric, 2) as abs_pct
from j group by rk, bar_age order by rk, bar_age;
