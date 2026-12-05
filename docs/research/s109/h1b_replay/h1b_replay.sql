-- pk: lane=engine; git=meridian-engine:docs/research/s109/h1b_replay/h1b_replay.sql
-- S109 (engine). H1-B replay acceptance (build spec FROZEN v4, section 4). Written after the freeze.
-- Reads only, except S1-S4 (a throwaway schema with two per-run copies of the wall view) and Z1 (drops it).
-- Days: expiry days in gamma_metrics from 2026-08-24 to 2026-11-30. Nothing from 2026-12-01 is read.
-- Every statement returns counts; none returns a quote, a figure or a wall.
-- One statement per block, in order. Each A / R block is given per index and per half of the period.


-- S1.
CREATE SCHEMA s109_replay;

-- S2. The 22 columns of the wall view as it was before H1-B, as a row type.
CREATE VIEW s109_replay.walls_old_shape AS SELECT run_id, symbol, expiry_date, ts, dte, spot, sigma, band_used, atm_iv_used, atm_iv_ts, atm_iv_age_min, iv_floor_min_used, iv_fresh, put_wall, call_wall, put_wall_oi, call_wall_oi, put_wall_sigma, call_wall_sigma, corridor_width_sigma, corridor_state, n_eligible_strikes FROM public.v_gex_strike_walls WHERE false;

