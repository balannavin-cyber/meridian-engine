-- pk: lane=engine; git=meridian-engine:sql/2026-12-07_s110_F2_v_gex_repriced_flip_spot_guard_ROLLBACK.sql
-- S110 F2 rollback: removes the one HAVING line, restoring length 10260 / md5 58ad6ba8f366c52a8e71b4ac1ea66864.
DO $r2$
DECLARE
  d   text := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  b   text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n         HAVING max(s.spot) > 0::numeric\n        ), legs AS (';
  a   text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n        ), legs AS (';
  d2  text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'F2 rollback: apply as postgres, not %', current_user; END IF;
  IF md5(d) <> 'aa75c0a9a5fd07043fa4f09171cb5440' THEN RAISE EXCEPTION 'F2 rollback: live md5 % is not the F2 view; nothing done', md5(d); END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_repriced_flip AS' || replace(d, b, a);
  d2 := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  IF md5(d2) <> '58ad6ba8f366c52a8e71b4ac1ea66864' THEN RAISE EXCEPTION 'F2 rollback: result md5 % (rolled back)', md5(d2); END IF;
END $r2$;
