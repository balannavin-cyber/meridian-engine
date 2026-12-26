-- MR-DATA gate G1a (plan section 5): the pulled Fyers bars against our own stored snapshots, October 2026. READ ONLY.
-- Supabase SQL editor. NIFTY first; for SENSEX change the one word in the first line of params.
-- 5 to 30 Oct 2026, free days only. 21 Oct is left out (no capture, DX-15). Written before any comparison was run.
-- Definitions, fixed here:
--   run        a stored cycle whose time falls within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 on expiry day)
--   bar OI     the leg's last finished bar at that mark; if it has not traded that day, its last reading of any earlier
--              pulled session; if there is none, 0, so a leg Fyers does not hold counts in full as a difference
--   judged     false on the first pulled day of an expiry: there is no earlier session to carry from. Shown, not judged
--   leg_pct    sum of |stored OI - bar OI| over legs and runs / sum of stored OI, one figure a day and expiry
--   ce_pct, pe_pct  median over the day's runs of |total stored OI - total bar OI| / total stored OI
--   at_pct, m3_pct  leg_pct at the twelve half-hour marks: at the mark, and with the bars three minutes earlier
--   ctl_pct    the control: the same marks against the NEXT session's bars at the same clock. A leg with no bar there takes
--              the same earlier reading as the main comparison, else 0 (engine, 26 Dec). It must fail the leg line
--   expected   runs a full day has: 71; on expiry day 69 for the expiring contract (to 15:00)
--   first_bar_day  the first day the pull holds for that expiry; not_judged_cells counts the cells not judged in the whole
--              table, which must all have day = first_bar_day
--   absent_pct share of stored OI on legs with neither a bar that day nor an earlier reading (reported, no line)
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
from d join med using (day, rk) left join fb using (expiry_date) cross join params order by day, rk;