-- S3. The wall view's body as it was before H1-B (md5 8135c42b4fe3613a676ec7e05af7ee9d), for one run instead of the latest.
CREATE FUNCTION s109_replay.walls_old(p_run_id uuid) RETURNS SETOF s109_replay.walls_old_shape
LANGUAGE sql STABLE SET search_path = public, pg_catalog
AS $r$
 WITH RECURSIVE symbols AS (
         SELECT ( SELECT min(g_1.symbol) AS min
                   FROM gex_strike_snapshots g_1) AS symbol
        UNION ALL
         SELECT ( SELECT min(g_1.symbol) AS min
                   FROM gex_strike_snapshots g_1
                  WHERE g_1.symbol > s.symbol) AS min
           FROM symbols s
          WHERE s.symbol IS NOT NULL
        ), latest_run AS (
         SELECT g_1.symbol,
            g_1.run_id,
            max(g_1.ts) AS ts
           FROM gex_strike_snapshots g_1
          WHERE g_1.run_id = p_run_id
          GROUP BY g_1.symbol, g_1.run_id
        ), scoped AS (
         SELECT g_1.run_id,
            g_1.symbol,
            g_1.ts,
            g_1.expiry_date,
            g_1.dte,
            g_1.strike,
            g_1.spot,
            g_1.oi_call,
            g_1.oi_put
           FROM gex_strike_snapshots g_1
             JOIN latest_run lr ON g_1.symbol = lr.symbol AND g_1.run_id = lr.run_id
        ), run_hdr AS (
         SELECT scoped.run_id,
            scoped.symbol,
            scoped.expiry_date,
            max(scoped.ts) AS ts,
            max(scoped.dte) AS dte,
            max(scoped.spot) AS spot,
            COALESCE(get_parameter_num('wall.band.'::text || scoped.symbol), 1.5) AS band,
            COALESCE(get_parameter_num('wall.iv_floor_min'::text), 120::numeric) AS iv_floor_min
           FROM scoped
          GROUP BY scoped.run_id, scoped.symbol, scoped.expiry_date
        ), sig AS (
         SELECT h.run_id,
            h.symbol,
            h.expiry_date,
            h.ts,
            h.dte,
            h.spot,
            h.band,
            h.iv_floor_min,
            v.ts AS atm_iv_ts,
            v.atm_iv_avg AS atm_iv,
            h.spot * v.atm_iv_avg / 100.0 * sqrt(GREATEST(h.dte, 1)::numeric / 252.0) AS sigma,
            EXTRACT(epoch FROM h.ts - v.ts) / 60.0 AS atm_iv_age_min
           FROM run_hdr h
             LEFT JOIN LATERAL ( SELECT vs.ts,
                    vs.atm_iv_avg
                   FROM volatility_snapshots vs
                  WHERE vs.symbol = h.symbol AND vs.ts <= h.ts AND vs.atm_iv_avg IS NOT NULL
                  ORDER BY vs.ts DESC
                 LIMIT 1) v ON true
        ), eligible AS (
         SELECT sc.run_id,
            sc.symbol,
            sc.expiry_date,
            sc.strike,
            sc.oi_call,
            sc.oi_put
           FROM scoped sc
             JOIN sig g_1 ON g_1.run_id = sc.run_id AND g_1.symbol = sc.symbol AND g_1.expiry_date = sc.expiry_date
          WHERE g_1.sigma IS NOT NULL AND g_1.sigma > 0::numeric AND abs(sc.strike - g_1.spot) <= (g_1.band * g_1.sigma)
        ), walls AS (
         SELECT eligible.run_id,
            eligible.symbol,
            eligible.expiry_date,
            (array_agg(eligible.strike ORDER BY eligible.oi_put DESC) FILTER (WHERE eligible.oi_put > 0))[1] AS put_wall,
            (array_agg(eligible.strike ORDER BY eligible.oi_call DESC) FILTER (WHERE eligible.oi_call > 0))[1] AS call_wall,
            max(eligible.oi_put) FILTER (WHERE eligible.oi_put > 0) AS put_wall_oi,
            max(eligible.oi_call) FILTER (WHERE eligible.oi_call > 0) AS call_wall_oi,
            count(*) AS n_eligible_strikes
           FROM eligible
          GROUP BY eligible.run_id, eligible.symbol, eligible.expiry_date
        )
 SELECT g.run_id,
    g.symbol,
    g.expiry_date,
    g.ts,
    g.dte,
    g.spot,
    g.sigma,
    g.band AS band_used,
    g.atm_iv AS atm_iv_used,
    g.atm_iv_ts,
    round(g.atm_iv_age_min, 1) AS atm_iv_age_min,
    g.iv_floor_min AS iv_floor_min_used,
    g.atm_iv_age_min IS NOT NULL AND g.atm_iv_age_min <= g.iv_floor_min AS iv_fresh,
    w.put_wall,
    w.call_wall,
    w.put_wall_oi,
    w.call_wall_oi,
    (w.put_wall - g.spot) / NULLIF(g.sigma, 0::numeric) AS put_wall_sigma,
    (w.call_wall - g.spot) / NULLIF(g.sigma, 0::numeric) AS call_wall_sigma,
    (w.call_wall - w.put_wall) / NULLIF(g.sigma, 0::numeric) AS corridor_width_sigma,
        CASE
            WHEN w.put_wall IS NULL OR w.call_wall IS NULL THEN 'UNDEFINED'::text
            WHEN g.spot >= w.put_wall AND g.spot <= w.call_wall THEN 'INSIDE'::text
            WHEN g.spot > w.call_wall THEN 'ABOVE_CEILING'::text
            ELSE 'BELOW_FLOOR'::text
        END AS corridor_state,
    COALESCE(w.n_eligible_strikes, 0::bigint) AS n_eligible_strikes
   FROM sig g
     LEFT JOIN walls w ON w.run_id = g.run_id AND w.symbol = g.symbol AND w.expiry_date = g.expiry_date
$r$;

