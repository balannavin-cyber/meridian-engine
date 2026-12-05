import json, hashlib, sys, importlib.util
sys.path.insert(0, '/home/claude/h1b')
src = {r['relname']: r for r in json.load(open('/mnt/user-data/uploads/5af76517-attachment.txt'))}
old_body = src['v_gex_strike_walls']['body']
# the new body exactly as applied on production: rebuild it the way gen_step23 did
g = open('/home/claude/h1b/gen_step23.py').read()
ns = {}
exec(g.split("blocks = []")[0], ns)
new_body = [o for o in ns['out'] if o[0] == 'v_gex_strike_walls'][0][2]
LATEST = """latest_run AS (
         SELECT s.symbol,
            lr.run_id,
            lr.ts
           FROM symbols s
             CROSS JOIN LATERAL ( SELECT g_1.run_id,
                    g_1.ts
                   FROM gex_strike_snapshots g_1
                  WHERE g_1.symbol = s.symbol
                  ORDER BY g_1.ts DESC
                 LIMIT 1) lr
          WHERE s.symbol IS NOT NULL
        )"""
ONE = """latest_run AS (
         SELECT g_1.symbol,
            g_1.run_id,
            max(g_1.ts) AS ts
           FROM gex_strike_snapshots g_1
          WHERE g_1.run_id = p_run_id
          GROUP BY g_1.symbol, g_1.run_id
        )"""
def per_run(body):
    assert body.count(LATEST) == 1; b = body.replace(LATEST, ONE).rstrip()
    assert b.endswith(';'); return b[:-1]
