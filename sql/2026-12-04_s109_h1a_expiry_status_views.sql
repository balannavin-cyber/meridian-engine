-- pk: lane=engine; git=meridian-engine:sql/2026-12-04_s109_h1a_expiry_status_views.sql
-- S109 (engine). H1-A step 3 (expiry lane H1 FINAL v3, 4.2 and 4.6; operator ruling R1-29).
-- Appends ONE column, expiry_status, as the LAST column of the four pin reads:
--   v_gex_pin_gross, v_gex_strike_pin_zone, v_gex_pin_maxpain, v_pin_board.
-- expiry_status = public.expiry_run_status(symbol, expiry_date, ts): NULL | LATE_EXPIRY | POST_STOP | STOP_UNKNOWN.
-- Nothing else changes: every existing column keeps its name, position, type and value.
-- Method: CREATE OR REPLACE VIEW (a column added at the end), so grants, owner, comment and dependants stay;
-- nothing is dropped. v_pin_board restates WITH (security_invoker = false) because REPLACE resets view options.
-- No _1pct wrapper exists for any of the four (live read 2026-12-04); the only dependant is
-- v_gex_pin_maxpain on v_gex_strike_pin_zone, and it is one of the four.
-- Each DO block refuses unless the live body md5 equals the body read on 2026-12-04, so a second run refuses.
-- Apply as postgres, one block at a time, in order. Read-path only; no writer is touched.
-- Switch off without DDL: merdian_parameters 'expiry.status.enabled' = 0 makes the column NULL everywhere.
-- Readers need EXECUTE on expiry_run_status: merdian_ro, marketview_ro, service_role have it;
-- authenticated does NOT (by design, rule 26) and its SELECT on these views will fail from this change.

-- 0. BEFORE: row hash over the existing columns (snapshot_age_min and is_fresh of v_gex_pin_maxpain are left
--    out: they move with the clock). Keep the four hashes; block 7 is the same statement and must return the same.
SELECT 'v_gex_pin_gross' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(symbol, run_id, ts, expiry_date, dte, spot, pin_strike, pin_share, pin_gamma_legs, runnerup_strike, runnerup_share, lead_share_pts, n_ranked, n_in_set, n_oi_no_gamma)::text AS r FROM public.v_gex_pin_gross) x
UNION ALL
SELECT 'v_gex_strike_pin_zone' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(run_id, symbol, expiry_date, ts, pin_lower, pin_upper, n_strikes, total_pin_gex_cr, peak_pin_gex_cr, peak_pin_strike, tau_used)::text AS r FROM public.v_gex_strike_pin_zone) x
UNION ALL
SELECT 'v_gex_pin_maxpain' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(symbol, run_id, ts, expiry_date, dte, spot, sigma, atm_iv_used, max_pain_strike, peak_pin_strike, pin_lower, pin_upper, strike_step, gap_points, gap_strikes, gap_sigma, max_pain_spot_sigma, peak_pin_spot_sigma, max_pain_in_pin_band, max_pain_in_corridor, corridor_state, corridor_width_sigma, pin_n_strikes, tau_used, chain_n_strikes, call_oi_coverage_pct, put_oi_coverage_pct, sigma_overstated_expiry_day)::text AS r FROM public.v_gex_pin_maxpain) x
UNION ALL
SELECT 'v_pin_board' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(symbol, expiry_date, session_date_ist, ts, is_latest, run_id, dte, spot, pin_leader_strike, gamma_at_pin, runnerup_share_ratio, top5_share, top5_share_n_ranks, conc_top1_share, conc_hhi, max_pain_strike, call_wall_strike, put_wall_strike, pin_state, pin_state_reason, held_for_cycles, conviction, conviction_reason, is_fresh, reconciled_at)::text AS r FROM public.v_pin_board) x
 ORDER BY 1;

