-- MR-DATA gate S1 (page DATA1_SENSEX_step4_2026-12-31.md): SENSEX, front expiry, 2 to 13 November 2026. READ ONLY. Supabase SQL editor.
-- THE DEFINITIONS, written 31 Dec 2026, before any SENSEX bar of November was pulled and before any SENSEX open interest was
-- compared for this gate; accepted by the engine that day, 07:46 IST (#214). The form is gate G2c's (DATA1_G2c_compare.sql); max pain is gate G2's.
-- WHAT IS NOT NIFTY'S HERE: front only; the change of 6 and 13 November is judged by S1f and not here; max pain stands in the same gate.
--
-- SESSIONS   2, 3, 4, 5, 6, 9, 11, 12, 13 November 2026 (our own chain holds exactly these: count 2, 31 Dec). Expiry days 5 and 12. 30 October gives only its 15:40
--            reading. Sunday 8 November (Muhurat) is not in our capture and is left out of the bars too.
-- PREVIOUS   the session before in this list, on both sides: 2 Nov from 30 Oct; 9 Nov from 6 Nov; 11 Nov from 9 Nov.
-- FRONT      the nearest expiry of the stored run of that day, the expiring contract on its own day.
-- RUN        a stored chain within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 on the expiry day); and the 15:40 run.
--            EXPECTED: 7 ordinary days x 71 = 497 runs, 2 expiry days x 69 = 138. Under 90 % of either judged: that group is INCONCLUSIVE.
-- NOT JUDGED a mark without a stored run within 60 seconds: no run, counted. A day without our own 15:40 run, or without a Fyers bar finished between 15:35 and 15:40: its closing
--            is not judged, nor the change of the session after it, and the day is named. The closing line then has no verdict for that group: it asks for EVERY day.
--            30 October counts with the ordinary days.
-- BAR OI     Fyers' last finished bar of that day at the mark; else the leg's last reading of an earlier pulled session; else 0. The strikes are those of our own
--            stored run. Open interest that Fyers holds on a strike we do not store is counted and shown, not judged.
-- LINES, each for ordinary days and for expiry days apart:
--   CLOSING  |bars at 15:40 - our 15:40 run| / our run, in %, a side. At most 0.6 on EVERY day and side, 30 October included.
--   CHANGE   side total at the mark less the side total at the previous session's 15:40, stored against stored and bars against bars. The difference of the two
--            changes is at most 0.6 % of the side's stored open interest at the mark. 10:00 to 15:10. At least 95 % of run-sides.
--            Judged on 2, 3, 4, 9, 11 (ordinary, 630 run-sides expected) and 5, 12 November (expiry, 244). NOT on 6 and 13 November: the front was the next expiry
--            the session before, and its closing reading is what S1f tests. Shown there. 09:20 to 09:55: shown.
--   WALLS    the bars' put wall AND call wall equal the stored chain's, all runs 09:20 to 15:10. On a near-tie (the runner-up at 98 % or more of the leader) the bars'
--            wall may be either of the two strikes. At least 98 % of runs. From 10:00: shown.
--            Window, the same on both sides: spot plus and minus band x spot x ATM IV x sqrt(max(dte, 1) / 252), with spot, ATM IV and dte of gex_cycle_history for
--            that run, and the band of the parameter wall.band.SENSEX, 1.5 if there is none. The band used is printed.
--   MAX PAIN the strike with the least total payout over the strikes of the stored run, the lower one on a tie; bars against stored chain. The same strike on at least
--            95 % of runs, and never more than one strike of the stored list away.
--   FORMULA  the stored chain through this code against the Board's stored put wall, call wall and max pain. 100 % of runs that have a stored row.
-- NO WINDOW  a run without a stored row or without a stored ATM IV has no window: counted, not judged. Over 10 % of a group: that group is INCONCLUSIVE on the walls.
-- CONTROL    the same against the next session's bars (13 November has none). In each group every one of the four lines must be missed: closing (the smallest day over
--            0.6), change, walls, max pain. A line whose control does not miss it has no verdict.
--            ON 5 AND 12 NOVEMBER THE CONTRACT IS DEAD THE NEXT DAY and has no bar there. The code then falls back to the leg's reading of an earlier session, as in G2c. So for
--            the expiry days THE CONTROL IS THE CLOSING READING OF THE SESSION BEFORE (engine, 31 Dec, 07:46). Said beforehand: with two expiry days, walls and max pain may
--            hardly move from one session to the next. If the control does not miss there, that line has no verdict, and the gate does not pass on it.
-- VERDICT    PASS for a group only if every line holds, the formula is 100 % and every control misses. The gate passes only with both groups. No line moves on a miss.
-- WHAT A PASS COVERS: SENSEX, front expiry, Fyers bars that run to the contract's stop, from 10:00 for the change. Not the next expiry; not the older vendor
--            (G1b covers that); not the rebuilt window of our own ATM IV (S7).
-- ROWS       the gate, the two groups, then a row a day. Words: ok, FAIL, INCONCLUSIVE (under 90 % judged, or over 10 % without a window), NO CONTROL (the control does not miss),
--            NOT JUDGED (a closing is missing). c_ = the control. chg_n = run-sides from 10:00. off_strikes = legs that Fyers holds and our 15:40 run does not, and their open interest.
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
), cum as (
  select ts, src, strike, pos, strike * sum(oc) over s - sum(strike * oc) over s + (sum(strike * op) over a - sum(strike * op) over s) - strike * (sum(op) over a - sum(op) over s) as pain
  from win cross join lateral (values ('a', a_c, a_p, true), ('b', b_c, b_p, true), ('n', n_c, n_p, has_c)) v(src, oc, op, use) where v.use
  window a as (partition by ts, src), s as (partition by ts, src order by strike rows unbounded preceding)
), mp as (
  select ts, max(strike) filter (where src = 'a') as a, max(pos) filter (where src = 'a') as pa, max(strike) filter (where src = 'b') as b, max(pos) filter (where src = 'b') as pb, max(strike) filter (where src = 'n') as n, max(pos) filter (where src = 'n') as pn
  from (select distinct on (ts, src) ts, src, strike, pos from cum order by ts, src, pain, strike) q group by 1
), run as (
  select wl.day, clock, has_w, tp or tc as tie, coalesce((bp = sp[1] or (tp and bp = sp[2])) and (bc = sc[1] or (tc and bc = sc[2])), false) as wok,
         case when has_c then coalesce((np = sp[1] or (tp and np = sp[2])) and (nc = sc[1] or (tc and nc = sc[2])), false) end as wctl, mp.a = mp.b as mok, abs(mp.pa - mp.pb) as far, mp.a = mp.n as mctl, abs(mp.pa - mp.pn) as cfar,
         case when has_w then coalesce((h_put = sp[1] or op_h = vp[1]) and (h_call = sc[1] or oc_h = vc[1]), false) end as fw, case when has_h then coalesce(mp.a = h_mp, false) end as fm
  from wl join mp using (ts)
), g as (
  select grouping(d.day) as pooled, d.xd, d.day, count(run.day) as runs, count(*) filter (where not has_w) as no_window, 100.0 * avg(tie::int) filter (where has_w) as near_tie,
         100.0 * avg(wok::int) filter (where has_w) as walls_ok, 100.0 * avg(wok::int) filter (where has_w and clock >= time '10:00') as walls_10, 100.0 * avg(wctl::int) filter (where has_w) as c_walls,
         100.0 * avg(mok::int) as mp_ok, max(far) as mp_far, 100.0 * avg(mctl::int) as c_mp, max(cfar) as c_far, 100.0 * avg(fw::int) as f_walls, 100.0 * avg(fm::int) as f_mp
  from dy d left join run on run.day = d.day where d.xd is not null group by grouping sets ((d.xd), (d.xd, d.day))
), m as (
  select g.*, c.*, l.*, case when g.xd then 138 else 497 end as want, case when g.xd then 244 else 630 end as want_chg
  from g
  left join lateral (select 100.0 * avg(x.ok::int) filter (where not x.new_front and x.clock >= time '10:00') as chg_ok, count(*) filter (where not x.new_front and x.clock >= time '10:00') as chg_n,
                            100.0 * avg(x.ctl::int) filter (where not x.new_front and x.clock >= time '10:00') as c_chg, 100.0 * avg(x.ok::int) filter (where not x.new_front and x.clock < time '10:00') as chg_open,
                            100.0 * avg(x.ok::int) filter (where x.new_front and x.clock >= time '10:00') as chg_new_front
                     from chg x join dy y using (day) where y.xd = g.xd and (g.pooled = 1 or x.day = g.day)) c on true
  left join lateral (select max(q.ce) as close_ce, max(q.pe) as close_pe, min(q.ctl) as c_close, bool_and(q.judged) and count(*) = case when g.pooled = 0 then 1 when g.xd then 2 else 8 end as all_judged, string_agg(q.day::text, ' ') filter (where not q.judged) as missing,
                            sum(y.off_legs) as off_legs, sum(y.off_oi) as off_oi, min((y.last_bar at time zone 'Asia/Kolkata')::time) as last_bar
                     from clo q join dy y using (day) where y.xd = g.xd and (g.pooled = 1 or q.day = g.day)) l on true
), v as (
  select *, case when not all_judged then 'NOT JUDGED ' || coalesce(missing, 'a day') when coalesce(c_close, 0) <= 0.6 then 'NO CONTROL' when close_ce <= 0.6 and close_pe <= 0.6 then 'ok' else 'FAIL' end as closing,
         case when chg_n < 0.9 * want_chg then 'INCONCLUSIVE' when coalesce(c_chg, 100) >= 95 then 'NO CONTROL' when chg_ok >= 95 then 'ok' else 'FAIL' end as oi_change,
         case when runs < 0.9 * want or runs - no_window < 0.9 * want or no_window > 0.1 * runs then 'INCONCLUSIVE' when coalesce(c_walls, 100) >= 98 then 'NO CONTROL' when walls_ok >= 98 then 'ok' else 'FAIL' end as walls,
         case when runs < 0.9 * want then 'INCONCLUSIVE' when coalesce(c_mp, 100) >= 95 and coalesce(c_far, 0) <= 1 then 'NO CONTROL' when mp_ok >= 95 and mp_far <= 1 then 'ok' else 'FAIL' end as max_pain,
         coalesce(f_walls = 100 and f_mp = 100, false) as formula
  from m where pooled = 1
), vv as (
  select *, case when closing = 'ok' and oi_change = 'ok' and walls = 'ok' and max_pain = 'ok' and formula then 'PASS' when 'FAIL' in (closing, oi_change, walls, max_pain) or not formula then 'FAIL' else 'NO VERDICT' end as verdict from v
)
select 'GATE S1' as what, null::date as day, case when count(*) = 2 and bool_and(verdict = 'PASS') then 'PASS' when bool_or(verdict = 'FAIL') then 'FAIL' else 'NO VERDICT' end as verdict, null::text as closing, null::text as oi_change, null::text as walls, null::text as max_pain,
       null::boolean as formula, null::numeric as close_ce, null::numeric as close_pe, null::numeric as c_close, null::numeric as chg_ok, null::bigint as chg_n, null::numeric as c_chg, null::numeric as walls_ok, null::numeric as c_walls, null::numeric as mp_ok, null::bigint as mp_far,
       null::numeric as c_mp, null::bigint as c_far, null::bigint as runs, null::bigint as no_window, null::numeric as near_tie, null::numeric as walls_from_10, null::numeric as chg_open, null::numeric as chg_new_front, null::numeric as f_walls, null::numeric as f_mp,
       'band ' || (select band from par) as off_strikes, null::time as last_bar, 0 as o
