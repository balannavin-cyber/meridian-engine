-- pk: lane=engine; git=meridian-engine:sql/2026-12-09_s110_T22b_zero_spot_guard_three_views_ROLLBACK.sql
-- Rollback of the T22b guard. As postgres, each block its own execution. Each refuses unless the view is the patched one.

-- 1. v_dex_repriced_zero
DO $t22b_rb$
DECLARE
  d  text := pg_get_viewdef('public.v_dex_repriced_zero'::regclass, true);
  a  text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n         HAVING max(s.spot) > 0::numeric\n        ), legs AS (';
  b  text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n        ), legs AS (';
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b rollback: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 12207 OR md5(d) <> 'ab3a08aa3f59a94daf8f71bd938c81b8' THEN
    RAISE EXCEPTION 'T22b rollback v_dex_repriced_zero: live view is not the patched one (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_dex_repriced_zero AS' || replace(d, a, b);
  d := pg_get_viewdef('public.v_dex_repriced_zero'::regclass, true);
  IF length(d) <> 12166 OR md5(d) <> 'e87300044ce9423c992c52bc23a9f1f4' THEN
    RAISE EXCEPTION 'T22b rollback v_dex_repriced_zero: result is not the original (rolled back)';
  END IF;
END $t22b_rb$;

-- 2. v_gex_greeks_l2_leg
DO $t22b_rb$
DECLARE
  d  text := pg_get_viewdef('public.v_gex_greeks_l2_leg'::regclass, true);
  a  text := E'          GROUP BY s.symbol, s.ts, s.expiry_date\n         HAVING max(s.spot) > 0::numeric\n        ), gate AS MATERIALIZED (';
  b  text := E'          GROUP BY s.symbol, s.ts, s.expiry_date\n        ), gate AS MATERIALIZED (';
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b rollback: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 9697 OR md5(d) <> '98860355c3029d9b03e940151acc64ec' THEN
    RAISE EXCEPTION 'T22b rollback v_gex_greeks_l2_leg: live view is not the patched one (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_greeks_l2_leg WITH (security_invoker=false) AS' || replace(d, a, b);
  d := pg_get_viewdef('public.v_gex_greeks_l2_leg'::regclass, true);
  IF length(d) <> 9656 OR md5(d) <> '838ad0a62dd638068e80a43b716597ba' THEN
    RAISE EXCEPTION 'T22b rollback v_gex_greeks_l2_leg: result is not the original (rolled back)';
  END IF;
END $t22b_rb$;

-- 3. v_iv_surface
DO $t22b_rb$
DECLARE
  d  text := pg_get_viewdef('public.v_iv_surface'::regclass, true);
  a  text := E'          GROUP BY p_1.symbol, p_1.ts, p_1.expiry_date, p_1.leg\n         HAVING max(p_1.spot) > 0::numeric\n        ), atm AS (';
  b  text := E'          GROUP BY p_1.symbol, p_1.ts, p_1.expiry_date, p_1.leg\n        ), atm AS (';
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b rollback: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 6713 OR md5(d) <> '7bd5d3c7bc1a94663ecea3e2ad01fb52' THEN
    RAISE EXCEPTION 'T22b rollback v_iv_surface: live view is not the patched one (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_iv_surface AS' || replace(d, a, b);
  d := pg_get_viewdef('public.v_iv_surface'::regclass, true);
  IF length(d) <> 6670 OR md5(d) <> '37dc03000124b96f54733802b261e7c2' THEN
    RAISE EXCEPTION 'T22b rollback v_iv_surface: result is not the original (rolled back)';
  END IF;
END $t22b_rb$;