-- 1. v_gex_pin_gross: live body md5 59d5f21b2d7768a042f69998eac6fb32 (len 803), read 2026-12-04. Appends expiry_status as the last column.
DO $g$
DECLARE cur text; n int; last_col text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'v_gex_pin_gross: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.v_gex_pin_gross'::regclass, true));
  IF cur <> '59d5f21b2d7768a042f69998eac6fb32' THEN
    RAISE EXCEPTION 'v_gex_pin_gross: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.v_gex_pin_gross AS
 SELECT symbol,
    run_id,
    max(ts) AS ts,
    expiry_date,
    max(dte) AS dte,
    max(spot) AS spot,
    max(strike) FILTER (WHERE strike_rank = 1) AS pin_strike,
    max(share_of_gross) FILTER (WHERE strike_rank = 1) AS pin_share,
    max(gamma_legs) FILTER (WHERE strike_rank = 1) AS pin_gamma_legs,
    max(strike) FILTER (WHERE strike_rank = 2) AS runnerup_strike,
    max(share_of_gross) FILTER (WHERE strike_rank = 2) AS runnerup_share,
    (max(share_of_gross) FILTER (WHERE strike_rank = 1) - max(share_of_gross) FILTER (WHERE strike_rank = 2)) * 100::double precision AS lead_share_pts,
    max(n_ranked) AS n_ranked,
    max(n_in_set) AS n_in_set,
    max(n_oi_no_gamma) AS n_oi_no_gamma,
    public.expiry_run_status(symbol, expiry_date, max(ts)) AS expiry_status
   FROM v_gex_strike_rank_gross g
  WHERE strike_rank <= 2
  GROUP BY symbol, run_id, expiry_date;$v$;
  SELECT count(*), max(attname) FILTER (WHERE attnum = (SELECT max(attnum) FROM pg_attribute WHERE attrelid = 'public.v_gex_pin_gross'::regclass AND attnum > 0))
    INTO n, last_col FROM pg_attribute WHERE attrelid = 'public.v_gex_pin_gross'::regclass AND attnum > 0;
  IF n <> 16 OR last_col <> 'expiry_status' THEN
    RAISE EXCEPTION 'v_gex_pin_gross: expected 16 columns ending in expiry_status, found % ending in % (rolled back)', n, last_col;
  END IF;
END $g$;

-- 2. v_gex_strike_pin_zone: live body md5 89c9ac6aef9eb332ddd28f9062d0e21e (len 3523), read 2026-12-04. Appends expiry_status as the last column.
DO $g$
DECLARE cur text; n int; last_col text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'v_gex_strike_pin_zone: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.v_gex_strike_pin_zone'::regclass, true));
  IF cur <> '89c9ac6aef9eb332ddd28f9062d0e21e' THEN
    RAISE EXCEPTION 'v_gex_strike_pin_zone: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.v_gex_strike_pin_zone AS
 WITH RECURSIVE latest_run AS (
         SELECT s.symbol,
            lr.run_id,
            lr.ts
           FROM ( VALUES ('NIFTY'::text), ('SENSEX'::text)) s(symbol)
             CROSS JOIN LATERAL ( SELECT g.run_id,
                    g.ts
                   FROM gex_strike_snapshots g
                  WHERE g.symbol = s.symbol
                  ORDER BY g.ts DESC
                 LIMIT 1) lr
        ), scoped AS (
         SELECT g.id,
            g.run_id,
            g.symbol,
            g.ts,
            g.expiry_date,
            g.dte,
            g.strike,
            g.spot,
            g.oi_call,
            g.oi_put,
            g.gex_cr,
            g.created_at,
            g.gamma_call,
            g.gamma_put
           FROM gex_strike_snapshots g
             JOIN latest_run lr ON g.symbol = lr.symbol AND g.run_id = lr.run_id
        ), strike_step AS (
         SELECT x.run_id,
            x.symbol,
            x.expiry_date,
            min(x.diff) AS step
           FROM ( SELECT scoped.run_id,
                    scoped.symbol,
                    scoped.expiry_date,
                    scoped.strike - lag(scoped.strike) OVER (PARTITION BY scoped.run_id, scoped.symbol, scoped.expiry_date ORDER BY scoped.strike) AS diff
                   FROM scoped) x
          WHERE x.diff > 0::numeric
          GROUP BY x.run_id, x.symbol, x.expiry_date
        ), peak AS (
         SELECT DISTINCT ON (scoped.run_id, scoped.symbol, scoped.expiry_date) scoped.run_id,
            scoped.symbol,
            scoped.expiry_date,
            scoped.ts,
            scoped.spot,
            scoped.strike AS peak_strike,
            scoped.gex_cr AS peak_gex_cr,
            COALESCE(get_parameter_num('pin.tau.'::text || scoped.symbol), 0.3) AS tau
           FROM scoped
          WHERE scoped.gex_cr > 0::numeric
          ORDER BY scoped.run_id, scoped.symbol, scoped.expiry_date, scoped.gex_cr DESC, (abs(scoped.strike - scoped.spot))
        ), walk AS (
         SELECT p.run_id,
            p.symbol,
            p.expiry_date,
            p.ts,
            p.peak_strike AS strike,
            p.peak_gex_cr AS gex_cr,
            p.peak_gex_cr,
            p.tau,
            s.step,
            0 AS direction
           FROM peak p
             JOIN strike_step s USING (run_id, symbol, expiry_date)
        UNION ALL
         SELECT g.run_id,
            g.symbol,
            g.expiry_date,
            g.ts,
            g.strike,
            g.gex_cr,
            w_1.peak_gex_cr,
            w_1.tau,
            w_1.step,
                CASE
                    WHEN g.strike < w_1.strike THEN '-1'::integer
                    ELSE 1
                END AS direction
           FROM walk w_1
             JOIN scoped g ON g.run_id = w_1.run_id AND g.symbol = w_1.symbol AND g.expiry_date = w_1.expiry_date AND ((w_1.direction = ANY (ARRAY[0, '-1'::integer])) AND abs(g.strike - (w_1.strike - w_1.step)) < 0.0001 OR (w_1.direction = ANY (ARRAY[0, 1])) AND abs(g.strike - (w_1.strike + w_1.step)) < 0.0001)
          WHERE g.gex_cr > 0::numeric AND g.gex_cr >= (w_1.tau * w_1.peak_gex_cr)
        )
 SELECT run_id,
    symbol,
    expiry_date,
    max(ts) AS ts,
    min(strike) AS pin_lower,
    max(strike) AS pin_upper,
    count(*) AS n_strikes,
    sum(gex_cr) AS total_pin_gex_cr,
    max(peak_gex_cr) AS peak_pin_gex_cr,
    (array_agg(strike ORDER BY gex_cr DESC))[1] AS peak_pin_strike,
    max(tau) AS tau_used,
    public.expiry_run_status(symbol, expiry_date, max(ts)) AS expiry_status
   FROM walk w
  GROUP BY run_id, symbol, expiry_date;$v$;
  SELECT count(*), max(attname) FILTER (WHERE attnum = (SELECT max(attnum) FROM pg_attribute WHERE attrelid = 'public.v_gex_strike_pin_zone'::regclass AND attnum > 0))
    INTO n, last_col FROM pg_attribute WHERE attrelid = 'public.v_gex_strike_pin_zone'::regclass AND attnum > 0;
  IF n <> 12 OR last_col <> 'expiry_status' THEN
    RAISE EXCEPTION 'v_gex_strike_pin_zone: expected 12 columns ending in expiry_status, found % ending in % (rolled back)', n, last_col;
  END IF;
