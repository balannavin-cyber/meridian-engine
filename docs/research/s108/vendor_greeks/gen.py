"""Generates the nine SQL statements of the vendor-greeks study (frozen pre-registration
engine_prereg_vendor_greeks_FROZEN_2026-11-27.md, sha256 1419b1e5...). Read-only SQL; each returns one row."""
import sys, pathlib
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "sql")
OUT.mkdir(exist_ok=True)
WIN_FROM, WIN_TO = "2026-09-01", "2026-11-27"          # IST dates; TO exclusive (window ends 2026-11-26)
MONTHS = [("2026-09-01", "2026-10-01"), ("2026-10-01", "2026-11-01"), ("2026-11-01", "2026-11-27")]

def bs(F, K, S, SIG, T):
    d1 = f"((ln(({F}) / ({K})) + power({SIG}, 2) * ({T}) / 2) / (({SIG}) * sqrt({T})))"
    return (f"(CASE WHEN ({T}) > 0 AND ({SIG}) > 0 AND ({F}) > 0 THEN "
            f"exp(greatest(-700.0, -power({d1}, 2) / 2)) / sqrt(2 * pi()) / (({S}) * ({SIG}) * sqrt({T})) END)")

def runs_cte(frm, to, post_close=False):
    tcond = ("(g.ts AT TIME ZONE 'Asia/Kolkata')::time >= '15:30'" if post_close else
             "(g.ts AT TIME ZONE 'Asia/Kolkata')::time >= '09:15' AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time < '15:30'\n"
             "    AND extract(minute FROM (g.ts AT TIME ZONE 'Asia/Kolkata'))::int % 15 < 5")
    return f"""runs AS (
  SELECT DISTINCT g.run_id, g.symbol, g.ts
  FROM public.gamma_metrics g
  WHERE g.ts >= '{frm} 00:00+05:30' AND g.ts < '{to} 00:00+05:30'
    AND {tcond}
)"""

LEGS = """legs AS (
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
)"""

def leg_g(specs):
    vals = ", ".join({"P1": "('P1', '15:30', true)", "P2": "('P2', '15:30', false)",
                      "P3": "('P3', '24:00', true)", "P4": "('P4', '24:00', false)"}[s] for s in specs)
    return f"""spec AS (
  SELECT * FROM (VALUES {vals}) v(sid, tconv, use_parity)
), stt AS (
  SELECT x.*, sp.sid,
         CASE WHEN sp.use_parity THEN x.f_par ELSE x.s END AS fw,
         extract(epoch FROM (CASE WHEN sp.tconv = '15:30' THEN (x.expiry_date + time '15:30') ELSE (x.expiry_date + 1)::timestamp END AT TIME ZONE 'Asia/Kolkata') - x.ts) / 86400.0 / 365.0 AS t
  FROM st x CROSS JOIN spec sp
), sg AS (
  SELECT y.*,
         {bs('y.fw', 'y.k', 'y.s', 'y.ivc / 100', 'y.t')} AS rc,
         {bs('y.fw', 'y.k', 'y.s', 'y.ivp / 100', 'y.t')} AS rp,
         {bs('y.fw', 'y.k', 'y.s', '1.5 * y.ivc / 100', 'y.t')} AS kc,
         {bs('y.fw', 'y.k', 'y.s', '1.5 * y.ivp / 100', 'y.t')} AS kp,
         {bs('y.fw', 'y.k', 'y.s', '(y.ivc + y.ivp) / 200', 'y.t')} AS rm
  FROM stt y
), leg_g AS (
  SELECT z.symbol, z.d, z.sid, z.dte, z.k, z.s, z.run_id, v.cp, v.gam, v.iv, v.bid, v.ltp, v.g_ref, v.g_ctl
  FROM sg z CROSS JOIN LATERAL (VALUES ('CE', z.gc, z.ivc, z.bidc, z.ltpc, z.rc, z.kc), ('PE', z.gp, z.ivp, z.bidp, z.ltpp, z.rp, z.kp))
       AS v(cp, gam, iv, bid, ltp, g_ref, g_ctl)
  WHERE v.gam IS NOT NULL
)"""

