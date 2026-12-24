-- pk: lane=fix; git=meridian-engine:sql/2026-12-24_fix1_fx23_repriced_flip_exp_underflow.sql
-- SUPERSEDED, DO NOT APPLY (engine review 2026-12-24, claude/engine_review_FX23_repriced_flip_underflow_2026-12-24.md):
-- a cut-off at -745 leaves a band (about -739 to -745) where the division after exp() underflows to exactly 0 and
-- raises 22003. Replaced by sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700.sql.
-- FIX1 FX-23 (fix lane, drafted 2026-12-24). NOT APPLIED. Engine files the decision note; operator applies OUT OF HOURS,
-- as postgres, in the SQL editor, one numbered statement per run.
--
-- Incident: Wed 2026-12-23, cycles 14:25, 14:35, 14:50, 15:20, 15:25 and 15:35 IST: write_gex_cycle_history_local.py
-- ended DATA_ERROR for NIFTY and SENSEX with "value out of range: underflow" (22003). Six gex_cycle_history rows per
-- index were lost. Engine access addendum 31.
-- Cause, by code read: v_gex_repriced_flip is the only relation build_row reads that calls exp(). Its sweep evaluates
-- exp(-0.5 * d1^2) in double precision for every leg at 201 spot points (+/-10 pct). PostgreSQL raises 22003 when the
-- double result is exactly 0, i.e. for an argument below about -745.13 (|d1| above about 38.6). With little time to
-- expiry, a far strike and a low IV, d1 reaches that (23 Dec afternoon, SENSEX expiring 24 Dec). The view computes
-- every symbol before the symbol filter is applied (see F2's note of 2026-12-07), so NIFTY's read failed as well.
-- Measured on PostgreSQL 16 (fix lane scratch, 2026-12-24): exp(-745) = 5e-324; exp(-746) raises
-- "value out of range: underflow"; values down to -745 return subnormals and do not raise.
--
-- Change: one function and one token. public.exp_or_zero(x) = exp(x) for x >= -745, else 0. The view's single exp(
-- becomes exp_or_zero(. For every argument at or above -745 the value is bit-for-bit exp's (checked over
-- 0 to -745 in 0.01 steps: 0 mismatches), so every row the view returned before is returned unchanged; the only
-- change is that a leg whose Gaussian term is below 5e-324 contributes 0 instead of raising. Columns, grants on the
-- view, comment and options are unchanged.
-- Rehearsal (scratch, a reduced view of the same expression): before, the all-symbol read raised 22003; after, it
-- returned both symbols, the far leg contributing 0, and the other symbol's value was identical bit for bit.
-- tests/fx23_exp_or_zero_rehearsal.sql reproduces it on any scratch PostgreSQL 12+.
-- Precondition: the live view is the F2 result (length 10301, md5 aa75c0a9a5fd07043fa4f09171cb5440, 7 Dec).
-- If not, statement 2 refuses and nothing changes; the engine re-reads the definition first.
-- Rollback: sql/2026-12-24_fix1_fx23_repriced_flip_exp_underflow_ROLLBACK.sql.

-- 1. The function.
CREATE OR REPLACE FUNCTION public.exp_or_zero(x double precision) RETURNS double precision
  LANGUAGE sql IMMUTABLE PARALLEL SAFE
  AS $$ SELECT CASE WHEN x < -745.0 THEN 0::double precision ELSE exp(x) END $$;
COMMENT ON FUNCTION public.exp_or_zero(double precision) IS
'FIX1 FX-23 (2026-12-24): exp(x) for x >= -745, else 0. PostgreSQL raises 22003 "value out of range: underflow" when exp of a double is exactly 0 (x below about -745.13); a Gaussian weight that small is 0 for every use in this project. Bit-for-bit equal to exp(x) for x >= -745. Used by v_gex_repriced_flip.';
REVOKE ALL ON FUNCTION public.exp_or_zero(double precision) FROM PUBLIC;
DO $g$ BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN
    EXECUTE 'REVOKE ALL ON FUNCTION public.exp_or_zero(double precision) FROM anon';
  END IF;
END $g$;
-- The view's readers need EXECUTE (a function in a view runs with the reading role's rights). Same roles as the
-- view's ACL read on 2026-12-07: authenticated, service_role, merdian_ro, marketview_ro.
GRANT EXECUTE ON FUNCTION public.exp_or_zero(double precision) TO authenticated, service_role, merdian_ro, marketview_ro;

-- 2. The view (ONE DO block; refuses unless the live view is the F2 result and exp( occurs exactly once).
DO $fx23$
DECLARE
  d  text := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  n  int;
  d2 text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'FX-23: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 10301 OR md5(d) <> 'aa75c0a9a5fd07043fa4f09171cb5440' THEN
    RAISE EXCEPTION 'FX-23: live view is not the F2 result (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, 'exp(', ''))) / 4;
  IF n <> 1 THEN RAISE EXCEPTION 'FX-23: exp( found % times, expected 1; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_repriced_flip AS' || replace(d, 'exp(', 'public.exp_or_zero(');
  d2 := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  IF position('exp(' in d2) > 0 OR (length(d2) - length(replace(d2, 'exp_or_zero(', ''))) / 12 <> 1
     OR length(d2) <> length(d) + 8 THEN
    RAISE EXCEPTION 'FX-23: result is not the one-token change (length %, rolled back)', length(d2);
  END IF;
END $fx23$;

-- 3. Read-back (one statement). Expected: length 10309; exp_or_zero once; opts and acl as before
--    ({postgres=arwdDxtm/postgres,authenticated=rm/postgres,service_role=arwdDxtm/postgres,merdian_ro=r/postgres,marketview_ro=r/postgres}).
--    rows_now counts rows only (no value is read); run it out of hours.
SELECT length(d) AS len, md5(d) AS md5,
       (length(d) - length(replace(d, 'exp_or_zero(', ''))) / 12 AS n_exp_or_zero,
       (SELECT reloptions FROM pg_class WHERE oid = 'public.v_gex_repriced_flip'::regclass) AS opts,
       (SELECT relacl::text FROM pg_class WHERE oid = 'public.v_gex_repriced_flip'::regclass) AS acl,
       (SELECT count(*) FROM public.v_gex_repriced_flip) AS rows_now
  FROM (SELECT pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true) AS d) v;