-- S4. The wall view's body as it is now (md5 19c976fc0eeb5a29dca0a3e002cd0c97), for one run instead of the latest.
CREATE FUNCTION s109_replay.walls_new(p_run_id uuid) RETURNS SETOF public.v_gex_strike_walls
LANGUAGE sql STABLE SET search_path = public, pg_catalog
AS $r$
 WITH RECURSIVE symbols AS (
         SELECT ( SELECT min(g_1.symbol) AS min
                   FROM gex_strike_snapshots g_1) AS symbol
        UNION ALL
         SELECT ( SELECT min(g_1.symbol) AS min
                   FROM gex_strike_snapshots g_1
                  WHERE g_1.symbol > s.symbol) AS min
           FROM symbols s
          WHERE s.symbol IS NOT NULL
        ), latest_run AS (
         SELECT g_1.symbol,
            g_1.run_id,
            max(g_1.ts) AS ts
           FROM gex_strike_snapshots g_1
          WHERE g_1.run_id = p_run_id
          GROUP BY g_1.symbol, g_1.run_id
        ), scoped AS (
         SELECT g_1.run_id,
            g_1.symbol,
            g_1.ts,
            g_1.expiry_date,
            g_1.dte,
            g_1.strike,
            g_1.spot,
            g_1.oi_call,
            g_1.oi_put
           FROM gex_strike_snapshots g_1
             JOIN latest_run lr ON g_1.symbol = lr.symbol AND g_1.run_id = lr.run_id
        ), run_hdr AS (
         SELECT scoped.run_id,
            scoped.symbol,
            scoped.expiry_date,
            max(scoped.ts) AS ts,
            max(scoped.dte) AS dte,
            max(scoped.spot) AS spot,
            COALESCE(get_parameter_num('wall.band.'::text || scoped.symbol), 1.5) AS band,
            COALESCE(get_parameter_num('wall.iv_floor_min'::text), 120::numeric) AS iv_floor_min
           FROM scoped
          GROUP BY scoped.run_id, scoped.symbol, scoped.expiry_date
        ), sig AS (
         SELECT h.run_id,
            h.symbol,
            h.expiry_date,
            h.ts,
            h.dte,
            h.spot,
            h.band,
            h.iv_floor_min,
            v.ts AS atm_iv_ts,
            v.atm_iv_avg AS atm_iv,
            h.spot * v.atm_iv_avg / 100.0 * sqrt(GREATEST(h.dte, 1)::numeric / 252.0) AS sigma,
            EXTRACT(epoch FROM h.ts - v.ts) / 60.0 AS atm_iv_age_min
           FROM run_hdr h
             LEFT JOIN LATERAL ( SELECT vs.ts,
                    vs.atm_iv_avg
                   FROM volatility_snapshots vs
                  WHERE vs.symbol = h.symbol AND vs.ts <= h.ts AND vs.atm_iv_avg IS NOT NULL
                  ORDER BY vs.ts DESC
                 LIMIT 1) v ON true
        ), eligible AS (
         SELECT sc.run_id,
            sc.symbol,
            sc.expiry_date,
            sc.strike,
            sc.oi_call,
            sc.oi_put
           FROM scoped sc
             JOIN sig g_1 ON g_1.run_id = sc.run_id AND g_1.symbol = sc.symbol AND g_1.expiry_date = sc.expiry_date
          WHERE g_1.sigma IS NOT NULL AND g_1.sigma > 0::numeric AND abs(sc.strike - g_1.spot) <= (g_1.band * g_1.sigma)
        ), walls AS (
         SELECT eligible.run_id,
            eligible.symbol,
            eligible.expiry_date,
            (array_agg(eligible.strike ORDER BY eligible.oi_put DESC) FILTER (WHERE eligible.oi_put > 0))[1] AS put_wall,
            (array_agg(eligible.strike ORDER BY eligible.oi_call DESC) FILTER (WHERE eligible.oi_call > 0))[1] AS call_wall,
            max(eligible.oi_put) FILTER (WHERE eligible.oi_put > 0) AS put_wall_oi,
            max(eligible.oi_call) FILTER (WHERE eligible.oi_call > 0) AS call_wall_oi,
            count(*) AS n_eligible_strikes
           FROM eligible
          GROUP BY eligible.run_id, eligible.symbol, eligible.expiry_date
        ), mv AS (
         SELECT g_2.run_id,
            g_2.symbol,
            g_2.expiry_date,
            e.move_to_stop_points,
            e.move_status,
            e.put_wall AS mv_put_wall,
            e.call_wall AS mv_call_wall,
            e.n_eligible_strikes AS mv_n_eligible,
            COALESCE(get_parameter_num('wall.move_to_stop.enabled.'::text || g_2.symbol), 0::numeric) = 1::numeric AND g_2.expiry_date = ((g_2.ts AT TIME ZONE 'Asia/Kolkata'::text)::date) AND e.move_status IS NOT NULL AS new_path
           FROM sig g_2
             LEFT JOIN LATERAL expiry_window_eval(g_2.run_id) e ON true
        ), walls_all AS (
         SELECT m.run_id,
            m.symbol,
            m.expiry_date,
                CASE WHEN m.new_path THEN m.mv_put_wall ELSE w0.put_wall END AS put_wall,
                CASE WHEN m.new_path THEN m.mv_call_wall ELSE w0.call_wall END AS call_wall,
                CASE WHEN m.new_path THEN ( SELECT sc.oi_put FROM scoped sc WHERE sc.run_id = m.run_id AND sc.symbol = m.symbol AND sc.expiry_date = m.expiry_date AND sc.strike = m.mv_put_wall) ELSE w0.put_wall_oi END AS put_wall_oi,
                CASE WHEN m.new_path THEN ( SELECT sc.oi_call FROM scoped sc WHERE sc.run_id = m.run_id AND sc.symbol = m.symbol AND sc.expiry_date = m.expiry_date AND sc.strike = m.mv_call_wall) ELSE w0.call_wall_oi END AS call_wall_oi,
                CASE WHEN m.new_path THEN COALESCE(m.mv_n_eligible, 0)::bigint ELSE w0.n_eligible_strikes END AS n_eligible_strikes,
            m.new_path,
            m.move_to_stop_points,
            m.move_status
           FROM mv m
             LEFT JOIN walls w0 ON w0.run_id = m.run_id AND w0.symbol = m.symbol AND w0.expiry_date = m.expiry_date
        )
 SELECT g.run_id,
    g.symbol,
    g.expiry_date,
    g.ts,
    g.dte,
    g.spot,
    g.sigma,
    g.band AS band_used,
    g.atm_iv AS atm_iv_used,
    g.atm_iv_ts,
    round(g.atm_iv_age_min, 1) AS atm_iv_age_min,
    g.iv_floor_min AS iv_floor_min_used,
    g.atm_iv_age_min IS NOT NULL AND g.atm_iv_age_min <= g.iv_floor_min AS iv_fresh,
    w.put_wall,
    w.call_wall,
    w.put_wall_oi,
    w.call_wall_oi,
    (w.put_wall - g.spot) / NULLIF(g.sigma, 0::numeric) AS put_wall_sigma,
    (w.call_wall - g.spot) / NULLIF(g.sigma, 0::numeric) AS call_wall_sigma,
    (w.call_wall - w.put_wall) / NULLIF(g.sigma, 0::numeric) AS corridor_width_sigma,
        CASE
            WHEN w.put_wall IS NULL OR w.call_wall IS NULL THEN 'UNDEFINED'::text
            WHEN g.spot >= w.put_wall AND g.spot <= w.call_wall THEN 'INSIDE'::text
            WHEN g.spot > w.call_wall THEN 'ABOVE_CEILING'::text
            ELSE 'BELOW_FLOOR'::text
        END AS corridor_state,
    COALESCE(w.n_eligible_strikes, 0::bigint) AS n_eligible_strikes,
        CASE
            WHEN w.new_path AND w.move_status = 'OK'::text THEN 'MOVE_TO_STOP'::text
            WHEN w.new_path THEN 'UNAVAILABLE'::text
            ELSE 'FULL_DAY_SIGMA'::text
        END AS window_kind,
    w.move_to_stop_points,
    w.move_status
   FROM sig g
     LEFT JOIN walls_all w ON w.run_id = g.run_id AND w.symbol = g.symbol AND w.expiry_date = g.expiry_date
