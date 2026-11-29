-- Vendor-greeks study, statement 2 of 9. Pre-registration: engine_prereg_vendor_greeks_FROZEN_2026-11-27.md
-- (sha256 1419b1e52ae149c02bf6c7da2433806e0414adafac257900b60294f6737c0de5). Read-only. Run once, outside 08:30-15:40 IST.
-- Step 0b: coverage per day and symbol, and the vega unit check. Counts and one ratio; no outcome.
WITH runs AS (
  SELECT DISTINCT g.run_id, g.symbol, g.ts
  FROM public.gamma_metrics g
  WHERE g.ts >= '2026-09-01 00:00+05:30' AND g.ts < '2026-11-27 00:00+05:30'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= '09:15' AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time < '15:30'
    AND extract(minute FROM (g.ts AT TIME ZONE 'Asia/Kolkata'))::int % 15 < 5
),
legs AS (
  SELECT DISTINCT ON (o.run_id, o.expiry_date, o.strike, o.option_type)
         o.run_id, r.symbol, r.ts, o.expiry_date, o.strike::float8 AS k, o.option_type AS cp,
         o.spot::float8 AS s, o.iv::float8 AS iv, o.gamma::float8 AS gam, o.vega::float8 AS vega,
         o.bid::float8 AS bid, o.ltp::float8 AS ltp,
         CASE WHEN o.bid > 0 AND o.ask >= o.bid THEN (o.bid + o.ask)::float8 / 2 WHEN o.ltp > 0 THEN o.ltp::float8 END AS mid
  FROM public.option_chain_snapshots o
  JOIN runs r ON r.run_id = o.run_id AND r.symbol = o.symbol
  WHERE o.strike > 0 AND o.spot > 0 AND o.option_type IN ('CE', 'PE')
  ORDER BY o.run_id, o.expiry_date, o.strike, o.option_type, o.gamma DESC NULLS LAST
),
cov AS (
  SELECT symbol, (ts AT TIME ZONE 'Asia/Kolkata')::date AS d, count(DISTINCT run_id) AS runs, count(*) AS legs,
         count(*) FILTER (WHERE gam > 0) AS n_gamma, count(*) FILTER (WHERE iv > 0) AS n_iv, count(*) FILTER (WHERE vega > 0) AS n_vega,
         count(*) FILTER (WHERE gam >= 2e-4) AS n_gamma_ge_floor
  FROM legs GROUP BY symbol, (ts AT TIME ZONE 'Asia/Kolkata')::date
), vu AS (
  SELECT symbol, count(*) AS n,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY vega / (s * 0.3989422804 * sqrt(t) / 100)) AS med_ratio
  FROM (SELECT l.*, extract(epoch FROM ((l.expiry_date + time '15:30') AT TIME ZONE 'Asia/Kolkata') - l.ts) / 86400.0 / 365.0 AS t FROM legs l
        WHERE (l.expiry_date - (l.ts AT TIME ZONE 'Asia/Kolkata')::date) >= 3 AND l.vega > 0 AND abs(l.k / l.s - 1) <= 0.0025) z
  WHERE t > 0 GROUP BY symbol
)
SELECT jsonb_build_object('statement', 'Step 0b coverage', 'from', '2026-09-01', 'to', '2026-11-27',
  'coverage', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'd', d, 'runs', runs, 'legs', legs, 'n_gamma', n_gamma, 'n_iv', n_iv, 'n_vega', n_vega, 'n_gamma_ge_floor', n_gamma_ge_floor) ORDER BY symbol, d) FROM cov),
  'vega_unit', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'n', n, 'median_vega_over_bs_per_point', round(med_ratio::numeric, 4))) FROM vu)
) AS result;
