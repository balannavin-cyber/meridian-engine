-- pk: lane=fix; git=meridian-engine:sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700.sql
-- FIX1 FX-23b (fix lane, drafted 2026-12-24 after the engine review of FX-23). NOT APPLIED until the engine's decision
-- note is filed. Operator applies OUT OF HOURS (target: before Mon 2026-12-28 12:00 IST; Fri 25 Dec is the window), as
-- postgres, in the SQL editor, one numbered statement per run. Replaces the FX-23 file (cut-off -745), never applied.
--
-- Incident: 2026-12-23, six cycles 14:25-15:35 IST, write_gex_cycle_history_local.py DATA_ERROR for NIFTY and SENSEX,
-- "value out of range: underflow" (22003); six gex_cycle_history rows lost per index (engine access addendum 31).
-- Cause: v_gex_repriced_flip, exp(-0.5 * power(d1, 2)) in double precision in the 201-point sweep. PostgreSQL raises
-- 22003 when a double result is exactly 0 from non-zero inputs: in exp() below about -745.13, and ALSO in the division
-- and multiplication that follow it in the same expression. Engine measurement (scratch PostgreSQL 16, the view's full
-- expression, s 85000, sigma 0.10, t 1/365, oi 100000): arguments -739 to -745 raise even when exp() itself does not.
--
-- Change: public.exp_or_zero(x) = exp(x) for x >= -700, else 0; the view's single exp( becomes exp_or_zero(.
-- exp(-700) is about 9.9e-305, so after the division by sqrt(2 pi) and by s * sigma * sqrt(t) the term stays non-zero
-- for any denominator below about 1e19, and the multiplications that follow cannot reach 0.
-- What changes, stated exactly: a leg's Gaussian term whose argument lies below -700 (each such term below 1e-304)
-- becomes 0. Every term at or above -700 is bit-for-bit exp()'s. No other token changes.
-- Evidence (fix lane scratch PostgreSQL 16, tests/fx23b_exp_cutoff700_rehearsal.sql): every integer argument -700 to
-- -760 through the full expression returns (61 of 61); the engine's grid 0 to -2000 in 0.1 steps with s 90000,
-- sigma 5, t 0.2, oi 1 returns (20001 of 20001); the -745 version raises inside that band; a two-symbol reduced view
-- raises before and returns both symbols after, the other symbol bit-for-bit unchanged.
-- Parity on stored runs: scripts/fx23_parity_repriced_flip.py compares the live view with this change, each scoped to
-- one stored chain run (backfill_cycle scoping), on NIFTY free days; flip and status must be equal on every run.
-- Precondition: the live view is the F2 result (length 10301, md5 aa75c0a9a5fd07043fa4f09171cb5440; re-read
-- 2026-12-24 ~06:55 IST). Otherwise statement 2 refuses and nothing changes.
-- Rollback: sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700_ROLLBACK.sql.

-- 1. The function.
CREATE OR REPLACE FUNCTION public.exp_or_zero(x double precision) RETURNS double precision
  LANGUAGE sql IMMUTABLE PARALLEL SAFE
  AS $$ SELECT CASE WHEN x < -700.0 THEN 0::double precision ELSE exp(x) END $$;
COMMENT ON FUNCTION public.exp_or_zero(double precision) IS
'FIX1 FX-23b (2026-12-24): exp(x) for x >= -700, else 0. PostgreSQL raises 22003 "value out of range: underflow" when a double result is exactly 0 from non-zero inputs, in exp() below about -745 and in a division or multiplication that follows it; exp(-700) is about 9.9e-305, which leaves room for those. Bit-for-bit exp(x) for x >= -700. Used by v_gex_repriced_flip.';
REVOKE ALL ON FUNCTION public.exp_or_zero(double precision) FROM PUBLIC;
DO $g$ BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN
    EXECUTE 'REVOKE ALL ON FUNCTION public.exp_or_zero(double precision) FROM anon';
  END IF;
END $g$;
-- The view's readers need EXECUTE (a function in a view runs with the reading role's rights): the view's ACL of
-- 2026-12-07 is authenticated, service_role, merdian_ro, marketview_ro.
GRANT EXECUTE ON FUNCTION public.exp_or_zero(double precision) TO authenticated, service_role, merdian_ro, marketview_ro;

-- 2. The view (ONE DO block; refuses unless the live view is the F2 result and exp( occurs exactly once).
DO $fx23b$
DECLARE
  d  text := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  n  int;
  d2 text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'FX-23b: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 10301 OR md5(d) <> 'aa75c0a9a5fd07043fa4f09171cb5440' THEN
    RAISE EXCEPTION 'FX-23b: live view is not the F2 result (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, 'exp(', ''))) / 4;
  IF n <> 1 THEN RAISE EXCEPTION 'FX-23b: exp( found % times, expected 1; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_repriced_flip AS' || replace(d, 'exp(', 'public.exp_or_zero(');
  d2 := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  IF position('exp(' in d2) > 0 OR (length(d2) - length(replace(d2, 'exp_or_zero(', ''))) / 12 <> 1
     OR length(d2) <> length(d) + 8 THEN
    RAISE EXCEPTION 'FX-23b: result is not the one-token change (length %, rolled back)', length(d2);
  END IF;
END $fx23b$;

-- 3. Read-back (one statement). Expected: length 10309; n_exp_or_zero 1; opts and acl as before
--    ({postgres=arwdDxtm/postgres,authenticated=rm/postgres,service_role=arwdDxtm/postgres,merdian_ro=r/postgres,marketview_ro=r/postgres});
--    rows_now is a count only (no value read). Out of hours.
SELECT length(d) AS len, md5(d) AS md5,
       (length(d) - length(replace(d, 'exp_or_zero(', ''))) / 12 AS n_exp_or_zero,
       (SELECT reloptions FROM pg_class WHERE oid = 'public.v_gex_repriced_flip'::regclass) AS opts,
       (SELECT relacl::text FROM pg_class WHERE oid = 'public.v_gex_repriced_flip'::regclass) AS acl,
       (SELECT count(*) FROM public.v_gex_repriced_flip) AS rows_now
  FROM (SELECT pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true) AS d) v;