OLD22 = "run_id, symbol, expiry_date, ts, dte, spot, sigma, band_used, atm_iv_used, atm_iv_ts, atm_iv_age_min, iv_floor_min_used, iv_fresh, put_wall, call_wall, put_wall_oi, call_wall_oi, put_wall_sigma, call_wall_sigma, corridor_width_sigma, corridor_state, n_eligible_strikes"
setup = f"""-- S1.
CREATE SCHEMA s109_replay;

-- S2. The 22 columns of the wall view as it was before H1-B, as a row type.
CREATE VIEW s109_replay.walls_old_shape AS SELECT {OLD22} FROM public.v_gex_strike_walls WHERE false;

-- S3. The wall view's body as it was before H1-B (md5 {src['v_gex_strike_walls']['md5']}), for one run instead of the latest.
CREATE FUNCTION s109_replay.walls_old(p_run_id uuid) RETURNS SETOF s109_replay.walls_old_shape
LANGUAGE sql STABLE SET search_path = public, pg_catalog
AS $r$
{per_run(old_body)}
$r$;

-- S4. The wall view's body as it is now (md5 19c976fc0eeb5a29dca0a3e002cd0c97), for one run instead of the latest.
CREATE FUNCTION s109_replay.walls_new(p_run_id uuid) RETURNS SETOF public.v_gex_strike_walls
LANGUAGE sql STABLE SET search_path = public, pg_catalog
AS $r$
{per_run(new_body)}
$r$;
"""
RUNS = """runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = '{sym}' AND m.ts >= '{a} 00:00+05:30' AND m.ts < '{b} 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
)"""
BAND = """CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:25' THEN 'D' WHEN t < TIME '15:40' THEN 'E' ELSE 'Z post' END"""
def qa1(sym, a, b):   # gate A1: the function against an independent, set-based computation
    return f"""WITH {RUNS.format(sym=sym, a=a, b=b)}, sp AS (
  SELECT r.run_id, (SELECT max(g.spot) FROM public.gex_strike_snapshots g WHERE g.run_id = r.run_id) AS spot FROM runs r
), legs AS (
  SELECT o.run_id, o.strike,
         max(o.bid) FILTER (WHERE o.option_type = 'CE') AS cb, max(o.ask) FILTER (WHERE o.option_type = 'CE') AS ca,
         max(o.bid) FILTER (WHERE o.option_type = 'PE') AS pb, max(o.ask) FILTER (WHERE o.option_type = 'PE') AS pa
    FROM public.option_chain_snapshots o JOIN runs r ON r.run_id = o.run_id GROUP BY o.run_id, o.strike
), u AS (
  SELECT l.*, COALESCE(cb > 0 AND ca >= cb AND (ca - cb <= 0.20 OR ca - cb <= 0.05 * (ca + cb) / 2), false) AS cu,
              COALESCE(pb > 0 AND pa >= pb AND (pa - pb <= 0.20 OR pa - pb <= 0.05 * (pa + pb) / 2), false) AS pu
    FROM legs l
), fw AS (
  SELECT u.run_id, percentile_cont(0.5) WITHIN GROUP (ORDER BY u.strike + (u.cb + u.ca) / 2 - (u.pb + u.pa) / 2)::numeric AS f
    FROM u JOIN sp ON sp.run_id = u.run_id
   WHERE u.cu AND u.pu AND abs(u.strike / NULLIF(sp.spot, 0) - 1.0) <= 0.004 GROUP BY u.run_id
), an AS (
  SELECT DISTINCT ON (u.run_id) u.run_id, u.strike AS a, fw.f,
         CASE WHEN u.cu AND u.pu THEN ((u.cb + u.ca) / 2 + (u.pb + u.pa) / 2) / 0.798 END AS mv
    FROM u JOIN fw ON fw.run_id = u.run_id ORDER BY u.run_id, abs(u.strike - fw.f), u.strike
), fn AS (
  SELECT r.run_id, e.move_status, e.fwd, e.anchor_strike, e.move_to_stop_points
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
)
SELECT '{sym}' AS symbol, '{a}..{b}' AS span, count(*) AS runs, count(DISTINCT r.d) AS days,
       count(*) FILTER (WHERE fn.move_status = 'POST_STOP') AS post_stop_runs,
       count(*) FILTER (WHERE fn.move_status = 'EVAL_ERROR') AS eval_error_runs,
       count(*) FILTER (WHERE fn.move_status IS NULL) AS null_status_runs,
       count(*) FILTER (WHERE fn.move_status NOT IN ('POST_STOP', 'EVAL_ERROR')) AS compared_runs,
       count(*) FILTER (WHERE fn.move_status NOT IN ('POST_STOP', 'EVAL_ERROR') AND (fn.fwd IS NULL) <> (an.f IS NULL)) AS fwd_presence_mismatch,
       count(*) FILTER (WHERE fn.move_status NOT IN ('POST_STOP', 'EVAL_ERROR') AND abs(fn.fwd - an.f) > 1e-6) AS fwd_value_mismatch,
       count(*) FILTER (WHERE fn.move_status NOT IN ('POST_STOP', 'EVAL_ERROR') AND fn.anchor_strike IS DISTINCT FROM an.a) AS anchor_mismatch,
       count(*) FILTER (WHERE fn.move_status NOT IN ('POST_STOP', 'EVAL_ERROR') AND (fn.move_to_stop_points IS NULL) <> (an.mv IS NULL)) AS move_presence_mismatch,
       count(*) FILTER (WHERE fn.move_status NOT IN ('POST_STOP', 'EVAL_ERROR') AND abs(fn.move_to_stop_points - an.mv) > 1e-6) AS move_value_mismatch,
       count(fn.move_to_stop_points) AS runs_with_a_figure
  FROM runs r JOIN fn ON fn.run_id = r.run_id LEFT JOIN an ON an.run_id = r.run_id;"""
def qst(sym, a, b):   # statuses by band (R1), POST_STOP gate (A5), walls against the full-day walls (R2, R3)
    return f"""WITH {RUNS.format(sym=sym, a=a, b=b)}, ev AS (
  SELECT r.d, r.t, r.d NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01') AS in_lane_set,
         e.move_status, e.run_status, e.spot, e.move_to_stop_points AS mv, e.put_wall, e.call_wall,
         o.sigma, o.put_wall AS fd_put, o.call_wall AS fd_call, r.run_id
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
), x AS (
  SELECT ev.*, {BAND} AS band,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.mv) w) AS n10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.mv) w) AS n20,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.sigma) w) AS f10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.sigma) w) AS f20
    FROM ev
)
SELECT '{sym}' AS symbol, in_lane_set, band, COALESCE(move_status, '(null)') AS move_status, count(*) AS runs,
       count(*) FILTER (WHERE run_status = 'POST_STOP' AND (move_status <> 'POST_STOP' OR put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS a5_violations,
       count(*) FILTER (WHERE move_status <> 'OK' AND (put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS walls_without_ok,
       count(*) FILTER (WHERE move_status = 'OK' AND put_wall = fd_put AND call_wall = fd_call) AS ok_same_as_full_day,
       count(*) FILTER (WHERE move_status = 'OK' AND n10 IS NOT DISTINCT FROM f10) AS ok_same_at_band_1_0,
       count(*) FILTER (WHERE move_status = 'OK' AND n20 IS NOT DISTINCT FROM f20) AS ok_same_at_band_2_0,
       round(avg(mv / NULLIF(sigma, 0)) FILTER (WHERE move_status = 'OK'), 3) AS ok_mean_move_over_sigma
  FROM x GROUP BY in_lane_set, band, COALESCE(move_status, '(null)') ORDER BY 2 DESC, 3, 4;"""