END $g$;

-- 3. v_gex_pin_maxpain: live body md5 70d32c77ff1b854581773b3b0c2afa62 (len 3026), read 2026-12-04. Appends expiry_status as the last column.
DO $g$
DECLARE cur text; n int; last_col text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'v_gex_pin_maxpain: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.v_gex_pin_maxpain'::regclass, true));
  IF cur <> '70d32c77ff1b854581773b3b0c2afa62' THEN
    RAISE EXCEPTION 'v_gex_pin_maxpain: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.v_gex_pin_maxpain AS
 WITH RECURSIVE symbols AS (
         SELECT ( SELECT min(g.symbol) AS min
                   FROM gex_strike_snapshots g) AS symbol
        UNION ALL
         SELECT ( SELECT min(g.symbol) AS min
                   FROM gex_strike_snapshots g
                  WHERE g.symbol > s.symbol) AS min
           FROM symbols s
          WHERE s.symbol IS NOT NULL
        ), latest_run AS (
         SELECT s.symbol,
            lr.ts,
            lr.run_id
           FROM symbols s
             CROSS JOIN LATERAL ( SELECT g.ts,
                    g.run_id
                   FROM gex_strike_snapshots g
                  WHERE g.symbol = s.symbol
                  ORDER BY g.ts DESC
                 LIMIT 1) lr
          WHERE s.symbol IS NOT NULL
        ), scoped AS (
         SELECT g.symbol,
            g.run_id,
            g.expiry_date,
            g.strike
           FROM gex_strike_snapshots g
             JOIN latest_run l ON l.symbol = g.symbol AND l.ts = g.ts AND l.run_id = g.run_id
        ), steps AS (
         SELECT x.symbol,
            x.run_id,
            x.expiry_date,
            min(x.d) AS strike_step
           FROM ( SELECT scoped.symbol,
                    scoped.run_id,
                    scoped.expiry_date,
                    scoped.strike - lag(scoped.strike) OVER (PARTITION BY scoped.symbol, scoped.run_id, scoped.expiry_date ORDER BY scoped.strike) AS d
                   FROM scoped) x
          WHERE x.d > 0::numeric
          GROUP BY x.symbol, x.run_id, x.expiry_date
        )
 SELECT mp.symbol,
    mp.run_id,
    mp.ts,
    mp.expiry_date,
    mp.dte,
    w.spot,
    w.sigma,
    w.atm_iv_used,
    mp.max_pain_strike,
    pz.peak_pin_strike,
    pz.pin_lower,
    pz.pin_upper,
    st.strike_step,
    mp.max_pain_strike - pz.peak_pin_strike AS gap_points,
    (mp.max_pain_strike - pz.peak_pin_strike) / st.strike_step AS gap_strikes,
    (mp.max_pain_strike - pz.peak_pin_strike) / w.sigma AS gap_sigma,
    (mp.max_pain_strike - w.spot) / w.sigma AS max_pain_spot_sigma,
    (pz.peak_pin_strike - w.spot) / w.sigma AS peak_pin_spot_sigma,
    mp.max_pain_strike >= pz.pin_lower AND mp.max_pain_strike <= pz.pin_upper AS max_pain_in_pin_band,
    mp.max_pain_strike >= w.put_wall AND mp.max_pain_strike <= w.call_wall AS max_pain_in_corridor,
    w.corridor_state,
    w.corridor_width_sigma,
    pz.n_strikes AS pin_n_strikes,
    pz.tau_used,
    mp.n_strikes AS chain_n_strikes,
    mp.call_oi_coverage_pct,
    mp.put_oi_coverage_pct,
    mp.dte = 0 AS sigma_overstated_expiry_day,
    mp.snapshot_age_min,
    mp.is_fresh,
    public.expiry_run_status(mp.symbol, mp.expiry_date, mp.ts) AS expiry_status
   FROM v_gex_max_pain mp
     JOIN v_gex_strike_pin_zone pz ON pz.symbol = mp.symbol AND pz.run_id = mp.run_id AND pz.expiry_date = mp.expiry_date AND pz.ts = mp.ts
     JOIN v_gex_strike_walls w ON w.symbol = mp.symbol AND w.run_id = mp.run_id AND w.expiry_date = mp.expiry_date AND w.ts = mp.ts
     JOIN steps st ON st.symbol = mp.symbol AND st.run_id = mp.run_id AND st.expiry_date = mp.expiry_date
  WHERE mp.side = 'MAX_PAIN'::text;$v$;
  SELECT count(*), max(attname) FILTER (WHERE attnum = (SELECT max(attnum) FROM pg_attribute WHERE attrelid = 'public.v_gex_pin_maxpain'::regclass AND attnum > 0))
    INTO n, last_col FROM pg_attribute WHERE attrelid = 'public.v_gex_pin_maxpain'::regclass AND attnum > 0;
  IF n <> 31 OR last_col <> 'expiry_status' THEN
    RAISE EXCEPTION 'v_gex_pin_maxpain: expected 31 columns ending in expiry_status, found % ending in % (rolled back)', n, last_col;
  END IF;