HDR = ("-- Vendor-greeks study, statement {n} of 9. Pre-registration: engine_prereg_vendor_greeks_FROZEN_2026-11-27.md\n"
       "-- (sha256 1419b1e52ae149c02bf6c7da2433806e0414adafac257900b60294f6737c0de5). Read-only. Run once, outside 08:30-15:40 IST.\n"
       "-- {what}\n")

def stmt_a(frm, to, n):
    pc = """pairs AS (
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
)"""
    sel = """SELECT jsonb_build_object(
  'statement', 'A', 'from', '""" + frm + """', 'to', '""" + to + """',
  'runs', (SELECT count(*) FROM runs),
  'run_expiries_no_forward', (SELECT count(*) FROM runexp WHERE f_par IS NULL),
  'g1', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'leg', leg, 'n', n, 'n_le', n_le, 'n_le_ctl', n_le_ctl, 'med', round(med::numeric, 4), 'med_ctl', round(med_ctl::numeric, 4)) ORDER BY symbol, sid, leg) FROM g1),
  'cells', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'stratum', stratum, 'side', side, 'd', d, 'cn', cn, 'pn', pn, 'tie', tie, 'cn2', cn2, 'pn2', pn2) ORDER BY symbol, sid, stratum, side, d) FROM cells),
  'excl', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'n_disagree_below_floor', n_disagree_below_floor, 'n_unit_no_forward', n_unit_no_forward)) FROM excl)
) AS result;"""
    return (HDR.format(n=n, what=f"Question (a), gate G1 and control G2, IST dates {frm} to {to} (to exclusive).") +
            "WITH " + runs_cte(frm, to) + ",\n" + LEGS + ",\n" + leg_g(["P1", "P2", "P3", "P4"]) + ",\n" + pc + "\n" + sel + "\n")

def stmt_b(frm, to, n):
    body = """bl AS (
  SELECT symbol, d, sid, k, s, gam, g_ref, iv, bid, ltp, abs(k / s - 1) AS m,
         CASE WHEN abs(k / s - 1) <= 0.06 THEN '5-6' ELSE '6-7.5' END AS bin
  FROM leg_g
  WHERE dte >= 3 AND iv > 0 AND abs(k / s - 1) > 0.05 AND abs(k / s - 1) <= 0.075 AND gam > 5e-5
), bcount AS (
  SELECT symbol, sid, bin, d, count(*) AS n, count(*) FILTER (WHERE g_ref IS NULL) AS n_noref,
         count(*) FILTER (WHERE g_ref > 0 AND abs(gam - g_ref) <= greatest(1e-5, 0.10 * g_ref)) AS n_cons,
         count(*) FILTER (WHERE g_ref > 0 AND gam > 2 * g_ref) AS n_above
  FROM bl GROUP BY symbol, sid, bin, d
), bmed AS (
  SELECT symbol, sid, bin, percentile_cont(0.5) WITHIN GROUP (ORDER BY g_ref) AS med_g_ref,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY gam / g_ref) AS med_ratio
  FROM bl WHERE g_ref > 0 GROUP BY symbol, sid, bin
), bdesc AS (
  SELECT symbol, bin, count(*) AS n,
         count(*) FILTER (WHERE coalesce(bid, 0) = 0 OR coalesce(ltp, 0) <= 0) AS n_bid0_or_noltp,
         count(*) FILTER (WHERE iv < 1 OR iv > 100) AS n_iv_out,
         count(*) FILTER (WHERE abs(gam * 1e5 - round(gam * 1e5)) < 1e-6) AS n_mult_1e5,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY gam) AS med_gam
  FROM bl WHERE sid = 'P1' GROUP BY symbol, bin
), nc AS (
  SELECT symbol, sid, d, count(*) AS n, count(*) FILTER (WHERE g_ref > 0 AND abs(gam - g_ref) <= greatest(1e-5, 0.10 * g_ref)) AS n_cons
  FROM leg_g WHERE dte >= 3 AND iv > 0 AND abs(k / s - 1) <= 0.02 AND gam >= 2e-4
  GROUP BY symbol, sid, d
)"""
    sel = """SELECT jsonb_build_object(
  'statement', 'B', 'from', '""" + frm + """', 'to', '""" + to + """',
  'runs', (SELECT count(*) FROM runs),
  'counts', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'bin', bin, 'd', d, 'n', n, 'n_noref', n_noref, 'n_cons', n_cons, 'n_above', n_above) ORDER BY symbol, sid, bin, d) FROM bcount),
  'medians', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'bin', bin, 'med_g_ref', med_g_ref, 'med_ratio', round(med_ratio::numeric, 4)) ORDER BY symbol, sid, bin) FROM bmed),
  'descriptive', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'bin', bin, 'n', n, 'n_bid0_or_noltp', n_bid0_or_noltp, 'n_iv_out', n_iv_out, 'n_mult_1e5', n_mult_1e5, 'med_gam', med_gam) ORDER BY symbol, bin) FROM bdesc),
  'neg_control', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'spec', sid, 'd', d, 'n', n, 'n_cons', n_cons) ORDER BY symbol, sid, d) FROM nc)
) AS result;"""
    return (HDR.format(n=n, what=f"Question (b) and its negative control, IST dates {frm} to {to} (to exclusive).") +
            "WITH " + runs_cte(frm, to) + ",\n" + LEGS + ",\n" + leg_g(["P1", "P2", "P3", "P4"]) + ",\n" + body + "\n" + sel + "\n")

