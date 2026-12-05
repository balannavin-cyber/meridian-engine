-- pk: lane=engine; git=meridian-engine:sql/2026-12-05_s109_h1b_expiry_window_eval.sql
-- S109 (engine). H1-B step 1 (spec: docs/research/s109/engine_h1b_build_spec, sections 1-3).
-- Three functions and one view, nine statements, one per block, in order. Read-only; nothing here changes an
-- existing object. Rollback: DROP VIEW public.v_expiry_move_to_stop; then DROP FUNCTION for the three, newest first.
--   expiry_quote_usable(bid, ask)            the quote filter (Q1-R section 4; tick 0.05)
--   expiry_walls_for(run_id, spot, half)     OI walls among strikes within +/- half of spot; equal OI -> lower strike
--   expiry_window_eval(run_id)               the move to the stop, its anchors, the stability rules, one status
--   v_expiry_move_to_stop                    expiry_window_eval on the latest gamma run per symbol
-- SECURITY DEFINER with a fixed search_path: callers need EXECUTE only (rule 26); no caller needs a grant on
-- option_chain_snapshots. EXECUTE: merdian_ro, marketview_ro, service_role. Not PUBLIC, anon or authenticated.
-- Corrected 2026-12-05 after the first production apply: the platform's default privileges grant EXECUTE and
-- SELECT to anon and authenticated by name, so REVOKE ... FROM PUBLIC alone left them in. Statements 4 and 7 now
-- name both roles. Production was corrected by the same two REVOKEs run on their own.

-- 1.
CREATE FUNCTION public.expiry_quote_usable(p_bid numeric, p_ask numeric) RETURNS boolean
LANGUAGE sql IMMUTABLE PARALLEL SAFE
AS $f$
  SELECT COALESCE(p_bid > 0 AND p_ask >= p_bid
                  AND ((p_ask - p_bid) <= 4 * 0.05 OR (p_ask - p_bid) <= 0.05 * (p_ask + p_bid) / 2), false);
$f$;

-- 2.
CREATE FUNCTION public.expiry_walls_for(p_run_id uuid, p_spot numeric, p_half numeric,
                                        OUT put_wall numeric, OUT call_wall numeric, OUT n_eligible integer)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public
AS $f$
  SELECT (array_agg(g.strike ORDER BY g.oi_put  DESC, g.strike) FILTER (WHERE g.oi_put  > 0))[1],
         (array_agg(g.strike ORDER BY g.oi_call DESC, g.strike) FILTER (WHERE g.oi_call > 0))[1],
         count(*)::integer
    FROM public.gex_strike_snapshots g
   WHERE g.run_id = p_run_id AND p_half IS NOT NULL AND abs(g.strike - p_spot) <= p_half;
$f$;

-- 3.
CREATE FUNCTION public.expiry_window_eval(p_run_id uuid)
RETURNS TABLE (run_id uuid, symbol text, ts timestamptz, expiry_date date, spot numeric, band_used numeric,
               strike_step numeric, fwd numeric, fwd_low numeric, fwd_high numeric, n_fwd_strikes integer,
               anchor_strike numeric, anchor_low numeric, anchor_high numeric,
               move_bid numeric, move_to_stop_points numeric, move_ask numeric,
               put_wall numeric, call_wall numeric, n_eligible_strikes integer,
               move_status text, run_status text)
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = pg_catalog, public
AS $f$
DECLARE
  k_conv CONSTANT numeric := 0.798;      -- sqrt(2 / pi), as H1 section 5 writes it
  k_fwd_band CONSTANT numeric := 0.004;  -- expiry_solver.FWD_BAND
  r record; a record; c record; w_mid record; w_bid record; w_ask record; w_c record;
  cand numeric; m numeric; day_sigma numeric;
