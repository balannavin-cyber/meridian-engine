import json
v = {r['relname']: r for r in json.load(open('views_t22b.json'))}
exec(open('build.py').read().split("for name, r in v.items():")[0].split("v = {")[0])  # imports only
from build import ANCH, OPTS  # noqa
NEW = {'v_dex_repriced_zero': (12207, 'ab3a08aa3f59a94daf8f71bd938c81b8'),
       'v_gex_greeks_l2_leg': (9697, '98860355c3029d9b03e940151acc64ec'),
       'v_iv_surface': (6713, '7bd5d3c7bc1a94663ecea3e2ad01fb52')}
def lit(s): return "E'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n") + "'"
hdr = """-- pk: lane=engine; git=meridian-engine:sql/2026-12-09_s110_T22b_zero_spot_guard_three_views.sql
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
"""
blocks, rb = [], []
for i, name in enumerate(['v_dex_repriced_zero', 'v_gex_greeks_l2_leg', 'v_iv_surface'], 1):
    r = v[name]; a, b = ANCH[name]; opt = OPTS.get(name, ''); nl, nm = NEW[name]
    blocks.append(f"""
-- {i}. {name}
DO $t22b$
DECLARE
  d  text := pg_get_viewdef('public.{name}'::regclass, true);
  a  text := {lit(a)};
  b  text := {lit(b)};
  n  int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b: apply as postgres, not %', current_user; END IF;
  IF length(d) <> {r['len']} OR md5(d) <> '{r['md5']}' THEN
    RAISE EXCEPTION 'T22b {name}: live view is not the one read (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  n := (length(d) - length(replace(d, a, ''))) / length(a);
  IF n <> 1 THEN RAISE EXCEPTION 'T22b {name}: anchor found % times; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.{name}{opt} AS' || replace(d, a, b);
  d := pg_get_viewdef('public.{name}'::regclass, true);
  IF length(d) <> {nl} OR md5(d) <> '{nm}' THEN
    RAISE EXCEPTION 'T22b {name}: result (length %, md5 %) is not the rehearsed {nl} {nm} (rolled back)', length(d), md5(d);
  END IF;
END $t22b$;
""")
    rb.append(f"""
-- {i}. {name}
DO $t22b_rb$
DECLARE
  d  text := pg_get_viewdef('public.{name}'::regclass, true);
  a  text := {lit(b)};
  b  text := {lit(a)};
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'T22b rollback: apply as postgres, not %', current_user; END IF;
  IF length(d) <> {nl} OR md5(d) <> '{nm}' THEN
    RAISE EXCEPTION 'T22b rollback {name}: live view is not the patched one (length %, md5 %); nothing done', length(d), md5(d);
  END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.{name}{opt} AS' || replace(d, a, b);
  d := pg_get_viewdef('public.{name}'::regclass, true);
  IF length(d) <> {r['len']} OR md5(d) <> '{r['md5']}' THEN
    RAISE EXCEPTION 'T22b rollback {name}: result is not the original (rolled back)';
  END IF;
END $t22b_rb$;
""")
tail = """
-- 4. Read-back. Expected: three rows; lengths 12207 / 9697 / 6713 and md5 ab3a08aa… / 98860355… / 7bd5d3c7…;
--    opts null / {security_invoker=false} / null; acl exactly as in 0; rows for both symbols while both latest
--    chain runs carry a positive spot (counts only, no values).
SELECT c.relname, length(pg_get_viewdef(c.oid, true)) AS len, md5(pg_get_viewdef(c.oid, true)) AS md5,
       c.reloptions::text AS opts, c.relacl::text AS acl
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relname IN ('v_dex_repriced_zero','v_gex_greeks_l2_leg','v_iv_surface') ORDER BY 1;
"""
open('2026-12-09_s110_T22b_zero_spot_guard_three_views.sql', 'w').write(hdr + "".join(blocks) + tail)
open('2026-12-09_s110_T22b_zero_spot_guard_three_views_ROLLBACK.sql', 'w').write(
    "-- pk: lane=engine; git=meridian-engine:sql/2026-12-09_s110_T22b_zero_spot_guard_three_views_ROLLBACK.sql\n"
    "-- Rollback of the T22b guard. As postgres, each block its own execution. Each refuses unless the view is the patched one.\n"
    + "".join(rb))
print("written")
