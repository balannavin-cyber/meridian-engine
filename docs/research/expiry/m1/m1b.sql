-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/m1b.sql
-- M1-B (control, dte 1, 15:00-15:24 IST): one row per index and day. Read only.
WITH gm AS (
  SELECT DISTINCT ON (g.symbol, g.ts)
         g.symbol, g.ts, g.spot, g.straddle_atm, (g.ts AT TIME ZONE 'Asia/Kolkata') AS ist
  FROM gamma_metrics g
  WHERE g.symbol IN ('NIFTY','SENSEX')
    AND g.ts >= TIMESTAMPTZ '2026-03-07 18:30:00+00'
    AND g.ts <  TIMESTAMPTZ '2026-11-30 18:30:00+00'
    AND g.expiry_date - (g.ts AT TIME ZONE 'Asia/Kolkata')::date = 1
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::date NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01')
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= TIME '15:00'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time <  TIME '15:25'
  ORDER BY g.symbol, g.ts
), j AS (
  SELECT gm.symbol, gm.ist::date AS d,
         (gm.spot * v.atm_iv_avg / 100.0 * sqrt(1.0 / 252.0))
           / NULLIF(gm.straddle_atm / 0.798, 0) AS r
  FROM gm
  LEFT JOIN LATERAL (
       SELECT vs.ts, vs.atm_iv_avg FROM volatility_snapshots vs
        WHERE vs.symbol = gm.symbol AND vs.ts <= gm.ts AND vs.atm_iv_avg IS NOT NULL
        ORDER BY vs.ts DESC LIMIT 1) v ON true
  WHERE gm.straddle_atm > 0 AND gm.spot > 0
)
SELECT symbol, d,
       count(r) AS n_runs,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r))::numeric, 3) AS r_control,
       count(*) FILTER (WHERE r IS NULL) AS n_no_iv
FROM j
GROUP BY symbol, d
ORDER BY symbol, d;