BEGIN
 BEGIN   -- inner block: any runtime error becomes the status EVAL_ERROR, never an error in a view that calls this
  SELECT g.symbol, g.expiry_date, max(g.ts) AS ts, max(g.spot) AS spot, max(g.dte) AS dte INTO r
    FROM public.gex_strike_snapshots g WHERE g.run_id = p_run_id GROUP BY g.symbol, g.expiry_date;
  IF NOT FOUND THEN RETURN; END IF;
  run_id := p_run_id; symbol := r.symbol; ts := r.ts; expiry_date := r.expiry_date; spot := r.spot;
  IF (r.ts AT TIME ZONE 'Asia/Kolkata')::date <> r.expiry_date THEN RETURN NEXT; RETURN; END IF;   -- not the last day

  run_status := public.expiry_run_status(r.symbol, r.expiry_date, r.ts);
  band_used := COALESCE(public.get_parameter_num('wall.band.' || r.symbol), 1.5);
  SELECT min(d) INTO strike_step FROM (SELECT g.strike - lag(g.strike) OVER (ORDER BY g.strike) AS d
                                         FROM public.gex_strike_snapshots g WHERE g.run_id = p_run_id) x WHERE d > 0;
  IF run_status = 'POST_STOP' THEN move_status := 'POST_STOP'; RETURN NEXT; RETURN; END IF;

  SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY q.strike + (q.cb + q.ca) / 2 - (q.pb + q.pa) / 2)::numeric,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY q.strike + q.cb - q.pa)::numeric,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY q.strike + q.ca - q.pb)::numeric,
         count(*)::integer
    INTO fwd, fwd_low, fwd_high, n_fwd_strikes
    FROM (SELECT o.strike,
                 max(o.bid) FILTER (WHERE o.option_type = 'CE') AS cb, max(o.ask) FILTER (WHERE o.option_type = 'CE') AS ca,
                 max(o.bid) FILTER (WHERE o.option_type = 'PE') AS pb, max(o.ask) FILTER (WHERE o.option_type = 'PE') AS pa
            FROM public.option_chain_snapshots o WHERE o.run_id = p_run_id GROUP BY o.strike) q
   WHERE public.expiry_quote_usable(q.cb, q.ca) AND public.expiry_quote_usable(q.pb, q.pa)
     AND abs(q.strike / r.spot - 1.0) <= k_fwd_band;
  IF n_fwd_strikes = 0 THEN move_status := 'NO_FORWARD'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN; END IF;

  SELECT s.strike INTO anchor_strike FROM (SELECT DISTINCT o.strike FROM public.option_chain_snapshots o WHERE o.run_id = p_run_id) s
   ORDER BY abs(s.strike - fwd), s.strike LIMIT 1;
  SELECT s.strike INTO anchor_low FROM (SELECT DISTINCT o.strike FROM public.option_chain_snapshots o WHERE o.run_id = p_run_id) s
   ORDER BY abs(s.strike - fwd_low), s.strike LIMIT 1;
  SELECT s.strike INTO anchor_high FROM (SELECT DISTINCT o.strike FROM public.option_chain_snapshots o WHERE o.run_id = p_run_id) s
   ORDER BY abs(s.strike - fwd_high), s.strike LIMIT 1;

  SELECT max(o.bid) FILTER (WHERE o.option_type = 'CE') AS cb, max(o.ask) FILTER (WHERE o.option_type = 'CE') AS ca,
         max(o.bid) FILTER (WHERE o.option_type = 'PE') AS pb, max(o.ask) FILTER (WHERE o.option_type = 'PE') AS pa
    INTO a FROM public.option_chain_snapshots o WHERE o.run_id = p_run_id AND o.strike = anchor_strike;
  IF NOT (public.expiry_quote_usable(a.cb, a.ca) AND public.expiry_quote_usable(a.pb, a.pa)) THEN
    move_status := 'NO_USABLE_QUOTE'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN;
  END IF;
  move_bid := (a.cb + a.pb) / k_conv;
  move_to_stop_points := ((a.cb + a.ca) / 2 + (a.pb + a.pa) / 2) / k_conv;
  move_ask := (a.ca + a.pa) / k_conv;
  IF strike_step IS NULL OR abs(anchor_strike - fwd) > strike_step THEN move_status := 'STRIKE_FAR'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN; END IF;

  -- Amendment 1 (2026-12-05, after the replay): plausibility guard against the wall view's full-day sigma.
  SELECT r.spot * v.atm_iv_avg / 100.0 * sqrt(GREATEST(r.dte, 1)::numeric / 252.0) INTO day_sigma
    FROM (SELECT vs.atm_iv_avg FROM public.volatility_snapshots vs
           WHERE vs.symbol = r.symbol AND vs.ts <= r.ts AND vs.atm_iv_avg IS NOT NULL ORDER BY vs.ts DESC LIMIT 1) v;
  IF day_sigma IS NULL OR day_sigma <= 0 THEN move_status := 'NO_DAY_SIGMA'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN; END IF;
  IF move_to_stop_points > day_sigma THEN move_status := 'MOVE_ABOVE_FULL_DAY'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN; END IF;

  SELECT * INTO w_mid FROM public.expiry_walls_for(p_run_id, r.spot, band_used * move_to_stop_points);
  SELECT * INTO w_bid FROM public.expiry_walls_for(p_run_id, r.spot, band_used * move_bid);
  SELECT * INTO w_ask FROM public.expiry_walls_for(p_run_id, r.spot, band_used * move_ask);
  n_eligible_strikes := w_mid.n_eligible;
  IF w_mid.put_wall IS NULL OR w_mid.call_wall IS NULL THEN move_status := 'WINDOW_EMPTY'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN; END IF;
  IF w_bid.put_wall IS DISTINCT FROM w_ask.put_wall OR w_bid.call_wall IS DISTINCT FROM w_ask.call_wall THEN
    move_status := 'WINDOW_UNSTABLE'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN;
  END IF;

  FOREACH cand IN ARRAY ARRAY[anchor_low, anchor_high] LOOP
    CONTINUE WHEN cand = anchor_strike;
    SELECT max(o.bid) FILTER (WHERE o.option_type = 'CE') AS cb, max(o.ask) FILTER (WHERE o.option_type = 'CE') AS ca,
           max(o.bid) FILTER (WHERE o.option_type = 'PE') AS pb, max(o.ask) FILTER (WHERE o.option_type = 'PE') AS pa
      INTO c FROM public.option_chain_snapshots o WHERE o.run_id = p_run_id AND o.strike = cand;
    IF NOT (public.expiry_quote_usable(c.cb, c.ca) AND public.expiry_quote_usable(c.pb, c.pa)) THEN
      move_status := 'ANCHOR_UNSTABLE'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN;
    END IF;
    FOREACH m IN ARRAY ARRAY[(c.cb + c.pb) / k_conv, ((c.cb + c.ca) / 2 + (c.pb + c.pa) / 2) / k_conv, (c.ca + c.pa) / k_conv] LOOP
      SELECT * INTO w_c FROM public.expiry_walls_for(p_run_id, r.spot, band_used * m);
      IF w_c.put_wall IS DISTINCT FROM w_mid.put_wall OR w_c.call_wall IS DISTINCT FROM w_mid.call_wall THEN
        move_status := 'ANCHOR_UNSTABLE'; IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; RETURN NEXT; RETURN;
      END IF;
    END LOOP;
  END LOOP;

  move_status := 'OK'; put_wall := w_mid.put_wall; call_wall := w_mid.call_wall;
  IF run_status = 'LATE_EXPIRY' THEN move_status := 'LATE_EXPIRY'; put_wall := NULL; call_wall := NULL; END IF; 
  RETURN NEXT;
 EXCEPTION WHEN OTHERS THEN
  run_id := p_run_id; put_wall := NULL; call_wall := NULL; n_eligible_strikes := NULL;
  move_bid := NULL; move_to_stop_points := NULL; move_ask := NULL;
  move_status := 'EVAL_ERROR';
  RETURN NEXT;
 END;
