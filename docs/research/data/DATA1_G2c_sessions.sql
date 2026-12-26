-- MR-DATA gate G2c, condition (c) of the engine's ruling of 26 Dec 2026: the sessions and expiry days, listed before the pull.
-- READ ONLY. NIFTY, 30 Oct to 13 Nov 2026: free days. Counts, times and expiry dates only; no open interest and no price is shown.
with s as (
  select ts, (ts at time zone 'Asia/Kolkata')::date as day, (ts at time zone 'Asia/Kolkata')::time as clock, expiry_date, oi, iv
  from public.option_chain_snapshots
  where symbol = 'NIFTY' and ts >= timestamptz '2026-10-30 00:00+05:30' and ts < timestamptz '2026-11-14 00:00+05:30'
), h as (
  select (ts at time zone 'Asia/Kolkata')::date as day, count(*) as n from public.gex_cycle_history
  where symbol = 'NIFTY' and ts >= timestamptz '2026-10-30 00:00+05:30' and ts < timestamptz '2026-11-14 00:00+05:30' group by 1
)
select s.day, to_char(s.day, 'Dy') as weekday, min(s.clock)::time(0) as first_run, max(s.clock)::time(0) as last_run,
       count(distinct s.ts) filter (where s.clock between time '09:20' and time '15:11') as runs_0920_1510,
       count(distinct s.ts) filter (where s.clock between time '15:35' and time '15:46') as runs_after_1535,
       string_agg(distinct s.expiry_date::text, ', ') as expiries, bool_or(s.expiry_date = s.day) as expiry_day,
       count(*) filter (where s.oi is null) as rows_without_oi, round(100.0 * count(s.iv) / count(*), 1) as rows_with_iv_pct,
       coalesce(max(h.n), 0) as stored_wall_rows
from s left join h using (day) group by s.day order by s.day;