$r$;


-- C1. The per-run copies against the live view, on the latest run (must be 0, 0, 0, 0).
WITH lr AS (SELECT DISTINCT run_id FROM public.v_gex_strike_walls),
     live AS (SELECT * FROM public.v_gex_strike_walls),
     nw AS (SELECT w.* FROM lr CROSS JOIN LATERAL s109_replay.walls_new(lr.run_id) w),
     ol AS (SELECT w.* FROM lr CROSS JOIN LATERAL s109_replay.walls_old(lr.run_id) w)
SELECT (SELECT count(*) FROM (SELECT * FROM live EXCEPT ALL SELECT * FROM nw) q) AS live_not_copy,
       (SELECT count(*) FROM (SELECT * FROM nw EXCEPT ALL SELECT * FROM live) q) AS copy_not_live,
       (SELECT count(*) FROM (SELECT run_id, symbol, expiry_date, ts, dte, spot, sigma, band_used, atm_iv_used, atm_iv_ts, atm_iv_age_min, iv_floor_min_used, iv_fresh, put_wall, call_wall, put_wall_oi, call_wall_oi, put_wall_sigma, call_wall_sigma, corridor_width_sigma, corridor_state, n_eligible_strikes FROM live EXCEPT ALL SELECT * FROM ol) q) AS live_not_old_copy,
       (SELECT count(*) FROM (SELECT * FROM ol EXCEPT ALL SELECT run_id, symbol, expiry_date, ts, dte, spot, sigma, band_used, atm_iv_used, atm_iv_ts, atm_iv_age_min, iv_floor_min_used, iv_fresh, put_wall, call_wall, put_wall_oi, call_wall_oi, put_wall_sigma, call_wall_sigma, corridor_width_sigma, corridor_state, n_eligible_strikes FROM live) q) AS old_copy_not_live,
       (SELECT count(*) FROM live) AS live_rows;