END
$f$;

-- 4.
REVOKE ALL ON FUNCTION public.expiry_quote_usable(numeric, numeric), public.expiry_walls_for(uuid, numeric, numeric), public.expiry_window_eval(uuid) FROM PUBLIC, anon, authenticated;

-- 5.
GRANT EXECUTE ON FUNCTION public.expiry_quote_usable(numeric, numeric), public.expiry_walls_for(uuid, numeric, numeric), public.expiry_window_eval(uuid) TO merdian_ro, marketview_ro, service_role;

-- 6. The latest gamma run per symbol (ADR-021 scoping, lateral form). Owner-rights view: readers need SELECT here
-- and EXECUTE on expiry_window_eval, and no grant on the tables underneath.
CREATE VIEW public.v_expiry_move_to_stop AS
 SELECT e.run_id, e.symbol, e.ts, e.expiry_date, e.spot, e.band_used, e.strike_step, e.fwd, e.fwd_low, e.fwd_high,
        e.n_fwd_strikes, e.anchor_strike, e.anchor_low, e.anchor_high, e.move_bid, e.move_to_stop_points, e.move_ask,
        e.put_wall, e.call_wall, e.n_eligible_strikes, e.move_status, e.run_status
   FROM (VALUES ('NIFTY'::text), ('SENSEX'::text)) s(symbol)
  CROSS JOIN LATERAL (SELECT g.run_id FROM public.gex_strike_snapshots g
                       WHERE g.symbol = s.symbol ORDER BY g.ts DESC LIMIT 1) lr
  CROSS JOIN LATERAL public.expiry_window_eval(lr.run_id) e;

