import json, hashlib, sys
src = json.load(open(sys.argv[1]))
bodies = {r['relname']: r for r in src}
SPEC = [  # view, anchor (must occur exactly once), expression, n columns before, WITH clause
 ('v_gex_pin_gross',       "\n   FROM v_gex_strike_rank_gross g\n", "public.expiry_run_status(symbol, expiry_date, max(ts))", 15, ""),
 ('v_gex_strike_pin_zone', "\n   FROM walk w\n",                    "public.expiry_run_status(symbol, expiry_date, max(ts))", 11, ""),
 ('v_gex_pin_maxpain',     "\n   FROM v_gex_max_pain mp\n",         "public.expiry_run_status(mp.symbol, mp.expiry_date, mp.ts)", 30, ""),
 ('v_pin_board',           "h.reconciled_at\n   FROM last_open l\n", "public.expiry_run_status(h.symbol, h.expiry_date, h.ts)", 25, " WITH (security_invoker = false)"),
]
out = []
for i, (v, anchor, expr, ncol, withc) in enumerate(SPEC, 1):
    r = bodies[v]; body = r['body']
    assert hashlib.md5(body.encode()).hexdigest() == r['md5'], v
    assert body.count(anchor) == 1, (v, body.count(anchor))
    assert '$v$' not in body and '$g$' not in body
    k = body.index(anchor) + (len("h.reconciled_at") if v == 'v_pin_board' else 0)
    new = body[:k] + ",\n    " + expr + " AS expiry_status" + body[k:]
    out.append(f"""-- {i}. {v}: live body md5 {r['md5']} (len {r['len']}), read 2026-12-04. Appends expiry_status as the last column.
DO $g$
DECLARE cur text; n int; last_col text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION '{v}: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.{v}'::regclass, true));
  IF cur <> '{r['md5']}' THEN
    RAISE EXCEPTION '{v}: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.{v}{withc} AS
{new}$v$;
  SELECT count(*), max(attname) FILTER (WHERE attnum = (SELECT max(attnum) FROM pg_attribute WHERE attrelid = 'public.{v}'::regclass AND attnum > 0))
    INTO n, last_col FROM pg_attribute WHERE attrelid = 'public.{v}'::regclass AND attnum > 0;
  IF n <> {ncol + 1} OR last_col <> 'expiry_status' THEN
    RAISE EXCEPTION '{v}: expected {ncol + 1} columns ending in expiry_status, found % ending in % (rolled back)', n, last_col;
  END IF;
END $g$;
""")
sys.stdout.write("\n".join(out))
