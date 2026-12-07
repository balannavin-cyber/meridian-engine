-- pk: lane=engine; git=meridian-engine:sql/2026-12-07_s110_spot_fill_sensex.sql
-- S110 (engine). Backfill step 1, approved by the operator 2026-12-07 17:08 IST.
-- Fills spot on the ten SENSEX chain runs of 2026-12-07 stored with spot 0.0 (15:05, 15:15, 15:20, 15:25,
-- 15:30 IST; expiries 2026-12-10 and 2026-12-17; 5 x 520 + 5 x 498 = 5,090 legs). Value: the close of the
-- hist_spot_bars_1m SENSEX bar for the minute before the run. Rule checked before use on the four clean runs
-- around the gap (14:50, 14:55, 15:00, 15:10: chain spot equal to that close on all four, read 17:12 IST).
-- Expected values, read 17:12 IST: 15:05 84132.30, 15:15 84192.80, 15:20 84195.99, 15:25 84245.74, 15:30 84264.89.
-- Apply as postgres in the SQL editor. ONE DO block: refuses unless exactly 5,090 legs in 10 runs hold spot 0,
-- writes, then raises (rolling back) unless 5,090 rows changed and every run carries its expected value.
-- The old value (0.0) and the source are recorded in contamination row SENSEX-CHAIN-SPOT-ZERO-2026-12-07.

-- 1.
DO $sf$
DECLARE n int; m int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'spot fill: apply as postgres, not %', current_user; END IF;
  SELECT count(*), count(DISTINCT run_id) INTO n, m FROM public.option_chain_snapshots
   WHERE symbol = 'SENSEX' AND ts >= '2026-12-07 15:05+05:30' AND ts < '2026-12-07 15:31+05:30' AND spot = 0;
  IF n <> 5090 OR m <> 10 THEN RAISE EXCEPTION 'spot fill: expected 5090 legs in 10 runs with spot 0, found % in %; nothing done', n, m; END IF;

  UPDATE public.option_chain_snapshots o
     SET spot = b.close
    FROM public.hist_spot_bars_1m b
   WHERE o.symbol = 'SENSEX' AND o.ts >= '2026-12-07 15:05+05:30' AND o.ts < '2026-12-07 15:31+05:30' AND o.spot = 0
     AND b.instrument_id::text = '73a1390a-30c9-46d6-9d3f-5f03c3f5ad71'
     AND b.bar_ts = date_trunc('minute', o.ts) - interval '1 minute'
     AND b.close > 0;
  GET DIAGNOSTICS n = ROW_COUNT;
  IF n <> 5090 THEN RAISE EXCEPTION 'spot fill: % rows changed, expected 5090 (rolled back)', n; END IF;

  SELECT count(*) INTO n
    FROM public.option_chain_snapshots o
    JOIN (VALUES ('15:05', 84132.30::numeric), ('15:15', 84192.80), ('15:20', 84195.99), ('15:25', 84245.74), ('15:30', 84264.89)) e(t, v)
      ON to_char(o.ts AT TIME ZONE 'Asia/Kolkata', 'HH24:MI') = e.t
   WHERE o.symbol = 'SENSEX' AND o.ts >= '2026-12-07 15:05+05:30' AND o.ts < '2026-12-07 15:31+05:30'
     AND o.spot = e.v;
  IF n <> 5090 THEN RAISE EXCEPTION 'spot fill: % legs carry their expected value, expected 5090 (rolled back)', n; END IF;
END $sf$;

-- 2. Read-back. Expected: 15:05 84132.30, 15:10 84217.86 (untouched), 15:15 84192.80, 15:20 84195.99,
--    15:25 84245.74, 15:30 84264.89; two runs per time; no row with spot 0.
SELECT to_char(ts AT TIME ZONE 'Asia/Kolkata','HH24:MI') AS run_ist, count(DISTINCT run_id) AS runs, count(*) AS legs,
       min(spot) AS min_spot, max(spot) AS max_spot, count(*) FILTER (WHERE spot = 0) AS zero_legs
  FROM public.option_chain_snapshots
 WHERE symbol = 'SENSEX' AND ts >= '2026-12-07 15:05+05:30' AND ts < '2026-12-07 15:31+05:30'
 GROUP BY 1 ORDER BY 1;
