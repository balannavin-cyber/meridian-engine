-- pk: lane=engine; git=meridian-engine:sql/2026-12-05_s109_h1b_walls_rank_views.sql
-- S109 (engine). H1-B steps 2 and 3 (build spec sections 2 and 5; consultant rulings 2026-12-05).
-- Needs sql/2026-12-05_s109_h1b_expiry_window_eval.sql applied first, with PATCH1 (the function must return
-- EVAL_ERROR and never raise: block 1 checks this and refuses otherwise).
--   v_gex_strike_walls  + window_kind, move_to_stop_points, move_status (last three columns), and the dte-0 path:
--        where merdian_parameters 'wall.move_to_stop.enabled.<SYMBOL>' = 1 and the run is on the contract's last
--        day, the walls come from expiry_window_eval (null unless its status is OK; no fallback to the full-day
--        window). With the parameter absent or 0, every existing column returns exactly what it returns today.
--        sigma and every *_sigma column keep the full-day sigma in all cases.
--   v_gex_strike_rank   + dist_move_to_stop (last column): (strike - spot) / move, set only when the status is OK.
-- Method: CREATE OR REPLACE VIEW with columns added at the end, so grants, owner, comments and the dependant
-- (v_gex_pin_maxpain on v_gex_strike_walls) stay. Neither view carries options. Each DO block refuses unless the
-- live body md5 equals the body read on 2026-12-05, so a second run refuses.
-- No parameter is created here: the switch stays off until the operator inserts the row.
-- Readers need EXECUTE on expiry_window_eval: merdian_ro, marketview_ro, service_role have it. authenticated
-- does not; its SELECT on these two views fails from this change (same stance as H1-A, rule 26).
-- Rollback of behaviour: the parameter. Rollback of the objects: restore each body from
-- sql/2026-09-15_s79_v_gex_strike_walls.sql and the S81 strike-rank file (DROP ... CASCADE would take
-- v_gex_pin_maxpain with it; restore that from sql/2026-12-04_s109_h1a_expiry_status_views.sql).

-- 0. BEFORE: row hash over the existing columns, latest run. Keep both hashes; block 5 must return the same.
SELECT 'v_gex_strike_walls' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(run_id, symbol, expiry_date, ts, dte, spot, sigma, band_used, atm_iv_used, atm_iv_ts, atm_iv_age_min, iv_floor_min_used, iv_fresh, put_wall, call_wall, put_wall_oi, call_wall_oi, put_wall_sigma, call_wall_sigma, corridor_width_sigma, corridor_state, n_eligible_strikes)::text AS r FROM public.v_gex_strike_walls) x
UNION ALL
SELECT 'v_gex_strike_rank', count(*), md5(string_agg(x.r, '|' ORDER BY x.r))
  FROM (SELECT ROW(run_id, symbol, expiry_date, ts, dte, spot, sigma, atm_iv_used, atm_iv_age_min, iv_fresh, strike_rank, strike, gex_cr, abs_gex_cr, side, share_of_abs, cum_share_of_abs, dist_sigma, n_ranked, n_strikes)::text AS r FROM public.v_gex_strike_rank) x
 ORDER BY 1;

-- 1. v_gex_strike_walls: live body md5 8135c42b4fe3613a676ec7e05af7ee9d (len 4664), read 2026-12-05. Appends window_kind, move_to_stop_points, move_status as the last column(s).
DO $g$
DECLARE cur text; n int; tail text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'v_gex_strike_walls: apply as postgres, not %', current_user; END IF;
  IF (SELECT position('EVAL_ERROR' IN prosrc) FROM pg_proc WHERE oid = 'public.expiry_window_eval(uuid)'::regprocedure) = 0 THEN
    RAISE EXCEPTION 'v_gex_strike_walls: expiry_window_eval is not the non-raising version (apply PATCH1 first); nothing done';
  END IF;
  cur := md5(pg_get_viewdef('public.v_gex_strike_walls'::regclass, true));
  IF cur <> '8135c42b4fe3613a676ec7e05af7ee9d' THEN
    RAISE EXCEPTION 'v_gex_strike_walls: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.v_gex_strike_walls AS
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
     LEFT JOIN walls_all w ON w.run_id = g.run_id AND w.symbol = g.symbol AND w.expiry_date = g.expiry_date;$v$;
  SELECT count(*), string_agg(attname, ',' ORDER BY attnum) FILTER (WHERE attnum > 22) INTO n, tail
    FROM pg_attribute WHERE attrelid = 'public.v_gex_strike_walls'::regclass AND attnum > 0 AND NOT attisdropped;
  IF n <> 25 OR tail <> 'window_kind,move_to_stop_points,move_status' THEN
    RAISE EXCEPTION 'v_gex_strike_walls: expected 25 columns ending in window_kind,move_to_stop_points,move_status, found % ending in % (rolled back)', n, tail;
  END IF;
