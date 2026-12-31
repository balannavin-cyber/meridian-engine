-- MR-DATA gate S1v (engine, 31 Dec 2026, 07:30 IST, point 4): SENSEX, THE CLOSING READING OF THE CONTRACT THAT BECOMES THE FRONT, OLDER VENDOR AGAINST FYERS. READ ONLY.
-- THE DEFINITIONS, written 31 Dec 2026, before any closing reading of these days was compared; accepted by the engine that day, 07:46 IST (#214). Needs no pull: both vendors' bars are loaded.
-- A gate of its own beside S1f. S1f shows that Fyers' closing reading is our own; S1v shows that the older vendor's is Fyers'.
--
-- WHAT IS KNOWN BEFOREHAND: G1b's second run (26 Dec) compared the two vendors on the next expiry of these four days, at the marks from 09:20 to 15:10. Medians, call and put side:
--            17 Jun 0.016 and 0.118 %, 18 Sep 0.005 and 0.000, 18 Dec 0.001 and 0.000, 12 Mar 0.001 and 0.005. SO A PASS IS LIKELY. The last twenty minutes were never compared.
--
-- THE FOUR   the SENSEX expiry days of the four weeks loaded on 26 Dec, with the contract X that is next on that day, and the session before for the control:
--              17 June 2025       X = 24 June 2025          before: 16 June 2025
--              18 September 2025  X = 25 September 2025     before: 17 September 2025
--              18 December 2025   X = 24 December 2025      before: 17 December 2025
--              12 March 2026      X = 19 March 2026         before: 11 March 2026
--            Each has a later session loaded for both vendors: 18 June, 19 September, 19 December, 13 March. Not needed: only the closing reading is judged.
-- OLDER      hist_option_bars_1m: each leg of X, the last bar of the day that began before 15:30 (its label is IST written as UTC); else its last reading of an earlier session of
--            that week; else 0.
-- FYERS      data1_overlap_bars: each leg of X, the reading of 15:30, which is the last bar finished by then; else its last reading of an earlier session of that week; else 0.
-- LEGS       all legs of X that either vendor holds on that day or earlier that week, so a leg that one of them lacks counts in full.
-- LINE       |older - Fyers| / Fyers, total open interest a side, in %. At most 0.6 on BOTH sides on EVERY ONE of the four. One miss fails the gate.
-- JUDGED     a day counts if each vendor has a bar of X that began between 15:25 and 15:30 on that day. Fyers fills a minute without a trade with a copy, the older vendor has no bar
--            there; one leg is enough. ALL FOUR MUST BE JUDGED; fewer is NO VERDICT, and the day is named with its reason.
-- CONTROL    the older vendor's last reading of the session before, in place of that of the day. On EVERY ONE of the four at least one side must be over 0.6 %. If not: no verdict.
-- SHOWN      legs held by one vendor only, and their open interest; how many legs carry an earlier session's reading; the last bar's time for each vendor.
-- VERDICT    PASS only if the line holds on all four and the control misses on all four. No line moves on a miss.
-- WHAT A PASS COVERS: for SENSEX's older year, the previous close on the first session of a new front, taken from the older vendor with the stop at 15:30. Together with a PASS of S1f
--            the change on that session may be built, from 10:00. Nothing else of the next expiry's open interest: that stays out by gate G1a. Four days in four months are few; the
--            verdict says so.
-- ROWS       the verdict first, then the four days. Gaps in % of Fyers' side. x_ = the control. NO VERDICT comes before PASS and FAIL: fewer than four judged, or a control that does not miss.
with d(day, x, before) as (values (date '2025-06-17', date '2025-06-24', date '2025-06-16'), (date '2025-09-18', date '2025-09-25', date '2025-09-17'),
                                  (date '2025-12-18', date '2025-12-24', date '2025-12-17'), (date '2026-03-12', date '2026-03-19', date '2026-03-11')),
ses as (  -- the day and the earlier days of its week, from Monday
  select d.*, g::date as s from d cross join lateral generate_series(date_trunc('week', d.day::timestamp), d.day::timestamp, interval '1 day') g
), older_raw as materialized (
  select ses.day, ses.before, ses.s, o.* from ses cross join lateral (
    select distinct on (h.strike, h.option_type) h.strike::numeric as strike, h.option_type::text as option_type, h.oi::numeric as oi, extract(epoch from h.bar_ts - ses.s::timestamp at time zone 'UTC')::int / 60 as began
    from public.hist_option_bars_1m h
    where h.instrument_id = (select id from public.instruments where symbol = 'SENSEX') and h.trade_date = ses.s and h.expiry_date = ses.x
      and h.bar_ts >= (ses.s + time '09:15') at time zone 'UTC' and h.bar_ts < (ses.s + time '15:30') at time zone 'UTC'
    order by h.strike, h.option_type, h.bar_ts desc) o
), fyers_raw as materialized (
  select ses.day, ses.before, ses.s, b.strike, b.option_type, b.oi::numeric as oi, extract(epoch from b.bar_ts - ses.s::timestamp at time zone 'Asia/Kolkata')::int / 60 as began
  from ses join public.data1_overlap_bars b on b.underlying = 'SENSEX' and b.asof_ts = (ses.s + time '15:30') at time zone 'Asia/Kolkata' and b.expiry_date = ses.x
), older as (select distinct on (day, strike, option_type) * from older_raw order by day, strike, option_type, s desc),
fyers as (select distinct on (day, strike, option_type) * from fyers_raw order by day, strike, option_type, s desc),
ctl as (select distinct on (day, strike, option_type) * from older_raw where s <= before order by day, strike, option_type, s desc),
legs as (
  select day, strike, option_type, o.oi as o, f.oi as f, c.oi as c, o.s < day as o_old, f.s < day as f_old, o.oi is null as no_o, f.oi is null as no_f
  from older o full join fyers f using (day, strike, option_type) full join ctl c using (day, strike, option_type)
), side as (
  select day, option_type, coalesce(sum(o), 0) as o, coalesce(sum(f), 0) as f, coalesce(sum(c), 0) as c, count(*) filter (where no_f) as only_older, coalesce(sum(o) filter (where no_f), 0) as oi_only_older,
         count(*) filter (where no_o) as only_fyers, coalesce(sum(f) filter (where no_o), 0) as oi_only_fyers, count(*) filter (where o_old) as older_carried, count(*) filter (where f_old) as fyers_carried
  from legs group by 1, 2
), one as (
  select d.day, d.x, d.before, max(s.o) filter (where s.option_type = 'CE') as older_ce, max(s.f) filter (where s.option_type = 'CE') as fyers_ce, max(s.o) filter (where s.option_type = 'PE') as older_pe,
         max(s.f) filter (where s.option_type = 'PE') as fyers_pe, max(100 * abs(s.o - s.f) / nullif(s.f, 0)) filter (where s.option_type = 'CE') as ce, max(100 * abs(s.o - s.f) / nullif(s.f, 0)) filter (where s.option_type = 'PE') as pe,
         max(100 * abs(s.c - s.f) / nullif(s.f, 0)) filter (where s.option_type = 'CE') as x_ce, max(100 * abs(s.c - s.f) / nullif(s.f, 0)) filter (where s.option_type = 'PE') as x_pe,
         sum(s.only_older)::int as only_older, sum(s.oi_only_older) as oi_only_older, sum(s.only_fyers)::int as only_fyers, sum(s.oi_only_fyers) as oi_only_fyers, sum(s.older_carried)::int as older_carried,
         sum(s.fyers_carried)::int as fyers_carried, (select max(began) from older_raw r where r.day = d.day and r.s = d.day) as o_last, (select max(began) from fyers_raw r where r.day = d.day and r.s = d.day) as f_last,
         exists (select 1 from older_raw r where r.day = d.day and r.s = d.before) as has_before
  from d left join side s using (day) group by d.day, d.x, d.before
), res as (
  select *, coalesce(o_last >= 925 and f_last >= 925, false) as judged, coalesce(ce <= 0.6 and pe <= 0.6, false) as holds, has_before and coalesce(greatest(x_ce, x_pe) > 0.6, false) as misses from one
), v as (
  select count(*) filter (where judged) as n, bool_and(holds) as holds, bool_and(misses) as misses from res
)
select 'S1v SENSEX' as day, case when n < 4 then 'NO VERDICT' when not misses then 'NO VERDICT' when holds then 'PASS' else 'FAIL' end as result,
       n || ' of 4 days judged; ' || case when n < 4 then 'all four are needed' when not misses then 'the control does not miss on every day' when holds then 'the line holds on both sides of all four, and the control misses on all four. '
         || 'Said beforehand: a pass was likely (G1b); only the last twenty minutes were new; four days are few' else 'the line is missed on at least one side of one day' end as note,
       null::date as contract, null::numeric as gap_ce, null::numeric as gap_pe, null::numeric as x_gap_ce, null::numeric as x_gap_pe, null::numeric as older_ce, null::numeric as fyers_ce, null::numeric as older_pe, null::numeric as fyers_pe,
       null::int as legs_only_older, null::numeric as oi_only_older, null::int as legs_only_fyers, null::numeric as oi_only_fyers, null::int as older_carried, null::int as fyers_carried, null::text as older_last, null::text as fyers_last
from v
union all
(select day::text, case when not judged then 'NOT JUDGED' when holds then 'ok' else 'MISS' end || case when misses then '' else ', control does not miss' end,
        case when o_last is null then 'the older vendor has no bar that day' when f_last is null then 'Fyers has no bar that day' when not judged then 'no bar begun from 15:25 on at one vendor' when not has_before then 'no session before' else 'control: ' || before end,
        x, round(ce, 3), round(pe, 3), round(x_ce, 3), round(x_pe, 3), older_ce, fyers_ce, older_pe, fyers_pe, only_older, oi_only_older, only_fyers, oi_only_fyers, older_carried, fyers_carried,
        to_char(make_interval(mins => o_last), 'HH24:MI'), to_char(make_interval(mins => f_last), 'HH24:MI') from res order by day);