END $g$;

-- 4. v_pin_board: live body md5 9a827e8155e188db9ab9cd9b4fc429e0 (len 2922), read 2026-12-04. Appends expiry_status as the last column.
DO $g$
DECLARE cur text; n int; last_col text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'v_pin_board: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.v_pin_board'::regclass, true));
  IF cur <> '9a827e8155e188db9ab9cd9b4fc429e0' THEN
    RAISE EXCEPTION 'v_pin_board: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.v_pin_board WITH (security_invoker = false) AS
 WITH RECURSIVE symbols AS (
         SELECT ( SELECT min(h_1.symbol) AS min
                   FROM gex_cycle_history h_1) AS symbol
        UNION ALL
         SELECT ( SELECT min(h_1.symbol) AS min
                   FROM gex_cycle_history h_1
                  WHERE h_1.symbol > s.symbol) AS min
           FROM symbols s
          WHERE s.symbol IS NOT NULL
        ), last_open AS MATERIALIZED (
         SELECT s.symbol,
            lo.ts AS last_ts,
            lo.expiry_date AS front_expiry,
            (lo.ts AT TIME ZONE 'Asia/Kolkata'::text)::date AS session_date_ist
           FROM symbols s
             CROSS JOIN LATERAL ( SELECT h_1.ts,
                    h_1.expiry_date
                   FROM gex_cycle_history h_1
                  WHERE h_1.symbol = s.symbol AND h_1.session_gate_state = 'OPEN'::text
                  ORDER BY h_1.ts DESC, h_1.expiry_date
                 LIMIT 1) lo
          WHERE s.symbol IS NOT NULL
        )
 SELECT h.symbol,
    h.expiry_date,
    l.session_date_ist,
    h.ts,
    h.ts = l.last_ts AS is_latest,
    h.run_id,
    h.dte,
    h.spot,
    h.pin_leader_strike,
    h.gamma_at_pin,
    h.runnerup_share_ratio,
    h.top5_share,
    h.top5_share_n_ranks,
    h.conc_top1_share,
    h.conc_hhi,
    h.max_pain_strike,
    h.call_wall_strike,
    h.put_wall_strike,
    h.pin_state,
    h.pin_state_reason,
    h.held_for_cycles,
    h.conviction,
    h.conviction_reason,
    h.is_fresh,
    h.reconciled_at,
    public.expiry_run_status(h.symbol, h.expiry_date, h.ts) AS expiry_status
   FROM last_open l
     CROSS JOIN LATERAL ( SELECT x.symbol,
            x.expiry_date,
            x.ts,
            x.run_id,
            x.session_gate_state,
            x.session_gate_ticks,
            x.chain_ts,
            x.dte,
            x.spot,
            x.atm_iv,
            x.net_gex,
            x.gamma_regime,
            x.flip_level,
            x.repriced_flip_level,
            x.repriced_flip_ts,
            x.repriced_flip_source,
            x.pin_leader_strike,
            x.gamma_at_pin,
            x.runnerup_share_ratio,
            x.top5_share,
            x.top5_share_n_ranks,
            x.conc_top1_share,
            x.conc_top1_share_call,
            x.conc_top1_share_put,
            x.conc_hhi,
            x.max_pain_strike,
            x.pin_state,
            x.pin_state_reason,
            x.held_for_cycles,
            x.conviction,
            x.conviction_reason,
            x.call_wall_strike,
            x.put_wall_strike,
            x.is_fresh,
            x.snapshot_age_min,
            x.writer,
            x.writer_version,
            x.reconciled_at,
            x.reconciler_version,
            x.created_at
           FROM gex_cycle_history x
          WHERE x.symbol = l.symbol AND x.session_gate_state = 'OPEN'::text AND x.ts >= (l.session_date_ist::timestamp without time zone AT TIME ZONE 'Asia/Kolkata'::text) AND x.ts <= l.last_ts AND x.expiry_date = l.front_expiry) h;$v$;
  SELECT count(*), max(attname) FILTER (WHERE attnum = (SELECT max(attnum) FROM pg_attribute WHERE attrelid = 'public.v_pin_board'::regclass AND attnum > 0))
    INTO n, last_col FROM pg_attribute WHERE attrelid = 'public.v_pin_board'::regclass AND attnum > 0;
  IF n <> 26 OR last_col <> 'expiry_status' THEN
    RAISE EXCEPTION 'v_pin_board: expected 26 columns ending in expiry_status, found % ending in % (rolled back)', n, last_col;
  END IF;
