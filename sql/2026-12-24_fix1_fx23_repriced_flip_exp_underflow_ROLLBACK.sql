-- pk: lane=fix; git=meridian-engine:sql/2026-12-24_fix1_fx23_repriced_flip_exp_underflow_ROLLBACK.sql
-- SUPERSEDED with its forward file (never applied); see sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700_ROLLBACK.sql.
-- FIX1 FX-23 rollback: the view back to exp(, then the function dropped. As postgres, out of hours.
DO $rb$
DECLARE
  d  text := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  n  int := (length(d) - length(replace(d, 'exp_or_zero(', ''))) / 12;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'FX-23 rollback: apply as postgres'; END IF;
  IF n <> 1 THEN RAISE EXCEPTION 'FX-23 rollback: exp_or_zero( found % times, expected 1; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_repriced_flip AS' || replace(d, 'exp_or_zero(', 'exp(');
  d := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  IF length(d) <> 10301 OR md5(d) <> 'aa75c0a9a5fd07043fa4f09171cb5440' THEN
    RAISE EXCEPTION 'FX-23 rollback: result is not the F2 view (length %, md5 %); rolled back', length(d), md5(d);
  END IF;
END $rb$;
DROP FUNCTION IF EXISTS public.exp_or_zero(double precision);
