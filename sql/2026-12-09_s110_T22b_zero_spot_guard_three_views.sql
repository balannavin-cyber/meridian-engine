-- pk: lane=engine; git=meridian-engine:sql/2026-12-09_s110_T22b_zero_spot_guard_three_views.sql
-- S110 (engine) T22b / hub H7: the F2 guard (HAVING max(spot) > 0 on hdr) on three more latest-run views. Approved as
-- part of F1/F2 follow-up (operator 2026-12-07 "Approved to 1 & 2"; hub tracker H7). On 2026-12-07 the SENSEX chain
-- run carried spot 0.0; these views divide by spot, so a read raised "division by zero":
--   v_dex_repriced_zero  : for BOTH symbols, even a NIFTY-only read (rehearsed);
--   v_gex_greeks_l2_leg, v_iv_surface : for any read that includes the zero-spot symbol (rehearsed).
-- Change: one HAVING line per view; a symbol whose latest run has no positive spot has NO row (fail to absent,
-- ADR-023); the other symbol is unchanged. Columns, grants, comments unchanged; security_invoker=false restated on
-- v_gex_greeks_l2_leg (CREATE OR REPLACE resets view options). With good data each new view equals the old one
-- (EXCEPT ALL both ways 0/0 on scratch). Scratch reproduced the live bodies byte for byte (md5 equal) on PG 16.
-- Apply as postgres in the SQL editor, after 15:40 IST, statement 0 first, then 1, 2, 3 (each its own execution),
-- then 4. Each DO block refuses unless the live body is the one read 2026-12-09 10:12 IST, the anchor occurs once,
-- and the result's md5 equals the rehearsed one. Rollback: the _ROLLBACK.sql file beside this one.

-- 0. Before: grants and options, to compare with 4.
SELECT c.relname, c.reloptions::text AS opts, c.relacl::text AS acl FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relname IN ('v_dex_repriced_zero','v_gex_greeks_l2_leg','v_iv_surface') ORDER BY 1;

-- 1. v_dex_repriced_zero
DO $t22b$
DECLARE
  d  text := pg_get_viewdef('public.v_dex_repriced_zero'::regclass, true);
  a  text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n        ), legs AS (';
  b  text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n         HAVING max(s.spot) > 0::numeric\n        ), legs AS (';
  n  int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 12166 OR md5(d) <> 'e87300044ce9423c992c52bc23a9f1f4' THEN
    RAISE EXCEPTION 'T22b v_dex_repriced_zero: live view is not the one read (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, a, ''))) / length(a);
  IF n <> 1 THEN RAISE EXCEPTION 'T22b v_dex_repriced_zero: anchor found % times; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_dex_repriced_zero AS' || replace(d, a, b);
  d := pg_get_viewdef('public.v_dex_repriced_zero'::regclass, true);
  IF length(d) <> 12207 OR md5(d) <> 'ab3a08aa3f59a94daf8f71bd938c81b8' THEN
    RAISE EXCEPTION 'T22b v_dex_repriced_zero: result (length %, md5 %) is not the rehearsed 12207 ab3a08aa3f59a94daf8f71bd938c81b8 (rolled back)', length(d), md5(d);
  END IF;
END $t22b$;

-- 2. v_gex_greeks_l2_leg
DO $t22b$
DECLARE
  d  text := pg_get_viewdef('public.v_gex_greeks_l2_leg'::regclass, true);
  a  text := E'          GROUP BY s.symbol, s.ts, s.expiry_date\n        ), gate AS MATERIALIZED (';
  b  text := E'          GROUP BY s.symbol, s.ts, s.expiry_date\n         HAVING max(s.spot) > 0::numeric\n        ), gate AS MATERIALIZED (';
  n  int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 9656 OR md5(d) <> '838ad0a62dd638068e80a43b716597ba' THEN
    RAISE EXCEPTION 'T22b v_gex_greeks_l2_leg: live view is not the one read (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, a, ''))) / length(a);
  IF n <> 1 THEN RAISE EXCEPTION 'T22b v_gex_greeks_l2_leg: anchor found % times; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_greeks_l2_leg WITH (security_invoker=false) AS' || replace(d, a, b);
  d := pg_get_viewdef('public.v_gex_greeks_l2_leg'::regclass, true);
  IF length(d) <> 9697 OR md5(d) <> '98860355c3029d9b03e940151acc64ec' THEN
    RAISE EXCEPTION 'T22b v_gex_greeks_l2_leg: result (length %, md5 %) is not the rehearsed 9697 98860355c3029d9b03e940151acc64ec (rolled back)', length(d), md5(d);
  END IF;
END $t22b$;

-- 3. v_iv_surface
DO $t22b$
DECLARE
  d  text := pg_get_viewdef('public.v_iv_surface'::regclass, true);
  a  text := E'          GROUP BY p_1.symbol, p_1.ts, p_1.expiry_date, p_1.leg\n        ), atm AS (';
  b  text := E'          GROUP BY p_1.symbol, p_1.ts, p_1.expiry_date, p_1.leg\n         HAVING max(p_1.spot) > 0::numeric\n        ), atm AS (';
  n  int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 6670 OR md5(d) <> '37dc03000124b96f54733802b261e7c2' THEN
    RAISE EXCEPTION 'T22b v_iv_surface: live view is not the one read (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, a, ''))) / length(a);
  IF n <> 1 THEN RAISE EXCEPTION 'T22b v_iv_surface: anchor found % times; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_iv_surface AS' || replace(d, a, b);
  d := pg_get_viewdef('public.v_iv_surface'::regclass, true);
  IF length(d) <> 6713 OR md5(d) <> '7bd5d3c7bc1a94663ecea3e2ad01fb52' THEN
    RAISE EXCEPTION 'T22b v_iv_surface: result (length %, md5 %) is not the rehearsed 6713 7bd5d3c7bc1a94663ecea3e2ad01fb52 (rolled back)', length(d), md5(d);
  END IF;
END $t22b$;

-- 4. Read-back. Expected: three rows; lengths 12207 / 9697 / 6713 and md5 ab3a08aa… / 98860355… / 7bd5d3c7…;
--    opts null / {security_invoker=false} / null; acl exactly as in 0; rows for both symbols while both latest
--    chain runs carry a positive spot (counts only, no values).
SELECT c.relname, length(pg_get_viewdef(c.oid, true)) AS len, md5(pg_get_viewdef(c.oid, true)) AS md5,
       c.reloptions::text AS opts, c.relacl::text AS acl
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relname IN ('v_dex_repriced_zero','v_gex_greeks_l2_leg','v_iv_surface') ORDER BY 1;