END $g$;

-- 5. Comments: append one sentence to each of the four (the existing text is kept).
DO $c$
DECLARE v text; old text; n int := 0;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'comments: apply as postgres, not %', current_user; END IF;
  FOREACH v IN ARRAY ARRAY['v_gex_pin_gross','v_gex_strike_pin_zone','v_gex_pin_maxpain','v_pin_board'] LOOP
    old := COALESCE(obj_description(('public.' || v)::regclass, 'pg_class'), '');
    IF position('S109 H1-A' IN old) = 0 THEN
      EXECUTE format('COMMENT ON VIEW public.%I IS %L', v, old ||
        ' S109 H1-A (2026-12-04, ruling R1-29): last column expiry_status = expiry_run_status(symbol, expiry_date, ts): LATE_EXPIRY in the 30 minutes before the expiring contract stops, POST_STOP from the stop, STOP_UNKNOWN when no regime row covers the day, NULL otherwise. While it is set the strike is kept for diagnostics and is not to be shown as a pin.');
      n := n + 1;
    END IF;
  END LOOP;
  IF n <> 4 THEN RAISE EXCEPTION 'comments: expected to extend 4, extended % (rolled back)', n; END IF;
END $c$;

-- 6. Read-back. Expected, written before any run (new md5 from the scratch rehearsal on PostgreSQL 16, where the
--    four ORIGINAL bodies hashed exactly as on production):
--    v_gex_pin_gross       16 cols  2ab5fc51ac8751995fc5ed5a036bc890  options null
--    v_gex_pin_maxpain     31 cols  5db1506ebe62b24e4be4c933e207b962  options null
--    v_gex_strike_pin_zone 12 cols  4706496f9cf1528358f89c5b7240afbf  options null
--    v_pin_board           26 cols  bdfc95ace754f4070a5a737f2fe10f7a  options {security_invoker=false}
--    acl unchanged from the 2026-12-04 read; has_note true on all four.
SELECT c.relname,
       (SELECT count(*) FROM pg_attribute a WHERE a.attrelid = c.oid AND a.attnum > 0) AS n_cols,
       md5(pg_get_viewdef(c.oid, true)) AS md5, c.reloptions, c.relacl::text AS acl,
       position('S109 H1-A' IN obj_description(c.oid, 'pg_class')) > 0 AS has_note
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relkind = 'v'
   AND c.relname IN ('v_gex_pin_gross','v_gex_strike_pin_zone','v_gex_pin_maxpain','v_pin_board')
 ORDER BY 1;

