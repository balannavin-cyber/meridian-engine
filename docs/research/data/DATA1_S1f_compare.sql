-- MR-DATA gate S1f (page DATA1_SENSEX_step4_2026-12-31.md, section 5a): SENSEX, THE FIRST SESSION OF A NEW FRONT. READ ONLY. Supabase SQL editor.
-- THE DEFINITIONS, written 31 Dec 2026, before the missing minutes were pulled and before any of these readings was compared; accepted by the engine that day, 07:46 IST (#214).
-- The new gate that the engine's ruling of 26 Dec 2026 asked for. It covers ONE reading: the last open interest of the contract that becomes the front, taken on the
-- day the old front expires. Nothing else of the next expiry's open interest: that stays out by gate G1a.
--
-- WHAT IS KNOWN BEFOREHAND, so that nobody takes it for news: G1a (26 Dec) judged SENSEX's next expiry on October's days by daily medians over the marks. Its side
--            line (0.3 %) failed on 8 of 14 days, but on none of the four expiry days: medians, call and put side, 8 Oct 0.041 and 0.148 %, 15 Oct 0.042 and 0.091,
--            22 Oct 0.042 and 0.058, 29 Oct 0.073 and 0.259. So a pass is likely in October. The reading of 15:40 itself was never compared; those bars were not
--            pulled. 5 and 12 NOVEMBER ARE THE ONLY SESSIONS NOT LOOKED AT IN ANY FORM.
--
-- PAIRS      closing day C and first session F, contract X:
--              8 Oct, 9 Oct, 15 Oct    15 Oct, 16 Oct, 22 Oct    22 Oct, 23 Oct, 29 Oct    29 Oct, 30 Oct, 5 Nov    5 Nov, 6 Nov, 12 Nov    12 Nov, 13 Nov, 19 Nov
--            X is the next expiry of our own chain on C and its front on F (count 2, 31 Dec: both are held, and X is in the runs after 15:35 on all six).
-- STORED     our own 15:40 run of C, contract X: total open interest a side.
-- BARS       the strikes of that run; for each leg Fyers' last bar of C finished by 15:40; else its last reading of an earlier pulled session; else 0.
-- CLOSING    |bars - stored| / stored, in %, a side. At most 0.6 on BOTH sides of EVERY judged session. One miss fails the gate.
-- CHANGE     on F, 10:00 to 15:10 (63 marks, 126 run-sides a session): side total of X at the mark less its closing reading of C, stored against stored and bars against
--            bars. The difference of the two changes at most 0.6 % of the side's stored open interest at the mark. At least 95 % of run-sides over all judged
--            sessions together. By session: shown. 09:20 to 09:55: shown.
-- JUDGED     a session counts if our own 15:40 run of C holds X, if Fyers has a bar of X finished between 15:35 and 15:40 on C, and if at least 57 of the 63 marks of F
--            have a stored run. A session that fails one of these is NOT JUDGED on either line, and is named with its reason. EXPECTED: six sessions, 756 run-sides.
--            A mark without a stored run within 60 seconds is not a run: counted, not judged. AT LEAST FIVE SESSIONS, otherwise NO VERDICT: shown, and the change stays blank on such days.
-- CONTROL    the bars' last reading of X on the session before C in place of that of C. It must miss both lines: on every judged session at least one side over 0.6 %, and
--            the change under 95 %. If it does not, there is no verdict.
--            THE SESSION BEFORE C is taken from our own chain, for the stored side and for the bars alike: 7, 14, 19 and 28 October, 4 and 11 November. For C = 22 October
--            it is THE 19TH (engine, 31 Dec): our capture failed on 21 October (FX-15). Fyers' bars of the 21st, if there are any, are used nowhere in this gate, neither
--            in the control nor as "an earlier pulled session" under BARS. The change on 23 October starts from the 22nd and is not affected.
--            The bars' last reading of an October session before C is that of 15:30, of 4 and 11 November that of 15:40: those October minutes were not pulled.
-- SHOWN      how much open interest stands on legs of X without a bar on C; the last bar's time; the gap at 15:30 beside the gap at 15:40 for the four October days.
-- ORDER      the results of 5 and 12 November stand first, before the verdict and before October's. The verdict text says in words: "October was likely to pass, by G1a; only 5 and
--            12 November were not looked at before in any form" (engine, 31 Dec).
-- VERDICT    PASS only if both lines hold and the control misses both. A MISS leaves the change of a new front's first session blank for good; no line moves.
-- WHAT A PASS COVERS: the change since the previous close on the first session of a new SENSEX front, from 10:00, built from Fyers bars that run to the contract's stop.
--            FOR THE OLDER YEAR IT IS NOT ENOUGH: there the bars are the older vendor's and the stop is 15:30. That is gate S1v (DATA1_S1v_compare.sql). The change on the first
--            session of a new front may be built there only if S1f AND S1v pass; if one fails it stays blank (engine, 31 Dec).
-- ROWS       5 and 12 November, the verdict, then October. x_ = the control. gap_1530 = the closing line taken at 15:30, on both sides. NO VERDICT comes before PASS and FAIL: fewer than five
--            sessions, or a control that does not miss.
with c(day, first_day, x, before) as (values
  (date '2026-10-08', date '2026-10-09', date '2026-10-15', date '2026-10-07'), (date '2026-10-15', date '2026-10-16', date '2026-10-22', date '2026-10-14'), (date '2026-10-22', date '2026-10-23', date '2026-10-29', date '2026-10-19'),
  (date '2026-10-29', date '2026-10-30', date '2026-11-05', date '2026-10-28'), (date '2026-11-05', date '2026-11-06', date '2026-11-12', date '2026-11-04'), (date '2026-11-12', date '2026-11-13', date '2026-11-19', date '2026-11-11')
), d as (  -- the day of the readings: C or F
  select c.*, 'C' as part, c.day as on_day from c union all select c.*, 'F', c.first_day from c
), r as (
  select d.day, d.part, d.x, d.on_day, q.ts, q.mark, (q.mark at time zone 'Asia/Kolkata')::time as clock
  from d cross join lateral (select distinct s.ts, date_bin('5 minutes', s.ts, timestamptz '2026-10-01 00:00+05:30') as mark from public.option_chain_snapshots s
       where s.symbol = 'SENSEX' and s.expiry_date = d.x and s.ts >= d.on_day::timestamp at time zone 'Asia/Kolkata' and s.ts < (d.on_day + 1)::timestamp at time zone 'Asia/Kolkata') q
  where q.ts - q.mark < interval '60 seconds' and case d.part when 'C' then (q.mark at time zone 'Asia/Kolkata')::time in (time '15:30', time '15:40') else (q.mark at time zone 'Asia/Kolkata')::time between time '09:20' and time '15:10' end
), late as materialized (  -- each leg's last reading of a session, 21 October left out
  select c.day, b.strike, b.option_type, (b.asof_ts at time zone 'Asia/Kolkata')::date as s, b.asof_ts, b.oi
  from c join public.data1_overlap_bars b on b.underlying = 'SENSEX' and b.expiry_date = c.x and b.asof_ts >= timestamptz '2026-10-05 00:00+05:30' and b.asof_ts < (c.day + 1)::timestamp at time zone 'Asia/Kolkata'
  where (b.asof_ts at time zone 'Asia/Kolkata')::time in (time '15:30', time '15:40') and (b.asof_ts at time zone 'Asia/Kolkata')::date <> date '2026-10-21'
), cls as materialized (  -- a leg's last reading before the day C, up to C, and up to the control's session
  select day, strike, option_type, (array_agg(l.oi order by l.asof_ts desc) filter (where l.s < day))[1] as p_oi, (array_agg(l.oi order by l.asof_ts desc))[1] as u_oi, (array_agg(l.oi order by l.asof_ts desc) filter (where l.s <= c.before))[1] as n_oi
  from late l join c using (day) group by 1, 2, 3
), at_mark as (
  select r.day, r.part, r.clock, s.strike, s.option_type, coalesce(s.oi, 0) as oi, b.oi as b_oi, b.bar_ts
  from r join public.option_chain_snapshots s on s.ts = r.ts and s.symbol = 'SENSEX' and s.expiry_date = r.x
  left join public.data1_overlap_bars b on b.underlying = 'SENSEX' and b.asof_ts = r.mark and b.expiry_date = r.x and b.strike = s.strike and b.option_type = s.option_type
), joined as materialized (  -- a full join, so that the server must hash it; a leg of `cls` alone falls out in the next step
  select day, strike, option_type, a.part, a.clock, a.oi, a.b_oi, a.bar_ts, q.p_oi, q.u_oi, q.n_oi from at_mark a full join cls q using (day, strike, option_type)
), legs as materialized (
  select day, part, clock, option_type, oi, b_oi is null as no_bar, coalesce(b_oi, case part when 'C' then p_oi else u_oi end, 0) as bar_oi, coalesce(n_oi, 0) as ctl_oi, bar_ts from joined where part is not null
), side as materialized (
  select day, part, clock, option_type, sum(oi)::numeric as a, sum(bar_oi)::numeric as b, sum(ctl_oi)::numeric as n, count(*) filter (where no_bar) as no_bar, coalesce(sum(oi) filter (where no_bar), 0) as oi_no_bar, max(bar_ts) as last_bar
  from legs group by 1, 2, 3, 4
), chg as materialized (
  select f.day, f.clock, abs((f.a - q.a) - (f.b - q.b)) <= 0.006 * f.a as ok, abs((f.a - q.a) - (f.b - q.n)) <= 0.006 * f.a as ctl
  from side f join side q on q.day = f.day and q.part = 'C' and q.clock = time '15:40' and q.option_type = f.option_type where f.part = 'F'
), one as (
  select c.*, l.*, h.*, e.gap_1530, m.marks, coalesce(l.last_bar + interval '1 minute' between time '15:35' and time '15:40', false) as has_bar
  from c
  left join lateral (select max(100 * abs(b - a) / nullif(a, 0)) filter (where option_type = 'CE') as ce, max(100 * abs(b - a) / nullif(a, 0)) filter (where option_type = 'PE') as pe, max(100 * abs(n - a) / nullif(a, 0)) as x_gap, count(*) = 2 as has_run,
                            sum(no_bar)::int as legs_no_bar, sum(oi_no_bar) as oi_no_bar, max((side.last_bar at time zone 'Asia/Kolkata')::time) as last_bar from side where side.day = c.day and part = 'C' and clock = time '15:40') l on true
  left join lateral (select max(100 * abs(b - a) / nullif(a, 0)) as gap_1530 from side where side.day = c.day and part = 'C' and clock = time '15:30') e on true
  left join lateral (select 100.0 * avg(ok::int) filter (where clock >= time '10:00') as chg_ok, count(*) filter (where clock >= time '10:00') as chg_n, 100.0 * avg(ctl::int) filter (where clock >= time '10:00') as x_chg,
                            100.0 * avg(ok::int) filter (where clock < time '10:00') as chg_open from chg where chg.day = c.day) h on true
  left join lateral (select count(distinct clock) filter (where clock >= time '10:00') as marks from side where side.day = c.day and part = 'F') m on true
), res as (
  select *, has_run and has_bar and marks >= 57 as judged, coalesce(ce <= 0.6 and pe <= 0.6, false) as holds, coalesce(x_gap > 0.6, false) as misses from one
), v as (
  select count(*) filter (where judged) as n, bool_and(holds) filter (where judged) as holds, bool_and(misses) filter (where judged) as misses,
         (select 100.0 * avg(ok::int) from chg join res r2 using (day) where r2.judged and clock >= time '10:00') as chg_ok, (select 100.0 * avg(ctl::int) from chg join res r2 using (day) where r2.judged and clock >= time '10:00') as x_chg,
         (select count(*) from chg join res r2 using (day) where r2.judged and clock >= time '10:00') as chg_n
  from res
)
select 'GATE S1f' as day, case when n < 5 then 'NO VERDICT' when not misses or x_chg >= 95 then 'NO VERDICT' when holds and chg_ok >= 95 then 'PASS' else 'FAIL' end as result,
       n || ' of 6 sessions judged; ' || case when n < 5 then 'five are needed' when not misses or x_chg >= 95 then 'the control does not miss both lines' else 'closing ' || case when holds then 'holds' else 'MISSED' end || ', change ' || case when chg_ok >= 95 then 'holds' else 'MISSED' end end
         || '. October was likely to pass, by G1a; only 5 and 12 November were not looked at before in any form' as note,
       null::date as contract, null::numeric as gap_ce, null::numeric as gap_pe, null::numeric as x_gap, round(chg_ok, 2) as chg_ok, chg_n, round(x_chg, 2) as x_chg, null::numeric as chg_open, null::numeric as gap_1530, null::bigint as marks, null::int as legs_without_bar, null::numeric as oi_without_bar, null::time as last_bar, 1 as o
from v
union all
select day::text, case when not judged then 'NOT JUDGED' when holds then 'closing ok' else 'closing MISSED' end || case when misses then '' else ', control does not miss' end,
       case when not coalesce(has_run, false) then 'no run of our own at 15:40 with this contract' when not has_bar then 'no Fyers bar finished between 15:35 and 15:40' when marks < 57 then 'fewer than 57 marks on the first session' else 'first session ' || first_day || ', control ' || before end,
       x, round(ce, 3), round(pe, 3), round(x_gap, 3), round(chg_ok, 2), chg_n, round(x_chg, 2), round(chg_open, 2), round(gap_1530, 3), marks, legs_no_bar, oi_no_bar, last_bar, case when day >= date '2026-11-01' then 0 else 2 end
from res
order by o, day;
