-- MR-DATA gate G2c, condition (a) of the engine's ruling of 26 Dec 2026: the side gap at every mark from 09:20 to 10:30. Shown, NOT judged.
-- READ ONLY. NIFTY, 2 to 13 November 2026. gap = (bars - stored) / stored, side total, in %. The 10:00 cut may move later on this table, never earlier.
-- over_06 (last row of each contract rank): on how many day-sides the gap is larger than 0.6 % at that mark. Same definitions as DATA1_G2c_compare.sql.
with par as (select 'NIFTY'::text as sym, coalesce(public.get_parameter_num('wall.band.NIFTY'), 1.5) as band),
sess as (
  select day, lead(day) over (order by day) as next_day, lag(day) over (order by day) as prev_day
  from unnest(array['2026-10-30','2026-11-02','2026-11-03','2026-11-04','2026-11-05','2026-11-06','2026-11-09','2026-11-11','2026-11-12','2026-11-13']::date[]) as day
), r as (
  select x.ts, x.mark, x.day, (x.mark at time zone 'Asia/Kolkata')::time as clock
  from (select distinct s.ts, date_bin('5 minutes', s.ts, timestamptz '2026-10-01 00:00+05:30') as mark, (s.ts at time zone 'Asia/Kolkata')::date as day
        from public.option_chain_snapshots s, par where s.symbol = sym and s.ts >= timestamptz '2026-10-30 00:00+05:30' and s.ts < timestamptz '2026-11-14 00:00+05:30') x
  join sess using (day)
  where x.ts - x.mark < interval '60 seconds'
    and ((x.mark at time zone 'Asia/Kolkata')::time = time '15:40' or (x.day > date '2026-10-30' and (x.mark at time zone 'Asia/Kolkata')::time between time '09:20' and time '15:10'))
), earlier as materialized (
  select distinct on (ss.day, b.expiry_date, b.strike, b.option_type) ss.day, b.expiry_date, b.strike, b.option_type, b.oi
  from sess ss join par on true join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts < ss.day::timestamp at time zone 'Asia/Kolkata'
    and b.asof_ts >= timestamptz '2026-10-05 00:00+05:30' and (b.asof_ts at time zone 'Asia/Kolkata')::time in (time '15:30', time '15:40')
  order by ss.day, b.expiry_date, b.strike, b.option_type, b.asof_ts desc
), snap as (
  select r.ts, r.mark, r.clock, r.day, s.run_id, s.expiry_date, s.strike, s.option_type, coalesce(s.oi, 0) as oi, s.iv, s.spot,
         dense_rank() over (partition by r.day order by s.expiry_date) as rk
  from r join public.option_chain_snapshots s on s.ts = r.ts, par where s.symbol = sym
), legs as materialized (
  select x.*, coalesce(b.oi, p.oi, 0) as bar_oi, case when ss.next_day is not null then coalesce(c.oi, p.oi, 0) end as ctl_oi
  from snap x join sess ss using (day) cross join par
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = x.mark and b.expiry_date = x.expiry_date and b.strike = x.strike and b.option_type = x.option_type
  left join earlier p on p.day = x.day and p.expiry_date = x.expiry_date and p.strike = x.strike and p.option_type = x.option_type
  left join public.data1_overlap_bars c on c.underlying = sym and c.asof_ts = (ss.next_day + x.clock) at time zone 'Asia/Kolkata'
    and c.expiry_date = x.expiry_date and c.strike = x.strike and c.option_type = x.option_type
  where x.rk <= 2 and (x.expiry_date <> x.day or x.clock <= time '15:00' or x.clock = time '15:40')
), side as materialized (
  select day, rk, expiry_date, clock, option_type, sum(oi)::numeric as a, sum(bar_oi)::numeric as b, sum(ctl_oi)::numeric as c
  from legs group by 1, 2, 3, 4, 5
), g as (
  select day, rk, option_type, clock, (b - a) / nullif(a, 0) * 100 as gap from side where clock between time '09:20' and time '10:30'
), rowz as (
  select 0 as o, day::text as day, rk, option_type as side, clock, round(gap, 3) as v from g
  union all select 1, 'over 0.6 %', rk, 'both', clock, count(*) filter (where abs(gap) > 0.6) from g group by rk, clock
)
select case rk when 1 then 'front' else 'next' end as which, day, side,
       max(v) filter (where clock = time '09:20') as g_0920,
       max(v) filter (where clock = time '09:25') as g_0925,
       max(v) filter (where clock = time '09:30') as g_0930,
       max(v) filter (where clock = time '09:35') as g_0935,
       max(v) filter (where clock = time '09:40') as g_0940,
       max(v) filter (where clock = time '09:45') as g_0945,
       max(v) filter (where clock = time '09:50') as g_0950,
       max(v) filter (where clock = time '09:55') as g_0955,
       max(v) filter (where clock = time '10:00') as g_1000,
       max(v) filter (where clock = time '10:05') as g_1005,
       max(v) filter (where clock = time '10:10') as g_1010,
       max(v) filter (where clock = time '10:15') as g_1015,
       max(v) filter (where clock = time '10:20') as g_1020,
       max(v) filter (where clock = time '10:25') as g_1025,
       max(v) filter (where clock = time '10:30') as g_1030
from rowz group by o, day, rk, side order by rk, o, day, side;
