-- Vendor-greeks study, statement 4 of 9. Pre-registration: engine_prereg_vendor_greeks_FROZEN_2026-11-27.md
-- (sha256 1419b1e52ae149c02bf6c7da2433806e0414adafac257900b60294f6737c0de5). Read-only. Run once, outside 08:30-15:40 IST.
-- Question (a), gate G1 and control G2, IST dates 2026-10-01 to 2026-11-01 (to exclusive).
WITH runs AS (
  SELECT DISTINCT g.run_id, g.symbol, g.ts
  FROM public.gamma_metrics g
  WHERE g.ts >= '2026-10-01 00:00+05:30' AND g.ts < '2026-11-01 00:00+05:30'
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
  SELECT * FROM (VALUES ('P1', '15:30', true), ('P2', '15:30', false), ('P3', '24:00', true), ('P4', '24:00', false)) v(sid, tconv, use_parity)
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
  SELECT symbol, d, sid, dte, k, s, f_par, gc, gp, ivc, ivp, rc, rp, kc, kp, rm
  FROM sg
  WHERE abs(k / s - 1) <= 0.05 AND ivc > 0 AND ivp > 0 AND gc > 0 AND gp > 0
), g1 AS (
  SELECT symbol, sid, leg,
         count(*) AS n,
         count(*) FILTER (WHERE abs(ln(gam / gref)) <= 0.10) AS n_le,
         count(*) FILTER (WHERE abs(ln(gam / gctl)) <= 0.10) AS n_le_ctl,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(ln(gam / gref))) AS med,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(ln(gam / gctl))) AS med_ctl
  FROM (SELECT symbol, sid, 'CE' AS leg, gc AS gam, rc AS gref, kc AS gctl FROM pairs
          WHERE gc >= 2e-4 AND gp >= 2e-4 AND greatest(gc, gp) / least(gc, gp) <= 1.25 AND dte >= 1 AND rc > 0 AND kc > 0
        UNION ALL
        SELECT symbol, sid, 'PE', gp, rp, kp FROM pairs
          WHERE gc >= 2e-4 AND gp >= 2e-4 AND greatest(gc, gp) / least(gc, gp) <= 1.25 AND dte >= 1 AND rp > 0 AND kp > 0) z
  GROUP BY symbol, sid, leg
), units AS (
  SELECT symbol, d, sid,
         CASE WHEN dte = 0 THEN 'S2' WHEN dte <= 2 THEN 'S3' ELSE 'S4' END AS stratum,
         CASE WHEN k < f_par THEN 'below' ELSE 'above' END AS side,
         abs(ln(gc / rc)) AS ec, abs(ln(gp / rp)) AS ep,
         abs(ln(gc / rm)) AS ec2, abs(ln(gp / rm)) AS ep2
  FROM pairs
  WHERE gc >= 2e-4 AND gp >= 2e-4 AND greatest(gc, gp) / least(gc, gp) > 2 AND f_par IS NOT NULL AND rc > 0 AND rp > 0 AND rm > 0 AND dte >= 0
), cells AS (
  SELECT symbol, sid, stratum, side, d,
         count(*) FILTER (WHERE ec < ep AND ep - ec >= 0.01) AS cn,
         count(*) FILTER (WHERE ep < ec AND ec - ep >= 0.01) AS pn,
         count(*) FILTER (WHERE abs(ec - ep) < 0.01) AS tie,
         count(*) FILTER (WHERE ec2 < ep2 AND ep2 - ec2 >= 0.01) AS cn2,
         count(*) FILTER (WHERE ep2 < ec2 AND ec2 - ep2 >= 0.01) AS pn2
  FROM units GROUP BY symbol, sid, stratum, side, d
), excl AS (
  SELECT symbol, sid,
         count(*) FILTER (WHERE greatest(gc, gp) / least(gc, gp) > 2 AND NOT (gc >= 2e-4 AND gp >= 2e-4)) AS n_disagree_below_floor,
         count(*) FILTER (WHERE greatest(gc, gp) / least(gc, gp) > 2 AND gc >= 2e-4 AND gp >= 2e-4 AND f_par IS NULL) AS n_unit_no_forward
  FROM pairs GROUP BY symbol, sid
)
SELECT jsonb_build_object(
  'statement', 'A', 'from', '2026-10-01', 'to', '2026-11-01',
  'runs', (SELECT count(*) FROM runs),
  'run_expiries_no_forward', (SELECT count(*) FROM runexp WHERE f_par IS NULL),
  'g1', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'leg', leg, 'n', n, 'n_le', n_le, 'n_le_ctl', n_le_ctl, 'med', round(med::numeric, 4), 'med_ctl', round(med_ctl::numeric, 4)) ORDER BY symbol, sid, leg) FROM g1),
  'cells', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'stratum', stratum, 'side', side, 'd', d, 'cn', cn, 'pn', pn, 'tie', tie, 'cn2', cn2, 'pn2', pn2) ORDER BY symbol, sid, stratum, side, d) FROM cells),
  'excl', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'n_disagree_below_floor', n_disagree_below_floor, 'n_unit_no_forward', n_unit_no_forward)) FROM excl)
) AS result;