-- 7.
REVOKE ALL ON public.v_expiry_move_to_stop FROM PUBLIC, anon, authenticated;

-- 8.
GRANT SELECT ON public.v_expiry_move_to_stop TO merdian_ro, marketview_ro, service_role;
-- 9.
COMMENT ON VIEW public.v_expiry_move_to_stop IS
  'S109 / H1-B step 1 (hand-off H1 FINAL v3 section 5; consultant rulings 2026-12-05). One row per symbol for the latest gamma run. On the front contract''s last day: move_to_stop_points = (call mid + put mid at the strike nearest the parity forward) / 0.798, in index points, from usable quotes of option_chain_snapshots (bid > 0, ask >= bid, spread <= 4 ticks or <= 5 pct of mid). An approximation of the priced move to the stop: NOT a sigma, NOT a forecast, NOT an annualised volatility. move_status: OK | POST_STOP | NO_FORWARD | NO_USABLE_QUOTE | STRIKE_FAR | WINDOW_EMPTY | WINDOW_UNSTABLE | ANCHOR_UNSTABLE | MOVE_ABOVE_FULL_DAY | NO_DAY_SIGMA | LATE_EXPIRY (within 30 minutes of the stop: no window is returned, whatever the checks said) | EVAL_ERROR (the evaluation raised; never propagated); NULL on any other day. put_wall / call_wall are returned only when OK: largest OI within band x move of spot, equal OI to the lower strike, and unchanged when the legs are priced at bid or at ask and when the forward is taken at its lowest or highest admissible value. Limit: every leg of a run carries one stamp, so quotes cannot be shown to be simultaneous or fresh. This view switches nothing: v_gex_strike_walls is unchanged by it.';

-- 10. Read-back. Expected: 3 functions, all security definer except expiry_quote_usable; EXECUTE for merdian_ro,
--     marketview_ro, service_role only; the view present with SELECT for the same three.
SELECT p.proname AS object, p.prosecdef AS security_definer, p.proacl::text AS acl
  FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
 WHERE n.nspname = 'public' AND p.proname IN ('expiry_quote_usable', 'expiry_walls_for', 'expiry_window_eval')
UNION ALL
SELECT c.relname, NULL, c.relacl::text FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relname = 'v_expiry_move_to_stop'
 ORDER BY 1;
