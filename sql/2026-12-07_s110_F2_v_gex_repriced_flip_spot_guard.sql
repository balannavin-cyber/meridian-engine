-- pk: lane=engine; git=meridian-engine:sql/2026-12-07_s110_F2_v_gex_repriced_flip_spot_guard.sql
-- S110 (engine). F2, approved by the operator 2026-12-07 16:40 IST. TD-S110-NEW-2.
-- On 2026-12-07 15:05 and 15:15-15:30 IST the latest SENSEX chain run carried spot 0.0 on every leg. This view
-- computes every symbol's latest run and divides by that spot (legs: abs(strike - spot) / spot), so it raised
-- "division by zero" for BOTH symbols and the NIFTY history writer lost five rows. Change: one line, HAVING
-- max(s.spot) > 0 on hdr, so a symbol whose latest chain run has no positive spot has NO row (fail to absent,
-- ADR-023) and the other symbol is unaffected. Columns, grants, comment and view options unchanged; no dependents.
-- Apply as postgres in the SQL editor. Statement 1 is ONE DO block: it refuses unless the live view is the one
-- read on 2026-12-07 16:52 IST (length 10260, md5 58ad6ba8f366c52a8e71b4ac1ea66864, retail_compute_contract.md s8)
-- and the anchor occurs exactly once, then checks the result's md5 before it commits.
-- Rollback: sql/2026-12-07_s110_F2_v_gex_repriced_flip_spot_guard_ROLLBACK.sql (the same shape, in reverse).

-- 1.
DO $f2$
DECLARE
  d   text := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  a   text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n        ), legs AS (';
  b   text := E'          GROUP BY s.symbol, s.ts, s.front_expiry\n         HAVING max(s.spot) > 0::numeric\n        ), legs AS (';
  n   int;
  d2  text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'F2: apply as postgres, not %', current_user; END IF;
  IF length(d) <> 10260 OR md5(d) <> '58ad6ba8f366c52a8e71b4ac1ea66864' THEN
    RAISE EXCEPTION 'F2: live view is not the one read (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, a, ''))) / length(a);
  IF n <> 1 THEN RAISE EXCEPTION 'F2: anchor found % times, expected 1; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_gex_repriced_flip AS' || replace(d, a, b);
  d2 := pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true);
  IF md5(d2) <> 'aa75c0a9a5fd07043fa4f09171cb5440' THEN
    RAISE EXCEPTION 'F2: result md5 % is not the rehearsed aa75c0a9a5fd07043fa4f09171cb5440 (rolled back)', md5(d2);
  END IF;
END $f2$;

-- 2. Read-back. Expected, from the scratch rehearsal: length 10301, md5 aa75c0a9a5fd07043fa4f09171cb5440, opts null, the same acl as before
--    ({postgres=arwdDxtm/postgres,authenticated=rm/postgres,service_role=arwdDxtm/postgres,merdian_ro=r/postgres,marketview_ro=r/postgres}),
--    two rows (NIFTY, SENSEX) while both latest chain runs carry a positive spot.
SELECT length(d) AS len, md5(d) AS md5,
       (SELECT reloptions FROM pg_class WHERE oid = 'public.v_gex_repriced_flip'::regclass) AS opts,
       (SELECT relacl::text FROM pg_class WHERE oid = 'public.v_gex_repriced_flip'::regclass) AS acl,
       (SELECT count(*) FROM public.v_gex_repriced_flip) AS rows_now
  FROM (SELECT pg_get_viewdef('public.v_gex_repriced_flip'::regclass, true) AS d) v;
