RUNS = """runs AS (
  SELECT m.symbol, m.run_id, m.ts, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = '{sym}' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
)"""
def q(sym): return f"""-- AM {sym}. Amendments 1 and 2 on the replay days. am1_mismatch, am2_violations and walls_without_ok must be 0.
WITH {RUNS.format(sym=sym)}, ev AS (
  SELECT r.d, r.t, e.move_status, e.run_status, e.move_to_stop_points AS mv, e.put_wall, e.call_wall,
         (SELECT max(g.spot) FROM public.gex_strike_snapshots g WHERE g.run_id = r.run_id)
           * (SELECT vs.atm_iv_avg FROM public.volatility_snapshots vs WHERE vs.symbol = r.symbol AND vs.ts <= r.ts AND vs.atm_iv_avg IS NOT NULL ORDER BY vs.ts DESC LIMIT 1)
           / 100.0 * sqrt(GREATEST((SELECT max(g.dte) FROM public.gex_strike_snapshots g WHERE g.run_id = r.run_id), 1)::numeric / 252.0) AS sigma_ind
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
), x AS (
  SELECT ev.*, CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:10' THEN 'D1 15:00-15:09' WHEN t < TIME '15:40' THEN 'L 15:10-15:39' ELSE 'Z post' END AS band
    FROM ev
)
SELECT '{sym}' AS symbol, band, COALESCE(move_status, '(null)') AS move_status, count(*) AS runs, count(DISTINCT d) AS days,
       count(*) FILTER (WHERE run_status IS NULL AND move_status IN ('OK', 'WINDOW_EMPTY', 'WINDOW_UNSTABLE', 'ANCHOR_UNSTABLE', 'MOVE_ABOVE_FULL_DAY')
                          AND (move_status = 'MOVE_ABOVE_FULL_DAY') <> (mv > sigma_ind)) AS am1_mismatch,
       count(*) FILTER (WHERE (run_status = 'LATE_EXPIRY') <> (move_status = 'LATE_EXPIRY') AND move_status <> 'EVAL_ERROR') AS am2_violations,
       count(*) FILTER (WHERE move_status <> 'OK' AND (put_wall IS NOT NULL OR call_wall IS NOT NULL)) AS walls_without_ok,
       round(max(mv / NULLIF(sigma_ind, 0)) FILTER (WHERE move_status = 'OK'), 3) AS ok_ratio_max
  FROM x GROUP BY band, COALESCE(move_status, '(null)') ORDER BY 2, 3;"""
open('/home/claude/replay/h1b_replay_amended.sql','w').write("-- pk: lane=engine; git=meridian-engine:docs/research/s109/h1b_replay/h1b_replay_amended.sql\n-- S109 (engine). Replay of the two post-replay amendments (guard, late suppression) on the same 28 days.\n-- Development evidence, not confirmation. Counts and one summary statistic only; days to 2026-11-30.\n-- Needs PATCH2 applied. One statement per block.\n\n" + "\n\n".join(q(s) for s in ('NIFTY','SENSEX')) + "\n")