-- A1.1 Gate A1: the function against an independent set-based computation. All five mismatch counts must be 0.
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-10-16 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), sp AS (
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
SELECT 'NIFTY' AS symbol, '2026-08-24..2026-10-16' AS span, count(*) AS runs, count(DISTINCT r.d) AS days,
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
  FROM runs r JOIN fn ON fn.run_id = r.run_id LEFT JOIN an ON an.run_id = r.run_id;

-- A1.2 Gate A1: the function against an independent set-based computation. All five mismatch counts must be 0.
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-10-16 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), sp AS (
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
SELECT 'NIFTY' AS symbol, '2026-10-16..2026-12-01' AS span, count(*) AS runs, count(DISTINCT r.d) AS days,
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
  FROM runs r JOIN fn ON fn.run_id = r.run_id LEFT JOIN an ON an.run_id = r.run_id;

-- A1.3 Gate A1: the function against an independent set-based computation. All five mismatch counts must be 0.
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-10-16 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), sp AS (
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
SELECT 'SENSEX' AS symbol, '2026-08-24..2026-10-16' AS span, count(*) AS runs, count(DISTINCT r.d) AS days,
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
  FROM runs r JOIN fn ON fn.run_id = r.run_id LEFT JOIN an ON an.run_id = r.run_id;

-- A1.4 Gate A1: the function against an independent set-based computation. All five mismatch counts must be 0.
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-10-16 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), sp AS (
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
SELECT 'SENSEX' AS symbol, '2026-10-16..2026-12-01' AS span, count(*) AS runs, count(DISTINCT r.d) AS days,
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
  FROM runs r JOIN fn ON fn.run_id = r.run_id LEFT JOIN an ON an.run_id = r.run_id;

-- R.1 Statuses by time band (R1), gate A5 (a5_violations and walls_without_ok must be 0), walls against the full-day walls (R2, R3).
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-10-16 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), ev AS (
  SELECT r.d, r.t, r.d NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01') AS in_lane_set,
         e.move_status, e.run_status, e.spot, e.move_to_stop_points AS mv, e.put_wall, e.call_wall,
         o.sigma, o.put_wall AS fd_put, o.call_wall AS fd_call, r.run_id
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
), x AS (
  SELECT ev.*, CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:25' THEN 'D' WHEN t < TIME '15:40' THEN 'E' ELSE 'Z post' END AS band,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.mv) w) AS n10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.mv) w) AS n20,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.sigma) w) AS f10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.sigma) w) AS f20
    FROM ev
)
SELECT 'NIFTY' AS symbol, in_lane_set, band, COALESCE(move_status, '(null)') AS move_status, count(*) AS runs,
       count(*) FILTER (WHERE run_status = 'POST_STOP' AND (move_status <> 'POST_STOP' OR put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS a5_violations,
       count(*) FILTER (WHERE move_status <> 'OK' AND (put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS walls_without_ok,
       count(*) FILTER (WHERE move_status = 'OK' AND put_wall = fd_put AND call_wall = fd_call) AS ok_same_as_full_day,
       count(*) FILTER (WHERE move_status = 'OK' AND n10 IS NOT DISTINCT FROM f10) AS ok_same_at_band_1_0,
       count(*) FILTER (WHERE move_status = 'OK' AND n20 IS NOT DISTINCT FROM f20) AS ok_same_at_band_2_0,
       round(avg(mv / NULLIF(sigma, 0)) FILTER (WHERE move_status = 'OK'), 3) AS ok_mean_move_over_sigma
  FROM x GROUP BY in_lane_set, band, COALESCE(move_status, '(null)') ORDER BY 2 DESC, 3, 4;

-- R.2 Statuses by time band (R1), gate A5 (a5_violations and walls_without_ok must be 0), walls against the full-day walls (R2, R3).
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-10-16 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), ev AS (
  SELECT r.d, r.t, r.d NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01') AS in_lane_set,
         e.move_status, e.run_status, e.spot, e.move_to_stop_points AS mv, e.put_wall, e.call_wall,
         o.sigma, o.put_wall AS fd_put, o.call_wall AS fd_call, r.run_id
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
), x AS (
  SELECT ev.*, CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:25' THEN 'D' WHEN t < TIME '15:40' THEN 'E' ELSE 'Z post' END AS band,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.mv) w) AS n10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.mv) w) AS n20,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.sigma) w) AS f10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.sigma) w) AS f20
    FROM ev
)
SELECT 'NIFTY' AS symbol, in_lane_set, band, COALESCE(move_status, '(null)') AS move_status, count(*) AS runs,
       count(*) FILTER (WHERE run_status = 'POST_STOP' AND (move_status <> 'POST_STOP' OR put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS a5_violations,
       count(*) FILTER (WHERE move_status <> 'OK' AND (put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS walls_without_ok,
       count(*) FILTER (WHERE move_status = 'OK' AND put_wall = fd_put AND call_wall = fd_call) AS ok_same_as_full_day,
       count(*) FILTER (WHERE move_status = 'OK' AND n10 IS NOT DISTINCT FROM f10) AS ok_same_at_band_1_0,
       count(*) FILTER (WHERE move_status = 'OK' AND n20 IS NOT DISTINCT FROM f20) AS ok_same_at_band_2_0,
       round(avg(mv / NULLIF(sigma, 0)) FILTER (WHERE move_status = 'OK'), 3) AS ok_mean_move_over_sigma
  FROM x GROUP BY in_lane_set, band, COALESCE(move_status, '(null)') ORDER BY 2 DESC, 3, 4;

-- R.3 Statuses by time band (R1), gate A5 (a5_violations and walls_without_ok must be 0), walls against the full-day walls (R2, R3).
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-10-16 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), ev AS (
  SELECT r.d, r.t, r.d NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01') AS in_lane_set,
         e.move_status, e.run_status, e.spot, e.move_to_stop_points AS mv, e.put_wall, e.call_wall,
         o.sigma, o.put_wall AS fd_put, o.call_wall AS fd_call, r.run_id
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
), x AS (
  SELECT ev.*, CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:25' THEN 'D' WHEN t < TIME '15:40' THEN 'E' ELSE 'Z post' END AS band,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.mv) w) AS n10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.mv) w) AS n20,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.sigma) w) AS f10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.sigma) w) AS f20
    FROM ev
)
SELECT 'SENSEX' AS symbol, in_lane_set, band, COALESCE(move_status, '(null)') AS move_status, count(*) AS runs,
       count(*) FILTER (WHERE run_status = 'POST_STOP' AND (move_status <> 'POST_STOP' OR put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS a5_violations,
       count(*) FILTER (WHERE move_status <> 'OK' AND (put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS walls_without_ok,
       count(*) FILTER (WHERE move_status = 'OK' AND put_wall = fd_put AND call_wall = fd_call) AS ok_same_as_full_day,
       count(*) FILTER (WHERE move_status = 'OK' AND n10 IS NOT DISTINCT FROM f10) AS ok_same_at_band_1_0,
       count(*) FILTER (WHERE move_status = 'OK' AND n20 IS NOT DISTINCT FROM f20) AS ok_same_at_band_2_0,
       round(avg(mv / NULLIF(sigma, 0)) FILTER (WHERE move_status = 'OK'), 3) AS ok_mean_move_over_sigma
  FROM x GROUP BY in_lane_set, band, COALESCE(move_status, '(null)') ORDER BY 2 DESC, 3, 4;

-- R.4 Statuses by time band (R1), gate A5 (a5_violations and walls_without_ok must be 0), walls against the full-day walls (R2, R3).
WITH runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-10-16 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), ev AS (
  SELECT r.d, r.t, r.d NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01') AS in_lane_set,
         e.move_status, e.run_status, e.spot, e.move_to_stop_points AS mv, e.put_wall, e.call_wall,
         o.sigma, o.put_wall AS fd_put, o.call_wall AS fd_call, r.run_id
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
), x AS (
  SELECT ev.*, CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:25' THEN 'D' WHEN t < TIME '15:40' THEN 'E' ELSE 'Z post' END AS band,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.mv) w) AS n10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.mv) w) AS n20,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 1.0 * ev.sigma) w) AS f10,
         (SELECT (w.put_wall, w.call_wall) FROM public.expiry_walls_for(ev.run_id, ev.spot, 2.0 * ev.sigma) w) AS f20
    FROM ev
)
SELECT 'SENSEX' AS symbol, in_lane_set, band, COALESCE(move_status, '(null)') AS move_status, count(*) AS runs,
       count(*) FILTER (WHERE run_status = 'POST_STOP' AND (move_status <> 'POST_STOP' OR put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS a5_violations,
       count(*) FILTER (WHERE move_status <> 'OK' AND (put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS walls_without_ok,
       count(*) FILTER (WHERE move_status = 'OK' AND put_wall = fd_put AND call_wall = fd_call) AS ok_same_as_full_day,
       count(*) FILTER (WHERE move_status = 'OK' AND n10 IS NOT DISTINCT FROM f10) AS ok_same_at_band_1_0,
       count(*) FILTER (WHERE move_status = 'OK' AND n20 IS NOT DISTINCT FROM f20) AS ok_same_at_band_2_0,
       round(avg(mv / NULLIF(sigma, 0)) FILTER (WHERE move_status = 'OK'), 3) AS ok_mean_move_over_sigma
  FROM x GROUP BY in_lane_set, band, COALESCE(move_status, '(null)') ORDER BY 2 DESC, 3, 4;

-- A3.1 Gate A3(b), expiry days: before_not_now and now_not_before must be 0.
WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-10-16 00:00+05:30' AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT w.run_id, w.symbol, w.expiry_date, w.ts, w.dte, w.spot, w.sigma, w.band_used, w.atm_iv_used, w.atm_iv_ts, w.atm_iv_age_min, w.iv_floor_min_used, w.iv_fresh, w.put_wall, w.call_wall, w.put_wall_oi, w.call_wall_oi, w.put_wall_sigma, w.call_wall_sigma, w.corridor_width_sigma, w.corridor_state, w.n_eligible_strikes FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT 'NIFTY' AS symbol, 'expiry' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;

-- A3.2 Gate A3(b), expiry days: before_not_now and now_not_before must be 0.
WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-10-16 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30' AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT w.run_id, w.symbol, w.expiry_date, w.ts, w.dte, w.spot, w.sigma, w.band_used, w.atm_iv_used, w.atm_iv_ts, w.atm_iv_age_min, w.iv_floor_min_used, w.iv_fresh, w.put_wall, w.call_wall, w.put_wall_oi, w.call_wall_oi, w.put_wall_sigma, w.call_wall_sigma, w.corridor_width_sigma, w.corridor_state, w.n_eligible_strikes FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT 'NIFTY' AS symbol, 'expiry' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;

-- A3.3 Gate A3(b), ordinary days 9 to 30 Nov: before_not_now and now_not_before must be 0.
WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = 'NIFTY' AND m.ts >= '2026-11-09 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30' AND m.expiry_date <> (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT w.run_id, w.symbol, w.expiry_date, w.ts, w.dte, w.spot, w.sigma, w.band_used, w.atm_iv_used, w.atm_iv_ts, w.atm_iv_age_min, w.iv_floor_min_used, w.iv_fresh, w.put_wall, w.call_wall, w.put_wall_oi, w.call_wall_oi, w.put_wall_sigma, w.call_wall_sigma, w.corridor_width_sigma, w.corridor_state, w.n_eligible_strikes FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT 'NIFTY' AS symbol, 'ordinary' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;

-- A3.4 Gate A3(b), expiry days: before_not_now and now_not_before must be 0.
WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-10-16 00:00+05:30' AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT w.run_id, w.symbol, w.expiry_date, w.ts, w.dte, w.spot, w.sigma, w.band_used, w.atm_iv_used, w.atm_iv_ts, w.atm_iv_age_min, w.iv_floor_min_used, w.iv_fresh, w.put_wall, w.call_wall, w.put_wall_oi, w.call_wall_oi, w.put_wall_sigma, w.call_wall_sigma, w.corridor_width_sigma, w.corridor_state, w.n_eligible_strikes FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT 'SENSEX' AS symbol, 'expiry' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;

-- A3.5 Gate A3(b), expiry days: before_not_now and now_not_before must be 0.
WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-10-16 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30' AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT w.run_id, w.symbol, w.expiry_date, w.ts, w.dte, w.spot, w.sigma, w.band_used, w.atm_iv_used, w.atm_iv_ts, w.atm_iv_age_min, w.iv_floor_min_used, w.iv_fresh, w.put_wall, w.call_wall, w.put_wall_oi, w.call_wall_oi, w.put_wall_sigma, w.call_wall_sigma, w.corridor_width_sigma, w.corridor_state, w.n_eligible_strikes FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT 'SENSEX' AS symbol, 'expiry' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;

-- A3.6 Gate A3(b), ordinary days 9 to 30 Nov: before_not_now and now_not_before must be 0.
WITH runs AS (
  SELECT m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d FROM public.gamma_metrics m
   WHERE m.symbol = 'SENSEX' AND m.ts >= '2026-11-09 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30' AND m.expiry_date <> (m.ts AT TIME ZONE 'Asia/Kolkata')::date
), o AS (SELECT w.* FROM runs r CROSS JOIN LATERAL s109_replay.walls_old(r.run_id) w),
   n AS (SELECT w.run_id, w.symbol, w.expiry_date, w.ts, w.dte, w.spot, w.sigma, w.band_used, w.atm_iv_used, w.atm_iv_ts, w.atm_iv_age_min, w.iv_floor_min_used, w.iv_fresh, w.put_wall, w.call_wall, w.put_wall_oi, w.call_wall_oi, w.put_wall_sigma, w.call_wall_sigma, w.corridor_width_sigma, w.corridor_state, w.n_eligible_strikes FROM runs r CROSS JOIN LATERAL s109_replay.walls_new(r.run_id) w)
SELECT 'SENSEX' AS symbol, 'ordinary' AS kind, (SELECT count(*) FROM runs) AS runs, (SELECT count(DISTINCT d) FROM runs) AS days,
       (SELECT count(*) FROM o) AS rows_before, (SELECT count(*) FROM n) AS rows_now,
       (SELECT count(*) FROM (SELECT * FROM o EXCEPT ALL SELECT * FROM n) q) AS before_not_now,
       (SELECT count(*) FROM (SELECT * FROM n EXCEPT ALL SELECT * FROM o) q) AS now_not_before;

-- Z1. Remove the throwaway schema (after every result is pasted).
DROP SCHEMA s109_replay CASCADE;