END $g$;

-- 2. v_gex_strike_rank: live body md5 0ab189a40cd648e8cc0e8f77b55cc5f6 (len 4002), read 2026-12-05. Appends dist_move_to_stop as the last column(s).
DO $g$
DECLARE cur text; n int; tail text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'v_gex_strike_rank: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.v_gex_strike_rank'::regclass, true));
  IF cur <> '0ab189a40cd648e8cc0e8f77b55cc5f6' THEN
    RAISE EXCEPTION 'v_gex_strike_rank: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.v_gex_strike_rank AS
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
        ), scoped AS (
         SELECT g_1.run_id,
            g_1.symbol,
            g_1.ts,
            g_1.expiry_date,
            g_1.dte,
            g_1.strike,
            g_1.spot,
            g_1.gex_cr
           FROM gex_strike_snapshots g_1
             JOIN latest_run lr ON g_1.symbol = lr.symbol AND g_1.run_id = lr.run_id
        ), run_hdr AS (
         SELECT scoped.run_id,
            scoped.symbol,
            scoped.expiry_date,
            max(scoped.ts) AS ts,
            max(scoped.dte) AS dte,
            max(scoped.spot) AS spot,
            count(*) AS n_strikes,
            count(*) FILTER (WHERE scoped.gex_cr <> 0::numeric) AS n_ranked,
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
            h.n_strikes,
            h.n_ranked,
            h.iv_floor_min,
            v.atm_iv_avg AS atm_iv,
            h.spot * v.atm_iv_avg / 100.0 * sqrt(GREATEST(h.dte, 1)::numeric / 252.0) AS sigma,
            EXTRACT(epoch FROM h.ts - v.ts) / 60.0 AS atm_iv_age_min,
                CASE WHEN e.move_status = 'OK'::text THEN e.move_to_stop_points ELSE NULL::numeric END AS move_ok
           FROM run_hdr h
             LEFT JOIN LATERAL expiry_window_eval(h.run_id) e ON true
             LEFT JOIN LATERAL ( SELECT vs.ts,
                    vs.atm_iv_avg
                   FROM volatility_snapshots vs
                  WHERE vs.symbol = h.symbol AND vs.ts <= h.ts AND vs.atm_iv_avg IS NOT NULL
                  ORDER BY vs.ts DESC
                 LIMIT 1) v ON true
        ), ranked AS (
         SELECT sc.run_id,
            sc.symbol,
            sc.expiry_date,
            sc.strike,
            sc.gex_cr,
            abs(sc.gex_cr) AS abs_gex_cr,
            row_number() OVER (PARTITION BY sc.run_id, sc.symbol, sc.expiry_date ORDER BY (abs(sc.gex_cr)) DESC, sc.strike) AS strike_rank,
            abs(sc.gex_cr) / NULLIF(sum(abs(sc.gex_cr)) OVER (PARTITION BY sc.run_id, sc.symbol, sc.expiry_date), 0::numeric) AS share_of_abs,
            sum(abs(sc.gex_cr)) OVER (PARTITION BY sc.run_id, sc.symbol, sc.expiry_date ORDER BY (abs(sc.gex_cr)) DESC, sc.strike ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) / NULLIF(sum(abs(sc.gex_cr)) OVER (PARTITION BY sc.run_id, sc.symbol, sc.expiry_date), 0::numeric) AS cum_share_of_abs
           FROM scoped sc
          WHERE sc.gex_cr <> 0::numeric
        )
 SELECT r.run_id,
    r.symbol,
    r.expiry_date,
    g.ts,
    g.dte,
    g.spot,
    g.sigma,
    g.atm_iv AS atm_iv_used,
    round(g.atm_iv_age_min, 1) AS atm_iv_age_min,
    g.atm_iv_age_min IS NOT NULL AND g.atm_iv_age_min <= g.iv_floor_min AS iv_fresh,
    r.strike_rank,
    r.strike,
    r.gex_cr,
    r.abs_gex_cr,
        CASE
            WHEN r.gex_cr > 0::numeric THEN 'DAMPENING'::text
            WHEN r.gex_cr < 0::numeric THEN 'AMPLIFYING'::text
            ELSE NULL::text
        END AS side,
    r.share_of_abs,
    r.cum_share_of_abs,
    (r.strike - g.spot) / NULLIF(g.sigma, 0::numeric) AS dist_sigma,
    g.n_ranked,
    g.n_strikes,
    (r.strike - g.spot) / NULLIF(g.move_ok, 0::numeric) AS dist_move_to_stop
   FROM ranked r
     JOIN sig g ON g.run_id = r.run_id AND g.symbol = r.symbol AND g.expiry_date = r.expiry_date;$v$;
  SELECT count(*), string_agg(attname, ',' ORDER BY attnum) FILTER (WHERE attnum > 20) INTO n, tail
    FROM pg_attribute WHERE attrelid = 'public.v_gex_strike_rank'::regclass AND attnum > 0 AND NOT attisdropped;
  IF n <> 21 OR tail <> 'dist_move_to_stop' THEN
    RAISE EXCEPTION 'v_gex_strike_rank: expected 21 columns ending in dist_move_to_stop, found % ending in % (rolled back)', n, tail;
  END IF;