-- 7. AFTER: the same statement as block 0. The four hashes must equal block 0's.
SELECT 'v_gex_pin_gross' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(symbol, run_id, ts, expiry_date, dte, spot, pin_strike, pin_share, pin_gamma_legs, runnerup_strike, runnerup_share, lead_share_pts, n_ranked, n_in_set, n_oi_no_gamma)::text AS r FROM public.v_gex_pin_gross) x
UNION ALL
SELECT 'v_gex_strike_pin_zone' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(run_id, symbol, expiry_date, ts, pin_lower, pin_upper, n_strikes, total_pin_gex_cr, peak_pin_gex_cr, peak_pin_strike, tau_used)::text AS r FROM public.v_gex_strike_pin_zone) x
UNION ALL
SELECT 'v_gex_pin_maxpain' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(symbol, run_id, ts, expiry_date, dte, spot, sigma, atm_iv_used, max_pain_strike, peak_pin_strike, pin_lower, pin_upper, strike_step, gap_points, gap_strikes, gap_sigma, max_pain_spot_sigma, peak_pin_spot_sigma, max_pain_in_pin_band, max_pain_in_corridor, corridor_state, corridor_width_sigma, pin_n_strikes, tau_used, chain_n_strikes, call_oi_coverage_pct, put_oi_coverage_pct, sigma_overstated_expiry_day)::text AS r FROM public.v_gex_pin_maxpain) x
UNION ALL
SELECT 'v_pin_board' AS view_name, count(*) AS n_rows, md5(string_agg(x.r, '|' ORDER BY x.r)) AS rows_md5
  FROM (SELECT ROW(symbol, expiry_date, session_date_ist, ts, is_latest, run_id, dte, spot, pin_leader_strike, gamma_at_pin, runnerup_share_ratio, top5_share, top5_share_n_ranks, conc_top1_share, conc_hhi, max_pain_strike, call_wall_strike, put_wall_strike, pin_state, pin_state_reason, held_for_cycles, conviction, conviction_reason, is_fresh, reconciled_at)::text AS r FROM public.v_pin_board) x
 ORDER BY 1;

-- 8. The new column on today's rows. Expected: status NULL on every row (4 Dec is no index expiry day).
SELECT 'v_gex_pin_gross' AS view_name, symbol, ts, expiry_date, pin_strike AS strike, expiry_status FROM public.v_gex_pin_gross
UNION ALL SELECT 'v_gex_strike_pin_zone', symbol, ts, expiry_date, peak_pin_strike, expiry_status FROM public.v_gex_strike_pin_zone
UNION ALL SELECT 'v_gex_pin_maxpain', symbol, ts, expiry_date, max_pain_strike, expiry_status FROM public.v_gex_pin_maxpain
UNION ALL SELECT 'v_pin_board', symbol, ts, expiry_date, pin_leader_strike, expiry_status FROM public.v_pin_board WHERE is_latest
 ORDER BY 1, 2;
