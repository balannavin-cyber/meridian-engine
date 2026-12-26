-- MR-DATA, third DIAGNOSIS of gate G3's net difference: which forward is right, ours or the vendor's? READ ONLY. Supabase SQL editor.
-- From 22 to 27 Oct 2026 the front option and the October future expire on the same day, 27 Oct, so the future's price IS the forward.
-- fut_less_spot: median over the day's stored runs, 09:20 to 15:10, of the last finished 1-minute close of the future less the run's stored spot.
-- Written down before it was run, from data1_g3_forward.py (medians, points):
--   parity (ours)     22 Oct 27.2   23 Oct 55.9   26 Oct 55.4   27 Oct 0.8
--   vendor at 10 %    22 Oct 31.9   23 Oct 25.5   26 Oct  7.1   27 Oct 0.9
-- 23 and 26 October tell them apart; 22 and 27 October do not.
with r as (
  select (ts at time zone 'Asia/Kolkata')::date as day, spot, date_bin('5 minutes', ts, timestamptz '2026-10-01 00:00+05:30') as mark, ts
  from public.gex_run_v2
  where symbol = 'NIFTY' and expiry_date = date '2026-10-27' and ts >= timestamptz '2026-10-22 09:15+05:30' and ts < timestamptz '2026-10-27 15:15+05:30'
), k as (
  select * from r where ts - mark < interval '60 seconds' and (mark at time zone 'Asia/Kolkata')::time between time '09:20' and time '15:10'
)
select k.day, count(*) as runs, count(f.close) as with_future,
       round(percentile_cont(0.5) within group (order by f.close - k.spot)::numeric, 1) as fut_less_spot,
       round(percentile_cont(0.1) within group (order by f.close - k.spot)::numeric, 1) as low_10,
       round(percentile_cont(0.9) within group (order by f.close - k.spot)::numeric, 1) as high_90
from k left join public.fyers_futures_bars_1m f
  on f.underlying = 'NIFTY' and f.expiry_date = date '2026-10-27' and f.ts = k.mark - interval '1 minute'
group by 1 order by 1;
