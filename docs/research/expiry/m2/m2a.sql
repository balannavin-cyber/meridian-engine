-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m2/m2a.sql
-- M2-A: expiry days, one row per index and day. Walls under the view's sigma against a to-the-stop sigma. Read only.
WITH gm AS (
  SELECT DISTINCT ON (g.symbol, g.ts)
         g.symbol, g.ts, g.run_id, g.straddle_atm,
         (g.ts AT TIME ZONE 'Asia/Kolkata') AS ist,
         g.expiry_date - (g.ts AT TIME ZONE 'Asia/Kolkata')::date AS dte_gm
  FROM gamma_metrics g
  WHERE g.symbol IN ('NIFTY','SENSEX')
    AND g.ts >= TIMESTAMPTZ '2026-06-10 18:30:00+00'
    AND g.ts <  TIMESTAMPTZ '2026-11-30 18:30:00+00'
    AND g.expiry_date - (g.ts AT TIME ZONE 'Asia/Kolkata')::date IN (0, 1)
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::date NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01')
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= TIME '09:20'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time <  TIME '15:25'
    AND g.straddle_atm > 0
  ORDER BY g.symbol, g.ts
), runs AS (
  SELECT gm.symbol, gm.run_id, gm.ist::date AS d, gm.dte_gm,
         CASE WHEN gm.ist::time < TIME '12:00' THEN 'A'
              WHEN gm.ist::time < TIME '14:00' THEN 'B'
              WHEN gm.ist::time < TIME '15:00' THEN 'C' ELSE 'D' END AS tband,
         gm.straddle_atm / 0.798 AS sig_priced, v.atm_iv_avg,
         COALESCE(get_parameter_num('wall.band.' || gm.symbol), 1.5) AS band
  FROM gm
  JOIN LATERAL (
       SELECT vs.atm_iv_avg FROM volatility_snapshots vs
        WHERE vs.symbol = gm.symbol AND vs.ts <= gm.ts AND vs.atm_iv_avg IS NOT NULL
        ORDER BY vs.ts DESC LIMIT 1) v ON true
  WHERE gm.dte_gm = 0 OR gm.ist::time >= TIME '15:00'
), s AS (
  SELECT r.symbol, r.d, r.dte_gm, r.tband, r.run_id, r.band, r.sig_priced,
         q.strike, q.oi_call, q.oi_put, q.spot,
         q.spot * r.atm_iv_avg / 100.0 * sqrt(GREATEST(q.dte, 1) / 252.0) AS sig_view
  FROM runs r
  JOIN gex_strike_snapshots q ON q.run_id = r.run_id AND q.symbol = r.symbol
), w AS (
  SELECT symbol, d, dte_gm, tband, run_id,
         (array_agg(strike ORDER BY oi_put  DESC, strike) FILTER (WHERE oi_put  > 0 AND abs(strike - spot) <= band * sig_view))[1]   AS pw_v,
         (array_agg(strike ORDER BY oi_call DESC, strike) FILTER (WHERE oi_call > 0 AND abs(strike - spot) <= band * sig_view))[1]   AS cw_v,
         (array_agg(strike ORDER BY oi_put  DESC, strike) FILTER (WHERE oi_put  > 0 AND abs(strike - spot) <= band * sig_priced))[1] AS pw_p,
         (array_agg(strike ORDER BY oi_call DESC, strike) FILTER (WHERE oi_call > 0 AND abs(strike - spot) <= band * sig_priced))[1] AS cw_p,
         count(*) FILTER (WHERE abs(strike - spot) <= band * sig_view)   AS n_v,
         count(*) FILTER (WHERE abs(strike - spot) <= band * sig_priced) AS n_p
  FROM s
  GROUP BY symbol, d, dte_gm, tband, run_id
)
SELECT symbol, d,
       count(*)                                                              AS n_runs,
       count(*) FILTER (WHERE pw_v IS DISTINCT FROM pw_p)                    AS n_put_diff,
       count(*) FILTER (WHERE cw_v IS DISTINCT FROM cw_p)                    AS n_call_diff,
       count(*) FILTER (WHERE pw_v IS DISTINCT FROM pw_p OR cw_v IS DISTINCT FROM cw_p) AS n_any_diff,
       count(*) FILTER (WHERE pw_p IS NULL OR cw_p IS NULL)                  AS n_priced_undef,
       count(*) FILTER (WHERE pw_v IS NULL OR cw_v IS NULL)                  AS n_view_undef,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY n_v)                      AS med_strikes_view,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY n_p)                      AS med_strikes_priced
FROM w
WHERE dte_gm = 0
GROUP BY symbol, d
ORDER BY symbol, d;