END $g$;

-- 3. Comments: one sentence appended to each (existing text kept).
DO $c$
DECLARE v text; old text; n int := 0; note text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'comments: apply as postgres, not %', current_user; END IF;
  FOREACH v IN ARRAY ARRAY['v_gex_strike_walls', 'v_gex_strike_rank'] LOOP
    old := COALESCE(obj_description(('public.' || v)::regclass, 'pg_class'), '');
    note := CASE v WHEN 'v_gex_strike_walls' THEN
      ' S109 H1-B (2026-12-05): last columns window_kind (FULL_DAY_SIGMA | MOVE_TO_STOP | UNAVAILABLE), move_to_stop_points, move_status. On the contract''s last day, where wall.move_to_stop.enabled.<SYMBOL> = 1, the window is band x move_to_stop_points (v_expiry_move_to_stop) and equal OI goes to the lower strike; when that window is unavailable or unstable the walls are NULL and corridor_state is UNDEFINED, with the reason in move_status: there is NO fallback to the full-day window. sigma and the *_sigma columns always carry the full-day sigma. move_to_stop_points is an approximation of the priced move, not a sigma.'
      ELSE
      ' S109 H1-B (2026-12-05): last column dist_move_to_stop = (strike - spot) / move_to_stop_points, set only on the contract''s last day when the move''s status is OK; dist_sigma is unchanged and still carries the full-day floor.' END;
    IF position('S109 H1-B' IN old) = 0 THEN
      EXECUTE format('COMMENT ON VIEW public.%I IS %L', v, old || note); n := n + 1;
    END IF;
  END LOOP;
  IF n <> 2 THEN RAISE EXCEPTION 'comments: expected to extend 2, extended % (rolled back)', n; END IF;
END $c$;

-- 4. Read-back. Expected, written before any run (md5 from the scratch rehearsal on PostgreSQL 16, where both
--    ORIGINAL bodies hashed exactly as on production):
--    v_gex_strike_rank   21 cols  529d8b8a1c50cd0e220e5bd87fb5c707  options null
--    v_gex_strike_walls  25 cols  19c976fc0eeb5a29dca0a3e002cd0c97  options null
--    acl unchanged from the 2026-12-05 read (no anon; authenticated=rm as before); has_note true on both.
SELECT c.relname,
       (SELECT count(*) FROM pg_attribute a WHERE a.attrelid = c.oid AND a.attnum > 0) AS n_cols,
       md5(pg_get_viewdef(c.oid, true)) AS md5, c.reloptions, c.relacl::text AS acl,
       position('S109 H1-B' IN obj_description(c.oid, 'pg_class')) > 0 AS has_note
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relkind = 'v' AND c.relname IN ('v_gex_strike_walls', 'v_gex_strike_rank')
 ORDER BY 1;

-- 5. AFTER: the same statement as block 0. Both hashes must equal block 0's.
SELECT 'v_gex_strike_walls' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(run_id, symbol, expiry_date, ts, dte, spot, sigma, band_used, atm_iv_used, atm_iv_ts, atm_iv_age_min, iv_floor_min_used, iv_fresh, put_wall, call_wall, put_wall_oi, call_wall_oi, put_wall_sigma, call_wall_sigma, corridor_width_sigma, corridor_state, n_eligible_strikes)::text AS r FROM public.v_gex_strike_walls) x
UNION ALL
SELECT 'v_gex_strike_rank', count(*), md5(string_agg(x.r, '|' ORDER BY x.r))
  FROM (SELECT ROW(run_id, symbol, expiry_date, ts, dte, spot, sigma, atm_iv_used, atm_iv_age_min, iv_fresh, strike_rank, strike, gex_cr, abs_gex_cr, side, share_of_abs, cum_share_of_abs, dist_sigma, n_ranked, n_strikes)::text AS r FROM public.v_gex_strike_rank) x
 ORDER BY 1;

-- 6. The new columns on the latest run. Expected on a non-expiry latest run with the switch off:
--    window_kind FULL_DAY_SIGMA, move_to_stop_points null, move_status null, both symbols; dist_move_set 0.
SELECT w.symbol, w.window_kind, w.move_to_stop_points IS NULL AS move_is_null, w.move_status,
       (SELECT count(r.dist_move_to_stop) FROM public.v_gex_strike_rank r WHERE r.symbol = w.symbol) AS dist_move_set
  FROM public.v_gex_strike_walls w ORDER BY 1;
