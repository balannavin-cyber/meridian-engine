-- MR-DATA gate G2b, diagnosis 2 (26 Dec 2026): why does the previous session's last OI miss the pre-open chain? READ ONLY, October 2026, free days.
-- One row a day, contract and side, over the strikes of the pre-open chain. All gaps in % of the pre-open OI:
--   bars_1530    previous session's 15:30 reading from the bars (what G2b tested)
--   stored_1530  our own stored chain of the previous session at the same moment: shows how much of the miss is NOT the bars' fault
--   stored_last  our own last stored chain of that session, taken at last_clock: shows what the minutes after 15:30 add (stop was 15:40)
--                what is left there changed after our last run, so no reading of that session could hold it
with params as (select 'NIFTY'::text as sym),
runs as (
  select distinct s.ts, (s.ts at time zone 'Asia/Kolkata')::date as day, (s.ts at time zone 'Asia/Kolkata')::time as clock
  from public.option_chain_snapshots s, params
  where s.symbol = sym and s.ts >= timestamptz '2026-10-05 00:00+05:30' and s.ts < timestamptz '2026-10-31 00:00+05:30'
), sess as (
  select day, lag(day) over (order by day) as prev_day from (select day from runs where clock between time '09:20' and time '15:11' and day <> date '2026-10-21' group by day having count(*) > 60) d
), pre_ts as (
  select ss.day, ss.prev_day, s.expiry_date, min(s.ts) as ts from sess ss cross join params join public.option_chain_snapshots s on s.symbol = sym
    and s.ts >= ss.day::timestamp at time zone 'Asia/Kolkata' and s.ts < (ss.day + time '09:15') at time zone 'Asia/Kolkata'
  where ss.prev_day is not null group by 1, 2, 3
), pts as (
  select ss.day, max(r.ts) filter (where r.clock < time '15:31') as ts1530, max(r.ts) filter (where r.clock < time '15:46') as ts_last
  from sess ss join runs r on r.day = ss.prev_day and r.clock > time '15:25' group by 1
), p as (
  select q.day, q.prev_day, q.expiry_date, dense_rank() over (partition by q.day order by q.expiry_date) as rk, s.strike, s.option_type, coalesce(s.oi, 0)::numeric as oi
  from pre_ts q cross join params join public.option_chain_snapshots s on s.symbol = sym and s.ts = q.ts and s.expiry_date = q.expiry_date
), j as (
  select p.*, t.ts1530, t.ts_last, b.oi as b1530, a.oi as a1530, z.oi as alast
  from p cross join params left join pts t on t.day = p.day
  left join public.data1_overlap_bars b on b.underlying = sym and b.asof_ts = (p.prev_day + time '15:30') at time zone 'Asia/Kolkata' and b.expiry_date = p.expiry_date and b.strike = p.strike and b.option_type = p.option_type
  left join public.option_chain_snapshots a on a.symbol = sym and a.ts = t.ts1530 and a.expiry_date = p.expiry_date and a.strike = p.strike and a.option_type = p.option_type
  left join public.option_chain_snapshots z on z.symbol = sym and z.ts = t.ts_last and z.expiry_date = p.expiry_date and z.strike = p.strike and z.option_type = p.option_type
  where p.rk <= 2
)
select day, prev_day, case rk when 1 then 'front' else 'next' end as which, option_type as side,
       round((sum(b1530) - sum(oi)) / nullif(sum(oi), 0) * 100, 3) as bars_1530, round((sum(a1530) - sum(oi)) / nullif(sum(oi), 0) * 100, 3) as stored_1530,
       round((sum(alast) - sum(oi)) / nullif(sum(oi), 0) * 100, 3) as stored_last, (max(ts1530) at time zone 'Asia/Kolkata')::time(0) as clock_1530,
       (max(ts_last) at time zone 'Asia/Kolkata')::time(0) as last_clock
from j group by day, prev_day, rk, option_type order by rk, day, option_type;
