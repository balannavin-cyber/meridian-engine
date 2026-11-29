WITH runs AS (
  SELECT DISTINCT g.run_id, g.symbol, g.ts
  FROM public.gamma_metrics g
  WHERE g.ts >= '{FROM} 00:00+05:30' AND g.ts < '{TO} 00:00+05:30'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= '09:15' AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time < '15:30'
    AND extract(minute FROM (g.ts AT TIME ZONE 'Asia/Kolkata'))::int % 15 < 5
), legs AS (
  SELECT DISTINCT ON (o.run_id, o.expiry_date, o.strike, o.option_type)
         o.run_id, r.symbol, r.ts, o.expiry_date, o.strike::float8 AS k, o.option_type AS cp,
         o.spot::float8 AS s, o.iv::float8 AS iv, o.gamma::float8 AS gam, o.bid::float8 AS bid, o.ask::float8 AS ask, o.ltp::float8 AS ltp,
         (o.expiry_date - (r.ts AT TIME ZONE 'Asia/Kolkata')::date) AS dte,
         CASE WHEN o.bid > 0 AND o.ask >= o.bid THEN (o.bid + o.ask)::float8 / 2 WHEN o.ltp > 0 THEN o.ltp::float8 END AS mid
  FROM public.option_chain_snapshots o
  JOIN runs r ON r.run_id = o.run_id AND r.symbol = o.symbol
  WHERE o.strike > 0 AND o.spot > 0 AND o.option_type IN ('CE', 'PE')
  ORDER BY o.run_id, o.expiry_date, o.strike, o.option_type, o.gamma DESC NULLS LAST
), fwd AS (
  SELECT c.run_id, c.expiry_date, percentile_cont(0.5) WITHIN GROUP (ORDER BY c.k + c.mid - p.mid) AS f
  FROM legs c JOIN legs p ON p.run_id = c.run_id AND p.expiry_date = c.expiry_date AND p.k = c.k AND p.cp = 'PE'
  WHERE c.cp = 'CE' AND abs(c.k / c.s - 1) <= 0.004 AND c.mid IS NOT NULL AND p.mid IS NOT NULL
  GROUP BY c.run_id, c.expiry_date
), spec AS (
  SELECT * FROM (VALUES ('P1', '15:30', true), ('P2', '15:30', false), ('P3', '24:00', true), ('P4', '24:00', false)) v(sid, tconv, use_parity)
), leg_t AS (
  SELECT l.*, f.f AS f_par, sp.sid, sp.use_parity,
         extract(epoch FROM (CASE WHEN sp.tconv = '15:30' THEN (l.expiry_date + time '15:30') ELSE (l.expiry_date + 1)::timestamp END AT TIME ZONE 'Asia/Kolkata') - l.ts) / 86400.0 / 365.0 AS t
  FROM legs l LEFT JOIN fwd f ON f.run_id = l.run_id AND f.expiry_date = l.expiry_date CROSS JOIN spec sp
), leg_g AS (
  SELECT x.*,
         CASE WHEN x.t > 0 AND x.iv > 0 AND x.fw > 0 THEN exp(-power((ln(x.fw / x.k) + power(x.iv / 100, 2) * x.t / 2) / ((x.iv / 100) * sqrt(x.t)), 2) / 2) / sqrt(2 * pi()) / (x.s * (x.iv / 100) * sqrt(x.t)) END AS g_ref,
         CASE WHEN x.t > 0 AND x.iv > 0 AND x.fw > 0 THEN exp(-power((ln(x.fw / x.k) + power(1.5 * x.iv / 100, 2) * x.t / 2) / ((1.5 * x.iv / 100) * sqrt(x.t)), 2) / 2) / sqrt(2 * pi()) / (x.s * (1.5 * x.iv / 100) * sqrt(x.t)) END AS g_ctl
  FROM (SELECT lt.*, CASE WHEN lt.use_parity THEN lt.f_par ELSE lt.s END AS fw FROM leg_t lt) x
)
