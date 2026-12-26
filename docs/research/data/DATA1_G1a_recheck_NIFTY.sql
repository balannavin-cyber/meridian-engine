-- MR-DATA DATA1, condition A of the engine's ruling of 26 Dec 2026: gate G1a run again after the reload, compared by the database itself
-- with the 72 cells of the verdict (DATA1_G1a_verdict_2026-12-26.md, section 6). READ ONLY. Supabase SQL editor.
-- The inner query is DATA1_G1a_compare.sql, unchanged. Expected: one row each, cells 36, equal 36, different 0, missing 0.
-- Limit: leg, call, put, right minute, 3 minutes earlier, control and absent share are compared as rounded in the verdict (0.001 %).

-- NIFTY
with exp(day, which, expiry_date, leg_pct, ce_pct, pe_pct, at_pct, m3_pct, ctl_pct, absent_pct) as (values
  (date '2026-10-05', 'front', date '2026-10-06', 0.107, 0.002, 0.031, 0.146, 1.473, 66.074, 0.011),
  (date '2026-10-05', 'next', date '2026-10-13', 0.104, 0.011, 0.021, 0.103, 0.853, 65.355, 0.017),
  (date '2026-10-06', 'front', date '2026-10-06', 0.057, 0.001, 0.001, 0.047, 1.689, 47.812, 0.001),
  (date '2026-10-06', 'next', date '2026-10-13', 0.068, 0.005, 0.007, 0.067, 0.608, 102.642, 0.001),
  (date '2026-10-07', 'front', date '2026-10-13', 0.118, 0.001, 0.003, 0.130, 1.396, 43.225, 0.000),
  (date '2026-10-07', 'next', date '2026-10-19', 0.235, 0.092, 0.087, 0.272, 1.405, 85.851, 0.110),
  (date '2026-10-08', 'front', date '2026-10-13', 0.080, 0.003, 0.002, 0.095, 1.170, 53.504, 0.000),
  (date '2026-10-08', 'next', date '2026-10-19', 0.122, 0.010, 0.037, 0.186, 1.000, 50.995, 0.005),
  (date '2026-10-09', 'front', date '2026-10-13', 0.104, 0.001, 0.002, 0.151, 1.204, 38.841, 0.000),
  (date '2026-10-09', 'next', date '2026-10-19', 0.092, 0.006, 0.014, 0.104, 0.731, 74.110, 0.003),
  (date '2026-10-12', 'front', date '2026-10-13', 0.034, 0.001, 0.002, 0.022, 1.211, 48.170, 0.000),
  (date '2026-10-12', 'next', date '2026-10-19', 0.056, 0.006, 0.009, 0.049, 0.715, 68.101, 0.000),
  (date '2026-10-13', 'front', date '2026-10-13', 0.095, 0.001, 0.002, 0.142, 1.598, 47.226, 0.000),
  (date '2026-10-13', 'next', date '2026-10-19', 0.072, 0.007, 0.012, 0.078, 0.864, 119.948, 0.000),
  (date '2026-10-14', 'front', date '2026-10-19', 0.087, 0.002, 0.002, 0.102, 1.264, 37.244, 0.000),
  (date '2026-10-14', 'next', date '2026-10-27', 0.041, 0.003, 0.007, 0.047, 0.261, 12.963, 0.006),
  (date '2026-10-15', 'front', date '2026-10-19', 0.023, 0.001, 0.001, 0.017, 1.141, 71.331, 0.000),
  (date '2026-10-15', 'next', date '2026-10-27', 0.029, 0.003, 0.005, 0.037, 0.370, 21.195, 0.003),
  (date '2026-10-16', 'front', date '2026-10-19', 0.028, 0.001, 0.004, 0.036, 1.349, 54.716, 0.000),
  (date '2026-10-16', 'next', date '2026-10-27', 0.030, 0.002, 0.005, 0.057, 0.395, 27.158, 0.003),
  (date '2026-10-19', 'front', date '2026-10-19', 0.078, 0.000, 0.001, 0.047, 2.266, 48.724, 0.000),
  (date '2026-10-19', 'next', date '2026-10-27', 0.045, 0.004, 0.004, 0.047, 0.669, 95.322, 0.002),
  (date '2026-10-22', 'front', date '2026-10-27', 0.036, 0.001, 0.001, 0.047, 0.770, 34.408, 0.000),
  (date '2026-10-22', 'next', date '2026-11-03', 0.085, 0.005, 0.012, 0.117, 0.812, 43.771, 0.003),
  (date '2026-10-23', 'front', date '2026-10-27', 0.049, 0.002, 0.002, 0.065, 1.117, 29.261, 0.000),
  (date '2026-10-23', 'next', date '2026-11-03', 0.060, 0.007, 0.008, 0.055, 0.649, 37.698, 0.001),
  (date '2026-10-26', 'front', date '2026-10-27', 0.046, 0.002, 0.002, 0.059, 1.233, 41.481, 0.000),
  (date '2026-10-26', 'next', date '2026-11-03', 0.050, 0.006, 0.008, 0.046, 0.767, 65.136, 0.000),
  (date '2026-10-27', 'front', date '2026-10-27', 0.086, 0.002, 0.003, 0.138, 1.556, 36.656, 0.000),
  (date '2026-10-27', 'next', date '2026-11-03', 0.065, 0.006, 0.007, 0.074, 0.686, 133.757, 0.000),
  (date '2026-10-28', 'front', date '2026-11-03', 0.099, 0.001, 0.001, 0.224, 1.524, 31.724, 0.000),
  (date '2026-10-28', 'next', date '2026-11-09', 0.207, 0.066, 0.058, 0.252, 1.092, 61.660, 0.092),
  (date '2026-10-29', 'front', date '2026-11-03', 0.048, 0.001, 0.003, 0.058, 1.160, 57.534, 0.000),
  (date '2026-10-29', 'next', date '2026-11-09', 0.070, 0.007, 0.010, 0.079, 0.843, 64.594, 0.004),
  (date '2026-10-30', 'front', date '2026-11-03', 0.045, 0.001, 0.002, 0.077, 1.338, null::numeric, 0.000),
  (date '2026-10-30', 'next', date '2026-11-09', 0.074, 0.006, 0.012, 0.108, 0.724, null::numeric, 0.001)
), now_ as (
with params as (select 'NIFTY'::text as sym),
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
select 'NIFTY' as index, count(*) as cells, count(*) filter (where equal) as equal, count(*) filter (where e_day is not null and n_day is not null and not equal) as different,
       count(*) filter (where e_day is null or n_day is null) as missing,
       string_agg(coalesce(e_day, n_day)::text || ' ' || coalesce(which, '?'), ', ') filter (where not equal or e_day is null or n_day is null) as which_cells
from c;
