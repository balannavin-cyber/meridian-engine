-- MR-DATA gate G2, diagnosis 1 (26 Dec 2026): why does the change since 09:20 fail? READ ONLY, October 2026, free days. No verdict changes.
-- One row a day, contract and side. gap_HHMM = (bar OI - stored OI) / stored OI, in %, at that mark; gap_rest = median from 10:00 to 15:10.
-- gap0920_untraded / _traded split the 09:20 gap: legs with no trade yet that day (trade_ts empty) and the others.
-- stored_moved_0920 = share of the stored OI on legs whose stored OI at 09:20 differs from the pre-open chain.
-- ok_from_HHMM = share of later runs, in %, inside G2's 0.6 % line if the change were counted from that mark (information only).
with params as (select 'NIFTY'::text as sym),
runs as (
  select distinct s.ts, date_bin('5 minutes', s.ts, timestamptz '2026-10-01 00:00+05:30') as mark, (s.ts at time zone 'Asia/Kolkata')::date as day
  from public.option_chain_snapshots s, params
  where s.symbol = sym and s.ts >= timestamptz '2026-10-05 00:00+05:30' and s.ts < timestamptz '2026-10-31 00:00+05:30'
), r as (
  select *, (mark at time zone 'Asia/Kolkata')::time as clock from runs
  where ts - mark < interval '60 seconds' and day <> date '2026-10-21' and (mark at time zone 'Asia/Kolkata')::time between time '09:20' and time '15:10'
), days as (select distinct day from r
), earlier as materialized (
  select distinct on (d.day, b.expiry_date, b.strike, b.option_type) d.day, b.expiry_date, b.strike, b.option_type, b.oi
  from days d join params on true join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts < d.day::timestamp at time zone 'Asia/Kolkata'
    and b.asof_ts >= timestamptz '2026-10-05 00:00+05:30' and (b.asof_ts at time zone 'Asia/Kolkata')::time = time '15:30'
  order by d.day, b.expiry_date, b.strike, b.option_type, b.asof_ts desc
), snap as (
  select r.ts, r.mark, r.clock, r.day, s.expiry_date, s.strike, s.option_type, coalesce(s.oi, 0) as oi, dense_rank() over (partition by r.day order by s.expiry_date) as rk
  from r join public.option_chain_snapshots s on s.ts = r.ts, params where s.symbol = sym
), pre_ts as (
  select d.day, s.expiry_date, min(s.ts) as ts from days d cross join params join public.option_chain_snapshots s on s.symbol = sym
    and s.ts >= d.day::timestamp at time zone 'Asia/Kolkata' and s.ts < (d.day + time '09:15') at time zone 'Asia/Kolkata' group by 1, 2
), pre as (
  select q.day, q.expiry_date, s.strike, s.option_type, coalesce(s.oi, 0) as oi from pre_ts q cross join params
  join public.option_chain_snapshots s on s.symbol = sym and s.ts = q.ts and s.expiry_date = q.expiry_date
), j as (
  select x.*, coalesce(b.oi, p.oi, 0) as bar_oi, b.trade_ts is not null as traded, x.clock = time '09:20' and o.oi is distinct from x.oi as moved
  from snap x cross join params
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = x.mark and b.expiry_date = x.expiry_date and b.strike = x.strike and b.option_type = x.option_type
  left join earlier p on p.day = x.day and p.expiry_date = x.expiry_date and p.strike = x.strike and p.option_type = x.option_type
  left join pre o on x.clock = time '09:20' and o.day = x.day and o.expiry_date = x.expiry_date and o.strike = x.strike and o.option_type = x.option_type
  where x.rk <= 2 and (x.expiry_date <> x.day or x.clock <= time '15:00')
), t as (
  select day, rk, expiry_date, option_type, clock, sum(oi)::numeric as a, sum(bar_oi)::numeric as b, sum(bar_oi - oi) filter (where not traded)::numeric as gu,
         sum(oi) filter (where moved)::numeric as mv
  from j group by 1, 2, 3, 4, 5
), g as (
  select day, rk, expiry_date, option_type, max((b - a) / a * 100) filter (where clock = '09:20') as g20, max((b - a) / a * 100) filter (where clock = '09:25') as g25,
         max((b - a) / a * 100) filter (where clock = '09:30') as g30, max((b - a) / a * 100) filter (where clock = '09:45') as g45,
         percentile_cont(0.5) within group (order by (b - a) / a * 100) filter (where clock >= '10:00') as rest,
         max(coalesce(gu, 0) / a * 100) filter (where clock = '09:20') as untraded, max(coalesce(mv, 0) / a * 100) filter (where clock = '09:20') as moved,
         max(b - a) filter (where clock = '09:20') as d20, max(b - a) filter (where clock = '09:25') as d25, max(b - a) filter (where clock = '09:30') as d30, max(b - a) filter (where clock = '09:45') as d45
  from t where a > 0 group by 1, 2, 3, 4
)
select g.day, case g.rk when 1 then 'front' else 'next' end as which, g.expiry_date = g.day as expiry_day, g.option_type as side,
       round(g20, 3) as gap_0920, round(untraded, 3) as gap0920_untraded, round(g20 - untraded, 3) as gap0920_traded, round(g25, 3) as gap_0925, round(g30, 3) as gap_0930, round(g45, 3) as gap_0945,
       round(rest::numeric, 3) as gap_rest, round(moved, 1) as stored_moved_0920,
       round(100.0 * avg((abs(t.b - t.a - d20) <= 0.006 * t.a)::int) filter (where t.clock > '09:20'), 1) as ok_from_0920,
       round(100.0 * avg((abs(t.b - t.a - d25) <= 0.006 * t.a)::int) filter (where t.clock > '09:25'), 1) as ok_from_0925,
       round(100.0 * avg((abs(t.b - t.a - d30) <= 0.006 * t.a)::int) filter (where t.clock > '09:30'), 1) as ok_from_0930,
       round(100.0 * avg((abs(t.b - t.a - d45) <= 0.006 * t.a)::int) filter (where t.clock > '09:45'), 1) as ok_from_0945
from g join t using (day, rk, expiry_date, option_type)
group by g.day, g.rk, g.expiry_date, g.option_type, g20, untraded, g25, g30, g45, rest, moved order by g.rk, g.day, g.option_type;
