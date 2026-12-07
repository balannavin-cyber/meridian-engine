-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/m1a.sql
-- M1-A (expiry days): one row per index and expiry day; median R per band. Read only.
WITH gm AS (
  SELECT DISTINCT ON (g.symbol, g.ts)
         g.symbol, g.ts, g.spot, g.straddle_atm, (g.ts AT TIME ZONE 'Asia/Kolkata') AS ist
  FROM gamma_metrics g
  WHERE g.symbol IN ('NIFTY','SENSEX')
    AND g.ts >= TIMESTAMPTZ '2026-03-07 18:30:00+00'
    AND g.ts <  TIMESTAMPTZ '2026-11-30 18:30:00+00'
    AND g.expiry_date = (g.ts AT TIME ZONE 'Asia/Kolkata')::date
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::date NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01')
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= TIME '09:20'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time <  TIME '15:25'
  ORDER BY g.symbol, g.ts
), j AS (
  SELECT gm.symbol, gm.ist::date AS d,
         CASE WHEN gm.ist::time < TIME '12:00' THEN 'A'
              WHEN gm.ist::time < TIME '14:00' THEN 'B'
              WHEN gm.ist::time < TIME '15:00' THEN 'C' ELSE 'D' END AS band,
         (gm.spot * v.atm_iv_avg / 100.0 * sqrt(1.0 / 252.0))
           / NULLIF(gm.straddle_atm / 0.798, 0) AS r,
         EXTRACT(epoch FROM gm.ts - v.ts) / 60.0 AS iv_age_min
  FROM gm
  LEFT JOIN LATERAL (
       SELECT vs.ts, vs.atm_iv_avg FROM volatility_snapshots vs
        WHERE vs.symbol = gm.symbol AND vs.ts <= gm.ts AND vs.atm_iv_avg IS NOT NULL
        ORDER BY vs.ts DESC LIMIT 1) v ON true
  WHERE gm.straddle_atm > 0 AND gm.spot > 0
)
SELECT symbol, d,
       count(r) FILTER (WHERE band = 'A') AS n_a,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'A'))::numeric, 3) AS r_a,
       count(r) FILTER (WHERE band = 'B') AS n_b,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'B'))::numeric, 3) AS r_b,
       count(r) FILTER (WHERE band = 'C') AS n_c,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'C'))::numeric, 3) AS r_c,
       count(r) FILTER (WHERE band = 'D') AS n_d,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'D'))::numeric, 3) AS r_d,
       count(*) FILTER (WHERE r IS NULL) AS n_no_iv,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY iv_age_min))::numeric, 1) AS med_iv_age_min
FROM j
GROUP BY symbol, d
ORDER BY symbol, d;
