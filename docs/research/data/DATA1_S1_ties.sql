-- MR-DATA gate S1, asked for by the engine on 31 Dec 2026: on how many runs did a wall pass ONLY by the near-tie rule? Put and call apart, ordinary and expiry days apart.
-- READ ONLY. Supabase SQL editor, once. For the record; the verdict of S1 (PASS) does not change. The query is DATA1_S1_compare.sql up to its walls, character for character (its test
-- checks that); only the last step differs.
-- near_tie   the runner-up of the stored chain holds 98 % or more of the leader, on that side
-- by_rule    the bars' wall on that side is the runner-up and not the leader, so that side passed only by the rule
-- by_rule_runs  runs with at least one such side: they would have missed without the rule. strict_pct: the wall line without the rule. walls_ok: with it, as S1 gave it (100.00)
with par as (select 'SENSEX'::text as sym, coalesce(public.get_parameter_num('wall.band.SENSEX'), 1.5) as band),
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
  select r.ts, r.mark, r.clock, r.day, s.run_id, s.expiry_date, s.strike, s.option_type, coalesce(s.oi, 0) as oi, dense_rank() over (partition by r.day order by s.expiry_date) as rk
  from r join public.option_chain_snapshots s on s.ts = r.ts, par where s.symbol = sym
), at_mark as (
  select x.*, b.oi as b_oi, c.oi as c_oi, ss.next_day
  from snap x join sess ss using (day) cross join par
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = x.mark and b.expiry_date = x.expiry_date and b.strike = x.strike and b.option_type = x.option_type
  left join public.data1_overlap_bars c on c.underlying = sym and c.asof_ts = (ss.next_day + x.clock) at time zone 'Asia/Kolkata'
    and c.expiry_date = x.expiry_date and c.strike = x.strike and c.option_type = x.option_type
  where (x.rk = 1 and (x.expiry_date <> x.day or x.clock <= time '15:00' or x.clock = time '15:40')) or (x.rk = 2 and x.clock = time '15:40')   -- the next expiry only for the close behind 6 and 13 November, shown
), joined as materialized (  -- a full join, so that the server must hash it; a leg of `earlier` alone falls out in the next step
  select day, expiry_date, strike, option_type, a.ts, a.mark, a.clock, a.run_id, a.rk, a.oi, a.b_oi, a.c_oi, a.next_day, p.oi as p_oi from at_mark a full join earlier p using (day, expiry_date, strike, option_type)
), legs as materialized (
  select *, coalesce(b_oi, p_oi, 0) as bar_oi, case when next_day is not null then coalesce(c_oi, p_oi, 0) end as ctl_oi from joined where ts is not null
), cl as materialized (  -- the 15:40 runs, front and next
  select day, expiry_date, strike, option_type, oi, bar_oi from legs where clock = time '15:40'
), fr as materialized (
  select day, min(expiry_date) as expiry_date from legs group by 1
), prevc as materialized (
  select day, expiry_date, option_type, sum(oi)::numeric as a, sum(bar_oi)::numeric as b from cl group by 1, 2, 3
), side as materialized (
  select day, expiry_date, clock, option_type, sum(oi)::numeric as a, sum(bar_oi)::numeric as b, sum(ctl_oi)::numeric as c from legs where rk = 1 group by 1, 2, 3, 4
), dy as (  -- a day, its front, and whether its close can be judged
  select ss.day, ss.prev_day, f.expiry_date, f.expiry_date = ss.day as xd, pf.expiry_date is distinct from f.expiry_date as new_front, exists (select 1 from side s where s.day = ss.day and s.clock = time '15:40') as has_run,
         lb.last_bar, coalesce((lb.last_bar at time zone 'Asia/Kolkata')::time + interval '1 minute' between time '15:35' and time '15:40', false) as has_bar, os.off_legs, os.off_oi
  from sess ss cross join par
  left join fr f on f.day = ss.day
  left join fr pf on pf.day = ss.prev_day
  left join lateral (select max(b.bar_ts) as last_bar from public.data1_overlap_bars b where b.underlying = sym and b.asof_ts = (ss.day + time '15:40') at time zone 'Asia/Kolkata' and b.expiry_date = f.expiry_date) lb on true
  left join lateral (select count(*) as off_legs, coalesce(sum(b.oi), 0) as off_oi from public.data1_overlap_bars b left join cl l on l.day = ss.day and l.expiry_date = f.expiry_date and l.strike = b.strike and l.option_type = b.option_type where l.day is null and b.underlying = sym and b.asof_ts = (ss.day + time '15:40') at time zone 'Asia/Kolkata' and b.expiry_date = f.expiry_date) os on true
), clo as (
  select d.day, d.has_run and d.has_bar as judged, max(100 * abs(s.b - s.a) / nullif(s.a, 0)) filter (where s.option_type = 'CE') as ce, max(100 * abs(s.b - s.a) / nullif(s.a, 0)) filter (where s.option_type = 'PE') as pe,
         max(100 * abs(s.c - s.a) / nullif(s.a, 0)) as ctl
  from dy d left join side s on s.day = d.day and s.clock = time '15:40' group by 1, 2
), chg as materialized (  -- a run-side with a judged close behind it; the first session of a new front apart
  select s.day, s.clock, d.new_front, abs((s.a - p.a) - (s.b - p.b)) <= 0.006 * s.a as ok, abs((s.a - p.a) - (s.c - p.b)) <= 0.006 * s.a as ctl
  from side s join dy d on d.day = s.day join clo q on q.day = d.prev_day and q.judged
  join prevc p on p.day = d.prev_day and p.expiry_date = s.expiry_date and p.option_type = s.option_type
  where s.clock < time '15:40'
), k as (
  select ts, day, clock, expiry_date, run_id, strike, coalesce(sum(oi) filter (where option_type = 'CE'), 0)::numeric as a_c, coalesce(sum(oi) filter (where option_type = 'PE'), 0)::numeric as a_p,
         coalesce(sum(bar_oi) filter (where option_type = 'CE'), 0)::numeric as b_c, coalesce(sum(bar_oi) filter (where option_type = 'PE'), 0)::numeric as b_p,
         coalesce(sum(ctl_oi) filter (where option_type = 'CE'), 0)::numeric as n_c, coalesce(sum(ctl_oi) filter (where option_type = 'PE'), 0)::numeric as n_p, bool_or(ctl_oi is not null) as has_c
  from legs where rk = 1 and clock < time '15:40' group by 1, 2, 3, 4, 5, 6
), win as (
  select k.*, h.run_id is not null as has_h, h.put_wall_strike as h_put, h.call_wall_strike as h_call, h.max_pain_strike as h_mp,
         abs(k.strike - h.spot) <= par.band * h.spot * h.atm_iv / 100.0 * sqrt(greatest(h.dte, 1)::numeric / 252.0) as inside,
         row_number() over (partition by k.ts order by k.strike) as pos
  from k cross join par left join public.gex_cycle_history h on h.symbol = par.sym and h.run_id = k.run_id and h.expiry_date = k.expiry_date
), w as (
  select ts, day, clock, bool_or(has_h) as has_h, max(h_put) as h_put, max(h_call) as h_call, max(h_mp) as h_mp, bool_or(has_c) as has_c, count(*) filter (where inside) > 0 as has_w,
         array_agg(strike order by a_p desc, strike) filter (where inside and a_p > 0) as sp, array_agg(a_p order by a_p desc, strike) filter (where inside and a_p > 0) as vp,
         array_agg(strike order by a_c desc, strike) filter (where inside and a_c > 0) as sc, array_agg(a_c order by a_c desc, strike) filter (where inside and a_c > 0) as vc,
         (array_agg(strike order by b_p desc, strike) filter (where inside and b_p > 0))[1] as bp, (array_agg(strike order by b_c desc, strike) filter (where inside and b_c > 0))[1] as bc,
         (array_agg(strike order by n_p desc, strike) filter (where inside and n_p > 0))[1] as np, (array_agg(strike order by n_c desc, strike) filter (where inside and n_c > 0))[1] as nc,
         max(a_p) filter (where strike = h_put and inside) as op_h, max(a_c) filter (where strike = h_call and inside) as oc_h
  from win group by 1, 2, 3
), wl as (
  select *, coalesce(vp[2] >= 0.98 * vp[1], false) as tp, coalesce(vc[2] >= 0.98 * vc[1], false) as tc from w
), tie as (
  select d.xd, wl.day, wl.has_w, coalesce(wl.tp, false) as tp, coalesce(wl.tc, false) as tc, coalesce(wl.tp and wl.bp = wl.sp[2], false) as rp, coalesce(wl.tc and wl.bc = wl.sc[2], false) as rc,
         coalesce(wl.bp = wl.sp[1] and wl.bc = wl.sc[1], false) as strict, coalesce((wl.bp = wl.sp[1] or (wl.tp and wl.bp = wl.sp[2])) and (wl.bc = wl.sc[1] or (wl.tc and wl.bc = wl.sc[2])), false) as ok
  from wl join dy d on d.day = wl.day where wl.has_w
)
select case when grouping(xd) = 1 then 'all' when xd then 'expiry days' else 'ordinary days' end as days, count(*) as runs, count(*) filter (where tp) as near_tie_put, count(*) filter (where tc) as near_tie_call,
       count(*) filter (where rp) as by_rule_put, count(*) filter (where rc) as by_rule_call, count(*) filter (where rp or rc) as by_rule_runs, round(100.0 * avg(strict::int), 2) as strict_pct, round(100.0 * avg(ok::int), 2) as walls_ok,
       string_agg(distinct day::text, ' ') filter (where rp or rc) as on_days
from tie group by grouping sets ((xd), ()) order by grouping(xd), xd;
