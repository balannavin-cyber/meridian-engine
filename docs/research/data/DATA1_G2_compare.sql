-- MR-DATA gate G2 and G2b (plan section 5): open-interest change, walls and max pain from the pulled Fyers bars against what we stored,
-- October 2026. READ ONLY. Supabase SQL editor. NIFTY first; SENSEX (step 4) only after NIFTY is accepted: change the one word in params.
-- Written before any comparison was run. Open interest only: no price, no volatility of our own.
-- Definitions, fixed here:
--   run        as in G1a: a stored chain within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract);
--              21 Oct left out. runs / no_history: runs, and runs with no row in gex_cycle_history (reported, not judged)
--   bar OI     as in G1a: last finished bar at the mark; else the leg's last reading of an earlier pulled session; else 0
--   wall       the Board's rule in October (view of 15 Sep, full-day window on every day; the expiry-day switch came in December):
--              the strike with the largest put (call) OI within band x sigma of spot, sigma = spot x ATM IV x sqrt(max(dte,1)/252).
--              Spot, ATM IV and dte are the STORED ones of the same run for both sides, so the test is of open interest alone.
--              A window built on our own volatility is tested with G5
--   f_*        formula half: the stored chain through this code against the stored wall / max pain. Must be 100 %. An exact tie counts as
--              equal when both strikes hold the same OI, because the Board's view does not say which one it takes; an empty stored value counts as different
--   near_tie   the runner-up holds 98 % or more of the leader, stored chain, put or call side. Such runs are left out of same_walls;
--              over 15 % of them makes the gate inconclusive
--   same_walls both walls the same strike, stored chain against bars. Line 98 %
--   max pain   the Board's rule: least total payout over the chain's strikes, lower strike on a tie. same_mp line 95 %, far_mp (largest
--              distance in strikes) line 1
--   chg_ok     change of the side's total OI since 09:20, call and put: |stored change - bar change| at most 0.6 % of the side's stored OI.
--              Line 95 % of run-sides. The 09:20 run itself is left out (its change is 0 by definition)
--   prev_ce, prev_pe   G2b: |last OI of the previous pulled session - stored pre-open OI| / stored pre-open OI, worst day. Line 1.0 %.
--              Pre-open = the day's first stored chain, if before 09:15. Not judged on an expiry's first pulled day (blank)
--   new_front  on a day row: the contract was not the front in the previous session. For SENSEX that reading is its own line (engine, 26 Dec)
--   c_*        the control: the same marks against the NEXT session's bars. Each must miss its line
-- Rows: one a day, and first the pooled rows (day empty), which are the ones judged: ordinary days and expiry days apart.
with params as (select 'NIFTY'::text as sym),
par as (select sym, coalesce(public.get_parameter_num('wall.band.' || sym), 1.5) as band from params),
runs as (
  select distinct s.ts, date_bin('5 minutes', s.ts, timestamptz '2026-10-01 00:00+05:30') as mark, (s.ts at time zone 'Asia/Kolkata')::date as day
  from public.option_chain_snapshots s, params
  where s.symbol = sym and s.ts >= timestamptz '2026-10-05 00:00+05:30' and s.ts < timestamptz '2026-10-31 00:00+05:30'
), r as (
  select *, (mark at time zone 'Asia/Kolkata')::time as clock from runs
  where ts - mark < interval '60 seconds' and day <> date '2026-10-21'
    and (mark at time zone 'Asia/Kolkata')::time between time '09:20' and time '15:10'
), sess as (
  select day, lead(day) over (order by day) as next_day, lag(day) over (order by day) as prev_day from (select distinct day from r) d
), earlier as materialized (
  select distinct on (ss.day, b.expiry_date, b.strike, b.option_type) ss.day, b.expiry_date, b.strike, b.option_type, b.oi
  from sess ss join params on true join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts < ss.day::timestamp at time zone 'Asia/Kolkata'
    and b.asof_ts >= timestamptz '2026-10-05 00:00+05:30' and (b.asof_ts at time zone 'Asia/Kolkata')::time = time '15:30'
  order by ss.day, b.expiry_date, b.strike, b.option_type, b.asof_ts desc
), snap as (
  select r.ts, r.mark, r.clock, r.day, s.run_id, s.expiry_date, s.strike, s.option_type, coalesce(s.oi, 0) as oi,
         dense_rank() over (partition by r.day order by s.expiry_date) as rk
  from r join public.option_chain_snapshots s on s.ts = r.ts, params
  where s.symbol = sym
), legs as (
  select x.*, ss.next_day, coalesce(b.oi, p.oi, 0) as bar_oi, case when ss.next_day is not null then coalesce(c.oi, p.oi, 0) end as ctl_oi
  from snap x join sess ss using (day) cross join params
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = x.mark
    and b.expiry_date = x.expiry_date and b.strike = x.strike and b.option_type = x.option_type
  left join earlier p on p.day = x.day and p.expiry_date = x.expiry_date and p.strike = x.strike and p.option_type = x.option_type
  left join public.data1_overlap_bars c on c.underlying = sym and c.asof_ts = (ss.next_day + x.clock) at time zone 'Asia/Kolkata'
    and c.expiry_date = x.expiry_date and c.strike = x.strike and c.option_type = x.option_type
  where x.rk <= 2 and (x.expiry_date <> x.day or x.clock <= time '15:00')
), k as (
  select l.ts, l.day, l.clock, l.rk, l.expiry_date, l.run_id, l.strike,
         sum(oi) filter (where option_type = 'CE') as a_c, sum(oi) filter (where option_type = 'PE') as a_p,
         sum(bar_oi) filter (where option_type = 'CE') as b_c, sum(bar_oi) filter (where option_type = 'PE') as b_p,
         sum(ctl_oi) filter (where option_type = 'CE') as n_c, sum(ctl_oi) filter (where option_type = 'PE') as n_p, bool_or(next_day is not null) as has_next
  from legs l group by 1, 2, 3, 4, 5, 6, 7
), long as (
  select k.ts, k.day, k.clock, k.rk, k.expiry_date, k.strike, v.src, coalesce(v.oc, 0)::numeric as oc, coalesce(v.op, 0)::numeric as op,
         h.put_wall_strike as h_put, h.call_wall_strike as h_call, h.max_pain_strike as h_mp, h.run_id is not null as has_h,
         coalesce(abs(k.strike - h.spot) <= par.band * h.spot * h.atm_iv / 100.0 * sqrt(greatest(h.dte, 1)::numeric / 252.0), false) as inside
  from k cross join par
  left join public.gex_cycle_history h on h.symbol = par.sym and h.run_id = k.run_id and h.expiry_date = k.expiry_date
  cross join lateral (values ('chain', k.a_c, k.a_p, true), ('bars', k.b_c, k.b_p, true), ('ctl', k.n_c, k.n_p, k.has_next)) v(src, oc, op, use)
  where v.use
), cum as (
  select *, strike * sum(oc) over s - sum(strike * oc) over s
            + (sum(strike * op) over a - sum(strike * op) over s) - strike * (sum(op) over a - sum(op) over s) as pain,
         row_number() over s as pos
  from long
  window a as (partition by ts, expiry_date, src), s as (partition by ts, expiry_date, src order by strike rows unbounded preceding)
), one as (
  select ts, day, clock, rk, expiry_date, src, bool_or(has_h) as has_h, max(h_put) as h_put, max(h_call) as h_call, max(h_mp) as h_mp, sum(oc) as tc, sum(op) as tp,
         (array_agg(strike order by op desc, strike) filter (where inside and op > 0))[1] as put_w, (array_agg(strike order by oc desc, strike) filter (where inside and oc > 0))[1] as call_w,
         (array_agg(op order by op desc) filter (where inside and op > 0))[1] as p1, (array_agg(op order by op desc) filter (where inside and op > 0))[2] as p2,
         (array_agg(oc order by oc desc) filter (where inside and oc > 0))[1] as c1, (array_agg(oc order by oc desc) filter (where inside and oc > 0))[2] as c2,
         max(op) filter (where strike = h_put and inside) as op_h, max(oc) filter (where strike = h_call and inside) as oc_h,
         (array_agg(strike order by pain, strike))[1] as mp, (array_agg(pos order by pain, strike))[1] as mp_pos
  from cum group by 1, 2, 3, 4, 5, 6
), chg as (
  select *, tc - first_value(tc) over w as dc, tp - first_value(tp) over w as dp, clock = time '09:20' as is_first,
         first_value(clock) over w = time '09:20' as anchored
  from one window w as (partition by day, expiry_date, src order by ts)
), t as (
  select a.day, a.rk, a.expiry_date, a.expiry_date = a.day as expiry_day, a.has_h, a.is_first or not a.anchored as skip_chg,
         coalesce(a.p2 >= 0.98 * a.p1, false) or coalesce(a.c2 >= 0.98 * a.c1, false) as near_tie,
         coalesce(a.put_w is not distinct from a.h_put or a.op_h = a.p1, false) as f_put, coalesce(a.call_w is not distinct from a.h_call or a.oc_h = a.c1, false) as f_call,
         coalesce(a.mp = a.h_mp, false) as f_mp,
         b.put_w is not distinct from a.put_w and b.call_w is not distinct from a.call_w as same_walls, b.mp = a.mp as same_mp, abs(b.mp_pos - a.mp_pos) as far_mp,
         (abs(a.dc - b.dc) <= 0.006 * a.tc)::int + (abs(a.dp - b.dp) <= 0.006 * a.tp)::int as chg_ok,
         case when n.ts is not null then n.put_w is not distinct from a.put_w and n.call_w is not distinct from a.call_w end as c_walls, n.mp = a.mp as c_mp,
         case when n.ts is not null then (abs(a.dc - n.dc) <= 0.006 * a.tc)::int + (abs(a.dp - n.dp) <= 0.006 * a.tp)::int end as c_chg
  from chg a join chg b on b.src = 'bars' and b.ts = a.ts and b.expiry_date = a.expiry_date
  left join chg n on n.src = 'ctl' and n.ts = a.ts and n.expiry_date = a.expiry_date
  where a.src = 'chain'
), pre_ts as (
  select ss.day, s.expiry_date, min(s.ts) as ts
  from sess ss cross join params join public.option_chain_snapshots s on s.symbol = sym and s.ts >= ss.day::timestamp at time zone 'Asia/Kolkata'
    and s.ts < (ss.day + time '09:15') at time zone 'Asia/Kolkata'
  group by 1, 2
), pre as (
  select q.day, q.expiry_date, s.option_type, abs(sum(coalesce(e.oi, 0)) - sum(s.oi)) / nullif(sum(s.oi), 0) * 100 as pct
  from pre_ts q cross join params join public.option_chain_snapshots s on s.symbol = sym and s.ts = q.ts and s.expiry_date = q.expiry_date
  left join earlier e on e.day = q.day and e.expiry_date = q.expiry_date and e.strike = s.strike and e.option_type = s.option_type
  where exists (select 1 from earlier e2 where e2.day = q.day and e2.expiry_date = q.expiry_date)
  group by 1, 2, 3
), days as (
  select t.day, t.rk, t.expiry_date, max(p.pct) filter (where p.option_type = 'CE') as prev_ce, max(p.pct) filter (where p.option_type = 'PE') as prev_pe,
         t.rk = 1 and exists (select 1 from sess ss join t y on y.day = ss.prev_day where ss.day = t.day and y.rk = 1 and y.expiry_date <> t.expiry_date) as new_front
  from (select distinct day, rk, expiry_date from t) t left join pre p using (day, expiry_date) group by 1, 2, 3
), g as (
  select t.rk, t.expiry_day, t.day, count(*) as runs, count(*) filter (where not has_h) as no_history,
         round(100.0 * avg(f_put::int) filter (where has_h), 2) as f_put, round(100.0 * avg(f_call::int) filter (where has_h), 2) as f_call, round(100.0 * avg(f_mp::int) filter (where has_h), 2) as f_mp,
         round(100.0 * avg(near_tie::int) filter (where has_h), 1) as near_tie, count(*) filter (where has_h and not near_tie) as wall_runs,
         round(100.0 * avg(same_walls::int) filter (where has_h and not near_tie), 2) as same_walls, round(100.0 * avg(same_mp::int), 2) as same_mp, max(far_mp) as far_mp,
         round(50.0 * avg(chg_ok) filter (where not skip_chg), 2) as chg_ok,
         round(100.0 * avg(c_walls::int) filter (where has_h and not near_tie), 2) as c_walls, round(100.0 * avg(c_mp::int), 2) as c_mp, round(50.0 * avg(c_chg) filter (where not skip_chg), 2) as c_chg
  from t group by grouping sets ((t.rk, t.expiry_day), (t.rk, t.expiry_day, t.day))
)
select sym, case g.rk when 1 then 'front' else 'next' end as which, g.expiry_day, g.day, g.runs, g.no_history, g.f_put, g.f_call, g.f_mp, g.near_tie, g.wall_runs, g.same_walls,
       g.same_mp, g.far_mp, g.chg_ok, round(d.prev_ce::numeric, 3) as prev_ce, round(d.prev_pe::numeric, 3) as prev_pe, d.new_front, g.c_walls, g.c_mp, g.c_chg,
       case when g.day is null then g.f_put = 100 and g.f_call = 100 and g.f_mp = 100 end as formula_ok,
       case when g.day is null then case when g.near_tie > 15 then 'INCONCLUSIVE' when g.same_walls >= 98 then 'ok' else 'FAIL' end end as walls,
       case when g.day is null then case when g.same_mp >= 95 and g.far_mp <= 1 then 'ok' else 'FAIL' end end as max_pain,
       case when g.day is null then case when g.chg_ok >= 95 then 'ok' else 'FAIL' end end as oi_change,
       case when d.prev_ce is not null then d.prev_ce <= 1 and d.prev_pe <= 1 when g.day is null then d.prev_ce <= 1 and d.prev_pe <= 1 end as g2b_ok,
       case when g.day is null then g.c_walls < 98 and g.c_mp < 95 and g.c_chg < 95 end as control_fails
from g cross join params
left join lateral (select max(prev_ce) as prev_ce, max(prev_pe) as prev_pe, case when g.day is not null then bool_or(new_front) end as new_front
                   from days where days.rk = g.rk and (days.day = g.day or (g.day is null and (days.expiry_date = days.day) = g.expiry_day))) d on true
order by g.rk, g.expiry_day, g.day nulls first;