from vv
union all
select case when xd then 'expiry days' else 'ordinary days' end, null, verdict, closing, oi_change, walls, max_pain, formula, round(close_ce, 3), round(close_pe, 3), round(c_close, 3), round(chg_ok, 2), chg_n, round(c_chg, 2), round(walls_ok, 2), round(c_walls, 2), round(mp_ok, 2), mp_far,
       round(c_mp, 2), c_far, runs, no_window, round(near_tie, 1), round(walls_10, 2), round(chg_open, 2), round(chg_new_front, 2), round(f_walls, 2), round(f_mp, 2), off_legs || ' legs, ' || off_oi, last_bar, case when xd then 2 else 1 end
from vv
union all
select case when xd then 'expiry day' else 'ordinary day' end, day, null, case when all_judged then 'judged' else 'NOT JUDGED' end, null, null, null, null, round(close_ce, 3), round(close_pe, 3), round(c_close, 3), round(chg_ok, 2), chg_n, round(c_chg, 2), round(walls_ok, 2), round(c_walls, 2),
       round(mp_ok, 2), mp_far, round(c_mp, 2), c_far, runs, no_window, round(near_tie, 1), round(walls_10, 2), round(chg_open, 2), round(chg_new_front, 2), round(f_walls, 2), round(f_mp, 2), off_legs || ' legs, ' || off_oi, last_bar, 3
from m where pooled = 0
order by o, day;