def stmt_s1(n):
    body = """pairs AS (
  SELECT symbol, sid, run_id, k, gc, gp, rc, rp FROM sg
  WHERE dte = 0 AND abs(k / s - 1) <= 0.05 AND gc > 0 AND gp > 0 AND ivc > 0 AND ivp > 0
)"""
    sel = """SELECT jsonb_build_object(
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
) AS result;"""
    return (HDR.format(n=n, what="Stratum S1 (dte 0 after 15:30 IST), descriptive only, whole window; specs P3 and P4 only.") +
            "WITH " + runs_cte(WIN_FROM, WIN_TO, post_close=True) + ",\n" + LEGS + ",\n" + leg_g(["P3", "P4"]) + ",\n" + body + "\n" + sel + "\n")

def stmt_cols():
    return (HDR.format(n=1, what="Step 0a: the columns the study reads exist, with their types. Catalogue only.") +
"""SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND ((table_name = 'option_chain_snapshots' AND column_name IN ('run_id', 'symbol', 'ts', 'expiry_date', 'strike', 'option_type', 'spot', 'iv', 'gamma', 'vega', 'bid', 'ask', 'ltp'))
    OR (table_name = 'gamma_metrics' AND column_name IN ('run_id', 'symbol', 'ts')))
ORDER BY table_name, column_name;
""")

def stmt_cov():
    sel = """cov AS (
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
SELECT jsonb_build_object('statement', 'Step 0b coverage', 'from', '""" + WIN_FROM + """', 'to', '""" + WIN_TO + """',
  'coverage', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'd', d, 'runs', runs, 'legs', legs, 'n_gamma', n_gamma, 'n_iv', n_iv, 'n_vega', n_vega, 'n_gamma_ge_floor', n_gamma_ge_floor) ORDER BY symbol, d) FROM cov),
  'vega_unit', (SELECT jsonb_agg(jsonb_build_object('symbol', symbol, 'n', n, 'median_vega_over_bs_per_point', round(med_ratio::numeric, 4))) FROM vu)
) AS result;"""
    return (HDR.format(n=2, what="Step 0b: coverage per day and symbol, and the vega unit check. Counts and one ratio; no outcome.") +
            "WITH " + runs_cte(WIN_FROM, WIN_TO) + ",\n" + LEGS.split("), strikes AS (")[0] + "),\n" + sel + "\n")

files = [("01_step0_columns.sql", stmt_cols()), ("02_step0_coverage.sql", stmt_cov())]
for i, (f, t) in enumerate(MONTHS):
    files.append((f"0{3+i}_a_{f[:7]}.sql", stmt_a(f, t, 3 + i)))
for i, (f, t) in enumerate(MONTHS):
    files.append((f"0{6+i}_b_{f[:7]}.sql", stmt_b(f, t, 6 + i)))
files.append(("09_s1_descriptive.sql", stmt_s1(9)))
for name, text in files:
    (OUT / name).write_text(text)
print("\n".join(n for n, _ in files))