def qa3(sym, a, b, kind):   # gate A3(b): the body before against the body now, switch off, run by run
    cond = "m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date" if kind == 'expiry' else "m.expiry_date <> (m.ts AT TIME ZONE 'Asia/Kolkata')::date"
    return f"""WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = '{sym}' AND m.ts >= '{a} 00:00+05:30' AND m.ts < '{b} 00:00+05:30' AND {cond}
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT {', '.join('w.' + c for c in OLD22.split(', '))} FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT '{sym}' AS symbol, '{kind}' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;"""
qcopy = f"""-- C1. The per-run copies against the live view, on the latest run (must be 0, 0, 0, 0).
WITH lr AS (SELECT DISTINCT run_id FROM public.v_gex_strike_walls),
     live AS (SELECT * FROM public.v_gex_strike_walls),
     nw AS (SELECT w.* FROM lr CROSS JOIN LATERAL s109_replay.walls_new(lr.run_id) w),
     ol AS (SELECT w.* FROM lr CROSS JOIN LATERAL s109_replay.walls_old(lr.run_id) w)
SELECT (SELECT count(*) FROM (SELECT * FROM live EXCEPT ALL SELECT * FROM nw) q) AS live_not_copy,
       (SELECT count(*) FROM (SELECT * FROM nw EXCEPT ALL SELECT * FROM live) q) AS copy_not_live,
       (SELECT count(*) FROM (SELECT {OLD22} FROM live EXCEPT ALL SELECT * FROM ol) q) AS live_not_old_copy,
       (SELECT count(*) FROM (SELECT * FROM ol EXCEPT ALL SELECT {OLD22} FROM live) q) AS old_copy_not_live,
       (SELECT count(*) FROM live) AS live_rows;"""
SPANS = [('2026-08-24', '2026-10-16'), ('2026-10-16', '2026-12-01')]
parts = ["""-- pk: lane=engine; git=meridian-engine:docs/research/s109/h1b_replay/h1b_replay.sql
-- S109 (engine). H1-B replay acceptance (build spec FROZEN v4, section 4). Written after the freeze.
-- Reads only, except S1-S4 (a throwaway schema with two per-run copies of the wall view) and Z1 (drops it).
-- Days: expiry days in gamma_metrics from 2026-08-24 to 2026-11-30. Nothing from 2026-12-01 is read.
-- Every statement returns counts; none returns a quote, a figure or a wall.
-- One statement per block, in order. Each A / R block is given per index and per half of the period.
""", setup, qcopy]
i = 0
for sym in ('NIFTY', 'SENSEX'):
    for a, b in SPANS:
        i += 1; parts.append(f"-- A1.{i} Gate A1: the function against an independent set-based computation. All five mismatch counts must be 0.\n" + qa1(sym, a, b))
i = 0
for sym in ('NIFTY', 'SENSEX'):
    for a, b in SPANS:
        i += 1; parts.append(f"-- R.{i} Statuses by time band (R1), gate A5 (a5_violations and walls_without_ok must be 0), walls against the full-day walls (R2, R3).\n" + qst(sym, a, b))
i = 0
for sym in ('NIFTY', 'SENSEX'):
    for a, b in SPANS:
        i += 1; parts.append(f"-- A3.{i} Gate A3(b), expiry days: before_not_now and now_not_before must be 0.\n" + qa3(sym, a, b, 'expiry'))
    i += 1; parts.append(f"-- A3.{i} Gate A3(b), ordinary days 9 to 30 Nov: before_not_now and now_not_before must be 0.\n" + qa3(sym, '2026-11-09', '2026-12-01', 'ordinary'))
parts.append("-- Z1. Remove the throwaway schema (after every result is pasted).\nDROP SCHEMA s109_replay CASCADE;")
open('h1b_replay.sql', 'w').write("\n\n".join(parts) + "\n")
print("blocks:", sum(1 for p in parts for l in p.split('\n') if l.startswith('-- ') and l[3:5].strip('.').replace('.','').isalnum() and ('.' in l[:8])))
