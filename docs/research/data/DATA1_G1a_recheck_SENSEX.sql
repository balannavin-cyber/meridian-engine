-- MR-DATA DATA1, condition A of the engine's ruling of 26 Dec 2026: gate G1a run again after the reload, compared by the database itself
-- with the 72 cells of the verdict (DATA1_G1a_verdict_2026-12-26.md, section 6). READ ONLY. Supabase SQL editor.
-- The inner query is DATA1_G1a_compare.sql, unchanged. Expected: one row each, cells 36, equal 36, different 0, missing 0.
-- Limit: leg, call, put, right minute, 3 minutes earlier, control and absent share are compared as rounded in the verdict (0.001 %).

-- SENSEX
with exp(day, which, expiry_date, leg_pct, ce_pct, pe_pct, at_pct, m3_pct, ctl_pct, absent_pct) as (values
  (date '2026-10-05', 'front', date '2026-10-08', 0.215, 0.032, 0.370, 0.250, 2.105, 57.577, 0.161),
  (date '2026-10-05', 'next', date '2026-10-15', 3.801, 1.197, 5.172, 3.777, 5.493, 170.053, 2.899),
  (date '2026-10-06', 'front', date '2026-10-08', 0.079, 0.018, 0.024, 0.129, 1.428, 152.595, 0.019),
  (date '2026-10-06', 'next', date '2026-10-15', 1.300, 0.505, 1.562, 1.339, 2.367, 182.008, 0.655),
  (date '2026-10-07', 'front', date '2026-10-08', 0.077, 0.004, 0.008, 0.176, 2.635, 108.548, 0.005),
  (date '2026-10-07', 'next', date '2026-10-15', 0.592, 0.271, 0.473, 0.593, 2.087, 142.536, 0.138),
  (date '2026-10-08', 'front', date '2026-10-08', 0.086, 0.002, 0.003, 0.252, 3.455, 58.630, 0.001),
  (date '2026-10-08', 'next', date '2026-10-15', 0.271, 0.041, 0.148, 0.261, 1.709, 233.915, 0.031),
  (date '2026-10-09', 'front', date '2026-10-15', 0.072, 0.012, 0.024, 0.093, 1.649, 59.181, 0.007),
  (date '2026-10-09', 'next', date '2026-10-22', 2.810, 1.307, 2.462, 2.813, 4.184, 163.154, 1.431),
  (date '2026-10-12', 'front', date '2026-10-15', 0.137, 0.011, 0.028, 0.110, 1.708, 39.932, 0.023),
  (date '2026-10-12', 'next', date '2026-10-22', 0.842, 0.389, 0.673, 0.796, 2.031, 92.249, 0.074),
  (date '2026-10-13', 'front', date '2026-10-15', 0.071, 0.007, 0.016, 0.113, 1.568, 158.462, 0.008),
  (date '2026-10-13', 'next', date '2026-10-22', 0.988, 0.168, 1.198, 0.838, 1.993, 155.867, 0.026),
  (date '2026-10-14', 'front', date '2026-10-15', 0.098, 0.005, 0.006, 0.205, 1.924, 99.846, 0.003),
  (date '2026-10-14', 'next', date '2026-10-22', 0.710, 0.172, 0.909, 0.694, 1.700, 133.208, 0.009),
  (date '2026-10-15', 'front', date '2026-10-15', 0.121, 0.005, 0.002, 0.280, 2.698, 64.757, 0.001),
  (date '2026-10-15', 'next', date '2026-10-22', 0.257, 0.042, 0.091, 0.249, 1.625, 331.873, 0.003),
  (date '2026-10-16', 'front', date '2026-10-22', 0.076, 0.008, 0.008, 0.102, 2.155, 48.595, 0.000),
  (date '2026-10-16', 'next', date '2026-10-29', 0.589, 0.106, 0.158, 0.593, 1.103, 32.409, 0.059),
  (date '2026-10-19', 'front', date '2026-10-22', 0.063, 0.005, 0.004, 0.137, 1.691, 353.953, 0.000),
  (date '2026-10-19', 'next', date '2026-10-29', 0.531, 0.066, 0.207, 0.520, 1.227, 229.365, 0.020),
  (date '2026-10-22', 'front', date '2026-10-22', 0.115, 0.002, 0.002, 0.300, 3.307, 49.161, 0.000),
  (date '2026-10-22', 'next', date '2026-10-29', 0.392, 0.042, 0.058, 0.430, 1.661, 254.767, 0.005),
  (date '2026-10-23', 'front', date '2026-10-29', 0.101, 0.011, 0.018, 0.178, 1.914, 45.784, 0.001),
  (date '2026-10-23', 'next', date '2026-11-05', 1.748, 0.603, 1.084, 1.737, 3.463, 66.639, 0.410),
  (date '2026-10-26', 'front', date '2026-10-29', 0.078, 0.007, 0.014, 0.140, 1.665, 33.894, 0.000),
  (date '2026-10-26', 'next', date '2026-11-05', 1.047, 0.395, 0.762, 1.060, 2.088, 68.612, 0.076),
  (date '2026-10-27', 'front', date '2026-10-29', 0.086, 0.012, 0.008, 0.116, 1.210, 159.319, 0.000),
  (date '2026-10-27', 'next', date '2026-11-05', 0.802, 0.497, 0.444, 0.798, 1.754, 207.682, 0.020),
  (date '2026-10-28', 'front', date '2026-10-29', 0.109, 0.009, 0.009, 0.212, 2.432, 108.998, 0.000),
  (date '2026-10-28', 'next', date '2026-11-05', 0.795, 0.170, 0.835, 0.799, 2.176, 101.035, 0.004),
  (date '2026-10-29', 'front', date '2026-10-29', 0.158, 0.004, 0.004, 0.188, 3.118, 59.352, 0.000),
  (date '2026-10-29', 'next', date '2026-11-05', 0.657, 0.073, 0.259, 0.425, 1.769, 274.562, 0.001),
  (date '2026-10-30', 'front', date '2026-11-05', 0.120, 0.017, 0.013, 0.196, 2.092, null::numeric, 0.000),
  (date '2026-10-30', 'next', date '2026-11-12', 5.209, 4.558, 4.059, 5.155, 7.180, null::numeric, 2.269)
), now_ as (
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
  select distinct on (ss.day, b.expiry_date, b.strike, b.option_type) ss.day, b.expiry_date, b.strike, b.option_type, b.oi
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
  select k.*, coalesce(b.oi, p.oi, 0) as bar_oi, b.oi is null and p.oi is null as absent,
         case when half then coalesce(m.oi, p.oi, 0) end as m3_oi, case when half and next_day is not null then coalesce(c.oi, p.oi, 0) end as ctl_oi
  from k cross join params
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = k.mark
    and b.expiry_date = k.expiry_date and b.strike = k.strike and b.option_type = k.option_type
  left join earlier p on p.day = k.day
    and p.expiry_date = k.expiry_date and p.strike = k.strike and p.option_type = k.option_type
  left join public.data1_overlap_bars m on k.half and m.underlying = sym and m.asof_ts = k.mark - interval '3 minutes'
    and m.expiry_date = k.expiry_date and m.strike = k.strike and m.option_type = k.option_type
  left join public.data1_overlap_bars c on k.half and c.underlying = sym and c.asof_ts = (k.next_day + k.clock) at time zone 'Asia/Kolkata'
    and c.expiry_date = k.expiry_date and c.strike = k.strike and c.option_type = k.option_type
), side as (
  select day, rk, ts, option_type, abs(sum(oi) - sum(bar_oi)) / nullif(sum(oi), 0) * 100 as pct from j group by 1, 2, 3, 4
), med as (
  select day, rk, percentile_cont(0.5) within group (order by pct) filter (where option_type = 'CE') as ce_pct,
         percentile_cont(0.5) within group (order by pct) filter (where option_type = 'PE') as pe_pct
  from side group by 1, 2
), fb as (
  select b.expiry_date, min((b.asof_ts at time zone 'Asia/Kolkata')::date) as first_bar_day
  from public.data1_overlap_bars b, params
  where b.underlying = sym and b.asof_ts >= timestamptz '2026-10-05 00:00+05:30' and b.asof_ts < timestamptz '2026-10-31 00:00+05:30'
  group by 1
), d as (
  select day, rk, expiry_date, bool_or(expiry_day) as expiry_day, count(distinct ts) as runs,
         sum(abs(oi - bar_oi)) / nullif(sum(oi), 0) * 100 as leg_pct,
         sum(oi) filter (where absent) / nullif(sum(oi), 0) * 100 as absent_pct,
         sum(abs(oi - bar_oi)) filter (where half) / nullif(sum(oi) filter (where half), 0) * 100 as at_pct,
         sum(abs(oi - m3_oi)) filter (where half) / nullif(sum(oi) filter (where half), 0) * 100 as m3_pct,
         sum(abs(oi - ctl_oi)) / nullif(sum(oi) filter (where ctl_oi is not null), 0) * 100 as ctl_pct
  from j group by 1, 2, 3
)
select sym, day, case rk when 1 then 'front' else 'next' end as which, expiry_date, expiry_day, runs, case when expiry_day then 69 else 71 end as expected,
       round(leg_pct::numeric, 3) as leg_pct, round(ce_pct::numeric, 3) as ce_pct, round(pe_pct::numeric, 3) as pe_pct,
       round(at_pct::numeric, 3) as at_pct, round(m3_pct::numeric, 3) as m3_pct, round(ctl_pct::numeric, 3) as ctl_pct,
       round(coalesce(absent_pct, 0)::numeric, 3) as absent_pct,
       exists (select 1 from earlier e where e.day = d.day and e.expiry_date = d.expiry_date) as judged,
       first_bar_day, count(*) filter (where not exists (select 1 from earlier e where e.day = d.day and e.expiry_date = d.expiry_date)) over () as not_judged_cells,
       leg_pct <= case rk when 1 then 1.0 else 1.5 end as leg_ok, ce_pct <= 0.3 and pe_pct <= 0.3 as side_ok,
       at_pct < m3_pct as minute_ok, coalesce(ctl_pct > case rk when 1 then 1.0 else 1.5 end, true) as control_fails
from d join med using (day, rk) left join fb using (expiry_date) cross join params order by day, rk
), c as (
  select e.day as e_day, n.day as n_day, e.which, (n.leg_pct, n.ce_pct, n.pe_pct, n.at_pct, n.m3_pct, n.ctl_pct, n.absent_pct)
         is not distinct from (e.leg_pct, e.ce_pct, e.pe_pct, e.at_pct, e.m3_pct, e.ctl_pct, e.absent_pct) as equal
  from exp e full join now_ n on n.day = e.day and n.which = e.which and n.expiry_date = e.expiry_date
)
select 'SENSEX' as index, count(*) as cells, count(*) filter (where equal) as equal, count(*) filter (where e_day is not null and n_day is not null and not equal) as different,
       count(*) filter (where e_day is null or n_day is null) as missing,
       string_agg(coalesce(e_day, n_day)::text || ' ' || coalesce(which, '?'), ', ') filter (where not equal or e_day is null or n_day is null) as which_cells
from c;
