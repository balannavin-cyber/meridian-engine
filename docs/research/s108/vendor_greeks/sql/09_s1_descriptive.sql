-- Vendor-greeks study, statement 9 of 9. Pre-registration: engine_prereg_vendor_greeks_FROZEN_2026-11-27.md
-- (sha256 1419b1e52ae149c02bf6c7da2433806e0414adafac257900b60294f6737c0de5). Read-only. Run once, outside 08:30-15:40 IST.
-- Stratum S1 (dte 0 after 15:30 IST), descriptive only, whole window; specs P3 and P4 only.
WITH runs AS (
  SELECT DISTINCT g.run_id, g.symbol, g.ts
  FROM public.gamma_metrics g
  WHERE g.ts >= '2026-09-01 00:00+05:30' AND g.ts < '2026-11-27 00:00+05:30'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= '15:30'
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
), strikes AS (
  SELECT run_id, symbol, ts, expiry_date, k, max(s) AS s,
         max(gam) FILTER (WHERE cp = 'CE') AS gc, max(gam) FILTER (WHERE cp = 'PE') AS gp,
         max(iv) FILTER (WHERE cp = 'CE') AS ivc, max(iv) FILTER (WHERE cp = 'PE') AS ivp,
         max(mid) FILTER (WHERE cp = 'CE') AS midc, max(mid) FILTER (WHERE cp = 'PE') AS midp,
         max(bid) FILTER (WHERE cp = 'CE') AS bidc, max(bid) FILTER (WHERE cp = 'PE') AS bidp,
         max(ltp) FILTER (WHERE cp = 'CE') AS ltpc, max(ltp) FILTER (WHERE cp = 'PE') AS ltpp,
         max(vega) FILTER (WHERE cp = 'CE') AS vegac, max(vega) FILTER (WHERE cp = 'PE') AS vegap,
         count(*) FILTER (WHERE cp = 'CE') AS has_c, count(*) FILTER (WHERE cp = 'PE') AS has_p
  FROM legs GROUP BY run_id, symbol, ts, expiry_date, k
), runexp AS (
  SELECT run_id, symbol, ts, (ts AT TIME ZONE 'Asia/Kolkata')::date AS d, expiry_date,
         (expiry_date - (ts AT TIME ZONE 'Asia/Kolkata')::date) AS dte,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY k + midc - midp)
           FILTER (WHERE abs(k / s - 1) <= 0.004 AND midc IS NOT NULL AND midp IS NOT NULL AND has_c > 0 AND has_p > 0) AS f_par,
         array_agg(k ORDER BY k) AS a_k, array_agg(s ORDER BY k) AS a_s, array_agg(gc ORDER BY k) AS a_gc, array_agg(gp ORDER BY k) AS a_gp,
         array_agg(ivc ORDER BY k) AS a_ivc, array_agg(ivp ORDER BY k) AS a_ivp, array_agg(bidc ORDER BY k) AS a_bidc, array_agg(bidp ORDER BY k) AS a_bidp,
         array_agg(ltpc ORDER BY k) AS a_ltpc, array_agg(ltpp ORDER BY k) AS a_ltpp, array_agg(vegac ORDER BY k) AS a_vegac, array_agg(vegap ORDER BY k) AS a_vegap
  FROM strikes GROUP BY run_id, symbol, ts, expiry_date
), st AS (
  SELECT re.run_id, re.symbol, re.ts, re.d, re.expiry_date, re.dte, re.f_par, u.*
  FROM runexp re
  CROSS JOIN LATERAL unnest(re.a_k, re.a_s, re.a_gc, re.a_gp, re.a_ivc, re.a_ivp, re.a_bidc, re.a_bidp, re.a_ltpc, re.a_ltpp, re.a_vegac, re.a_vegap)
       AS u(k, s, gc, gp, ivc, ivp, bidc, bidp, ltpc, ltpp, vegac, vegap)
),
spec AS (
  SELECT * FROM (VALUES ('P3', '24:00', true), ('P4', '24:00', false)) v(sid, tconv, use_parity)
), stt AS (
  SELECT x.*, sp.sid,
         CASE WHEN sp.use_parity THEN x.f_par ELSE x.s END AS fw,
         extract(epoch FROM (CASE WHEN sp.tconv = '15:30' THEN (x.expiry_date + time '15:30') ELSE (x.expiry_date + 1)::timestamp END AT TIME ZONE 'Asia/Kolkata') - x.ts) / 86400.0 / 365.0 AS t
  FROM st x CROSS JOIN spec sp
), sg AS (
  SELECT y.*,
         (CASE WHEN (y.t) > 0 AND (y.ivc / 100) > 0 AND (y.fw) > 0 THEN exp(greatest(-700.0, -power(((ln((y.fw) / (y.k)) + power(y.ivc / 100, 2) * (y.t) / 2) / ((y.ivc / 100) * sqrt(y.t))), 2) / 2)) / sqrt(2 * pi()) / ((y.s) * (y.ivc / 100) * sqrt(y.t)) END) AS rc,
         (CASE WHEN (y.t) > 0 AND (y.ivp / 100) > 0 AND (y.fw) > 0 THEN exp(greatest(-700.0, -power(((ln((y.fw) / (y.k)) + power(y.ivp / 100, 2) * (y.t) / 2) / ((y.ivp / 100) * sqrt(y.t))), 2) / 2)) / sqrt(2 * pi()) / ((y.s) * (y.ivp / 100) * sqrt(y.t)) END) AS rp,
         (CASE WHEN (y.t) > 0 AND (1.5 * y.ivc / 100) > 0 AND (y.fw) > 0 THEN exp(greatest(-700.0, -power(((ln((y.fw) / (y.k)) + power(1.5 * y.ivc / 100, 2) * (y.t) / 2) / ((1.5 * y.ivc / 100) * sqrt(y.t))), 2) / 2)) / sqrt(2 * pi()) / ((y.s) * (1.5 * y.ivc / 100) * sqrt(y.t)) END) AS kc,
         (CASE WHEN (y.t) > 0 AND (1.5 * y.ivp / 100) > 0 AND (y.fw) > 0 THEN exp(greatest(-700.0, -power(((ln((y.fw) / (y.k)) + power(1.5 * y.ivp / 100, 2) * (y.t) / 2) / ((1.5 * y.ivp / 100) * sqrt(y.t))), 2) / 2)) / sqrt(2 * pi()) / ((y.s) * (1.5 * y.ivp / 100) * sqrt(y.t)) END) AS kp,
         (CASE WHEN (y.t) > 0 AND ((y.ivc + y.ivp) / 200) > 0 AND (y.fw) > 0 THEN exp(greatest(-700.0, -power(((ln((y.fw) / (y.k)) + power((y.ivc + y.ivp) / 200, 2) * (y.t) / 2) / (((y.ivc + y.ivp) / 200) * sqrt(y.t))), 2) / 2)) / sqrt(2 * pi()) / ((y.s) * ((y.ivc + y.ivp) / 200) * sqrt(y.t)) END) AS rm
  FROM stt y
), leg_g AS (
  SELECT z.symbol, z.d, z.sid, z.dte, z.k, z.s, z.run_id, v.cp, v.gam, v.iv, v.bid, v.ltp, v.g_ref, v.g_ctl
  FROM sg z CROSS JOIN LATERAL (VALUES ('CE', z.gc, z.ivc, z.bidc, z.ltpc, z.rc, z.kc), ('PE', z.gp, z.ivp, z.bidp, z.ltpp, z.rp, z.kp))
       AS v(cp, gam, iv, bid, ltp, g_ref, g_ctl)
  WHERE v.gam IS NOT NULL
),
pairs AS (
  SELECT symbol, sid, run_id, k, gc, gp, rc, rp FROM sg
  WHERE dte = 0 AND abs(k / s - 1) <= 0.05 AND gc > 0 AND gp > 0 AND ivc > 0 AND ivp > 0
)
SELECT jsonb_build_object(
  'statement', 'S1 descriptive (dte 0 at or after 15:30 IST; no verdict)',
  'by_symbol', (SELECT jsonb_agg(x ORDER BY x->>'symbol') FROM (
     SELECT jsonb_build_object('symbol', symbol, 'n_runs', count(DISTINCT run_id), 'n_strikes', count(*),
       'ratio_call_over_put_p10', percentile_cont(0.1) WITHIN GROUP (ORDER BY gc / gp),
       'ratio_p25', percentile_cont(0.25) WITHIN GROUP (ORDER BY gc / gp),
       'ratio_p50', percentile_cont(0.5) WITHIN GROUP (ORDER BY gc / gp),
       'ratio_p75', percentile_cont(0.75) WITHIN GROUP (ORDER BY gc / gp),
       'ratio_p90', percentile_cont(0.9) WITHIN GROUP (ORDER BY gc / gp)) AS x
     FROM pairs WHERE sid = 'P3' GROUP BY symbol) q),
  'e_medians', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'n', count_n, 'med_e_call', round(mc::numeric, 4), 'med_e_put', round(mp::numeric, 4)) ORDER BY symbol, sid) FROM (
     SELECT symbol, sid, count(*) AS count_n,
            percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(ln(gc / rc))) AS mc,
            percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(ln(gp / rp))) AS mp
     FROM pairs WHERE gc >= 2e-4 AND gp >= 2e-4 AND rc > 0 AND rp > 0 GROUP BY symbol, sid) e)
) AS result;
