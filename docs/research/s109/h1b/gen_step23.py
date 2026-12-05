import json, hashlib, sys
src = {r['relname']: r for r in json.load(open('/mnt/user-data/uploads/5af76517-attachment.txt'))}
def once(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:60]); return s.replace(a, b)
out = []
# ---------------- v_gex_strike_walls
r = src['v_gex_strike_walls']; body = r['body']; assert hashlib.md5(body.encode()).hexdigest() == r['md5']
body = once(body, """          GROUP BY eligible.run_id, eligible.symbol, eligible.expiry_date
        )
 SELECT g.run_id,""", """          GROUP BY eligible.run_id, eligible.symbol, eligible.expiry_date
        ), mv AS (
         SELECT g_2.run_id,
            g_2.symbol,
            g_2.expiry_date,
            e.move_to_stop_points,
            e.move_status,
            e.put_wall AS mv_put_wall,
            e.call_wall AS mv_call_wall,
            e.n_eligible_strikes AS mv_n_eligible,
            COALESCE(get_parameter_num('wall.move_to_stop.enabled.'::text || g_2.symbol), 0::numeric) = 1::numeric AND g_2.expiry_date = ((g_2.ts AT TIME ZONE 'Asia/Kolkata'::text)::date) AND e.move_status IS NOT NULL AS new_path
           FROM sig g_2
             LEFT JOIN LATERAL expiry_window_eval(g_2.run_id) e ON true
        ), walls_all AS (
         SELECT m.run_id,
            m.symbol,
            m.expiry_date,
                CASE WHEN m.new_path THEN m.mv_put_wall ELSE w0.put_wall END AS put_wall,
                CASE WHEN m.new_path THEN m.mv_call_wall ELSE w0.call_wall END AS call_wall,
                CASE WHEN m.new_path THEN ( SELECT sc.oi_put FROM scoped sc WHERE sc.run_id = m.run_id AND sc.symbol = m.symbol AND sc.expiry_date = m.expiry_date AND sc.strike = m.mv_put_wall) ELSE w0.put_wall_oi END AS put_wall_oi,
                CASE WHEN m.new_path THEN ( SELECT sc.oi_call FROM scoped sc WHERE sc.run_id = m.run_id AND sc.symbol = m.symbol AND sc.expiry_date = m.expiry_date AND sc.strike = m.mv_call_wall) ELSE w0.call_wall_oi END AS call_wall_oi,
                CASE WHEN m.new_path THEN COALESCE(m.mv_n_eligible, 0)::bigint ELSE w0.n_eligible_strikes END AS n_eligible_strikes,
            m.new_path,
            m.move_to_stop_points,
            m.move_status
           FROM mv m
             LEFT JOIN walls w0 ON w0.run_id = m.run_id AND w0.symbol = m.symbol AND w0.expiry_date = m.expiry_date
        )
 SELECT g.run_id,""")
body = once(body, "     LEFT JOIN walls w ON w.run_id = g.run_id", "     LEFT JOIN walls_all w ON w.run_id = g.run_id")
body = once(body, "    COALESCE(w.n_eligible_strikes, 0::bigint) AS n_eligible_strikes\n   FROM sig g",
 """    COALESCE(w.n_eligible_strikes, 0::bigint) AS n_eligible_strikes,
        CASE
            WHEN w.new_path AND w.move_status = 'OK'::text THEN 'MOVE_TO_STOP'::text
            WHEN w.new_path THEN 'UNAVAILABLE'::text
            ELSE 'FULL_DAY_SIGMA'::text
        END AS window_kind,
    w.move_to_stop_points,
    w.move_status
   FROM sig g""")
out.append(('v_gex_strike_walls', r, body, 22, ['window_kind', 'move_to_stop_points', 'move_status']))
# ---------------- v_gex_strike_rank
r = src['v_gex_strike_rank']; body = r['body']; assert hashlib.md5(body.encode()).hexdigest() == r['md5']
body = once(body, "            EXTRACT(epoch FROM h.ts - v.ts) / 60.0 AS atm_iv_age_min\n           FROM run_hdr h",
 "            EXTRACT(epoch FROM h.ts - v.ts) / 60.0 AS atm_iv_age_min,\n                CASE WHEN e.move_status = 'OK'::text THEN e.move_to_stop_points ELSE NULL::numeric END AS move_ok\n           FROM run_hdr h\n             LEFT JOIN LATERAL expiry_window_eval(h.run_id) e ON true")
body = once(body, "    g.n_ranked,\n    g.n_strikes\n   FROM ranked r", "    g.n_ranked,\n    g.n_strikes,\n    (r.strike - g.spot) / NULLIF(g.move_ok, 0::numeric) AS dist_move_to_stop\n   FROM ranked r")
out.append(('v_gex_strike_rank', r, body, 20, ['dist_move_to_stop']))
blocks = []
for i, (v, r, new, ncol, added) in enumerate(out, 1):
    assert '$v$' not in new
    blocks.append(f"""-- {i}. {v}: live body md5 {r['md5']} (len {r['len']}), read 2026-12-05. Appends {', '.join(added)} as the last column(s).
DO $g$
DECLARE cur text; n int; tail text;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION '{v}: apply as postgres, not %', current_user; END IF;
  cur := md5(pg_get_viewdef('public.{v}'::regclass, true));
  IF cur <> '{r['md5']}' THEN
    RAISE EXCEPTION '{v}: live body md5 % is not the body this file was built from; nothing done', cur;
  END IF;
  EXECUTE $v$CREATE OR REPLACE VIEW public.{v} AS
{new}$v$;
  SELECT count(*), string_agg(attname, ',' ORDER BY attnum) FILTER (WHERE attnum > {ncol}) INTO n, tail
    FROM pg_attribute WHERE attrelid = 'public.{v}'::regclass AND attnum > 0 AND NOT attisdropped;
  IF n <> {ncol + len(added)} OR tail <> '{','.join(added)}' THEN
    RAISE EXCEPTION '{v}: expected {ncol + len(added)} columns ending in {','.join(added)}, found % ending in % (rolled back)', n, tail;
  END IF;
END $g$;
""")
open('/tmp/step23_blocks.sql', 'w').write("\n".join(blocks))
open('/tmp/step23_orig.sql', 'w').write("\n".join(f"CREATE VIEW public.{v} AS\n{r['body']}\n" for v, r, *_ in out))
print("generated", [(v, ncol) for v, r, new, ncol, added in out])
