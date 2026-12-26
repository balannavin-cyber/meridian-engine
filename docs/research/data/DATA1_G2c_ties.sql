-- MR-DATA gate G2c, asked for by the engine on 26 Dec 2026, not blocking: on how many runs did the near-tie rule decide the wall line?
-- READ ONLY. The query is DATA1_G2c_compare.sql up to its walls, unchanged; only the last step differs. The verdict does not change.
-- near_tie_runs: a put or call runner-up at 98 % or more. decided_by_rule: the bars' wall was the runner-up, so the run passed only by the rule.
-- strict_pct: the wall line without the rule, over all runs.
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
), prevc as (
  select ss.day, s.expiry_date, s.option_type, s.a as pa, s.b as pb from sess ss join side s on s.day = ss.prev_day and s.clock = time '15:40'
), chg as (
  select s.day, s.rk, s.expiry_date, s.clock, abs((s.a - p.pa) - (s.b - p.pb)) <= 0.006 * s.a as ok, abs((s.a - p.pa) - (s.c - p.pb)) <= 0.006 * s.a as ctl
  from side s join prevc p using (day, expiry_date, option_type) where s.clock < time '15:40'
), clo as (
  select day, rk, expiry_date, max(abs(b - a) / nullif(a, 0) * 100) filter (where option_type = 'CE') as ce, max(abs(b - a) / nullif(a, 0) * 100) filter (where option_type = 'PE') as pe,
         max(abs(c - a) / nullif(a, 0) * 100) as ctl
  from side where clock = time '15:40' group by 1, 2, 3
), near as (
  select distinct on (ts, expiry_date) ts, expiry_date, spot, iv from (
    select ts, expiry_date, strike, max(spot) as spot, avg(iv) filter (where iv > 0) as iv from legs where clock < time '15:40' group by 1, 2, 3) q
  order by ts, expiry_date, abs(strike - spot), strike
), k as (
  select ts, day, clock, rk, expiry_date, run_id, strike, coalesce(sum(oi) filter (where option_type = 'CE'), 0) as a_c, coalesce(sum(oi) filter (where option_type = 'PE'), 0) as a_p,
         coalesce(sum(bar_oi) filter (where option_type = 'CE'), 0) as b_c, coalesce(sum(bar_oi) filter (where option_type = 'PE'), 0) as b_p,
         coalesce(sum(ctl_oi) filter (where option_type = 'CE'), 0) as n_c, coalesce(sum(ctl_oi) filter (where option_type = 'PE'), 0) as n_p, bool_or(ctl_oi is not null) as has_c
  from legs where clock < time '15:40' group by 1, 2, 3, 4, 5, 6, 7
), win as (
  select k.*, h.put_wall_strike as h_put, h.call_wall_strike as h_call,
         abs(k.strike - case k.rk when 1 then h.spot else n.spot end) <= par.band * case k.rk when 1 then h.spot * h.atm_iv else n.spot * n.iv end / 100.0
           * sqrt(greatest(case k.rk when 1 then h.dte else k.expiry_date - k.day end, 1)::numeric / 252.0) as inside
  from k cross join par left join near n using (ts, expiry_date)
  left join public.gex_cycle_history h on h.symbol = par.sym and h.run_id = k.run_id and h.expiry_date = k.expiry_date
), w as (
  select ts, day, clock, rk, expiry_date, max(h_put) as h_put, max(h_call) as h_call, bool_or(has_c) as has_c, count(*) filter (where inside) as n_in,
         array_agg(strike order by a_p desc, strike) filter (where inside and a_p > 0) as sp, array_agg(a_p order by a_p desc, strike) filter (where inside and a_p > 0) as vp,
         array_agg(strike order by a_c desc, strike) filter (where inside and a_c > 0) as sc, array_agg(a_c order by a_c desc, strike) filter (where inside and a_c > 0) as vc,
         (array_agg(strike order by b_p desc, strike) filter (where inside and b_p > 0))[1] as bp, (array_agg(strike order by b_c desc, strike) filter (where inside and b_c > 0))[1] as bc,
         (array_agg(strike order by n_p desc, strike) filter (where inside and n_p > 0))[1] as np, (array_agg(strike order by n_c desc, strike) filter (where inside and n_c > 0))[1] as nc,
         max(a_p) filter (where strike = h_put and inside) as op_h, max(a_c) filter (where strike = h_call and inside) as oc_h
  from win group by 1, 2, 3, 4, 5
), wl as (
  select *, n_in > 0 as has_w, coalesce(vp[2] >= 0.98 * vp[1], false) as tp, coalesce(vc[2] >= 0.98 * vc[1], false) as tc from w
), f as (
  select rk, expiry_date = day as xd, has_w, tp or tc as tie, coalesce(bp = sp[1], false) as pe, coalesce(bc = sc[1], false) as ce,
         coalesce((bp = sp[1] or (tp and bp = sp[2])) and (bc = sc[1] or (tc and bc = sc[2])), false) as ok
  from wl
)
select case rk when 1 then 'front' else 'next' end as which, xd as expiry_day, count(*) as runs, count(*) filter (where tie) as near_tie_runs,
       count(*) filter (where ok and not (pe and ce)) as decided_by_rule, count(*) filter (where ok and not pe) as of_these_put, count(*) filter (where ok and not ce) as of_these_call,
       round(100.0 * avg((pe and ce)::int), 2) as strict_pct
from f where has_w group by rk, xd order by rk, xd;
