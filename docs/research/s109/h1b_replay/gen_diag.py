RUNS = """runs AS (
  SELECT m.symbol, m.run_id, (m.ts AT TIME ZONE 'Asia/Kolkata')::date AS d, (m.ts AT TIME ZONE 'Asia/Kolkata')::time AS t
    FROM public.gamma_metrics m
   WHERE m.symbol = '{sym}' AND m.ts >= '2026-08-24 00:00+05:30' AND m.ts < '2026-12-01 00:00+05:30'
     AND m.expiry_date = (m.ts AT TIME ZONE 'Asia/Kolkata')::date
)"""
BAND = """CASE WHEN t < TIME '09:20' THEN '0 pre' WHEN t < TIME '12:00' THEN 'A' WHEN t < TIME '14:00' THEN 'B'
            WHEN t < TIME '15:00' THEN 'C' WHEN t < TIME '15:25' THEN 'D' WHEN t < TIME '15:40' THEN 'E' ELSE 'Z post' END"""
def d1(sym): return f"""-- D1 {sym}. Statuses per expiry day, 09:20 to the stop (which day has no forward all day?).
WITH {RUNS.format(sym=sym)}, ev AS (
  SELECT r.d, r.t, e.move_status, e.n_fwd_strikes,
         (SELECT count(*) FROM public.option_chain_snapshots o WHERE o.run_id = r.run_id AND o.bid > 0 AND o.ask >= o.bid) AS legs_with_quote,
         (SELECT count(*) FROM public.option_chain_snapshots o WHERE o.run_id = r.run_id) AS legs
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
   WHERE r.t >= TIME '09:20' AND r.t < TIME '15:40'
)
SELECT '{sym}' AS symbol, d AS expiry_day, count(*) AS runs,
       count(*) FILTER (WHERE move_status = 'OK') AS ok,
       count(*) FILTER (WHERE move_status = 'NO_FORWARD') AS no_forward,
       count(*) FILTER (WHERE move_status NOT IN ('OK', 'NO_FORWARD')) AS other,
       round(avg(legs)) AS mean_legs, round(avg(legs_with_quote)) AS mean_legs_with_quote,
       min(legs_with_quote) AS min_legs_with_quote
  FROM ev GROUP BY d ORDER BY d;"""
def d2(sym): return f"""-- D2 {sym}. The figure against the full-day sigma, and the forward against spot, by time band (OK runs).
WITH {RUNS.format(sym=sym)}, ev AS (
  SELECT r.d, r.t, e.move_to_stop_points / NULLIF(o.sigma, 0) AS ratio, abs(e.fwd - e.spot) / e.spot * 100 AS fwd_off_pct,
         abs(e.anchor_strike - e.spot) / NULLIF(e.strike_step, 0) AS anchor_off_steps, e.n_fwd_strikes
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
   WHERE e.move_status = 'OK'
)
SELECT '{sym}' AS symbol, {BAND} AS band, count(*) AS ok_runs, count(DISTINCT d) AS days,
       round(min(ratio), 3) AS ratio_min, round(percentile_cont(0.5) WITHIN GROUP (ORDER BY ratio)::numeric, 3) AS ratio_median,
       round(percentile_cont(0.9) WITHIN GROUP (ORDER BY ratio)::numeric, 3) AS ratio_p90, round(max(ratio), 3) AS ratio_max,
       count(*) FILTER (WHERE ratio > 1) AS runs_ratio_over_1,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY fwd_off_pct)::numeric, 3) AS fwd_off_pct_median, round(max(fwd_off_pct), 3) AS fwd_off_pct_max,
       round(max(anchor_off_steps), 1) AS anchor_off_steps_max, min(n_fwd_strikes) AS fwd_strikes_min
  FROM ev GROUP BY 2 ORDER BY 2;"""
def d3(sym): return f"""-- D3 {sym}. Reported figure R5: runs with an exact open-interest tie at the top of a wall's window.
WITH {RUNS.format(sym=sym)}, ev AS (
  SELECT r.run_id, e.move_status, e.spot, e.band_used * e.move_to_stop_points AS half_new, o.band_used * o.sigma AS half_old
    FROM runs r CROSS JOIN LATERAL public.expiry_window_eval(r.run_id) e
    LEFT JOIN LATERAL s109_replay.walls_old(r.run_id) o ON true
), t AS (
  SELECT ev.run_id, ev.move_status,
         (SELECT count(*) FROM public.gex_strike_snapshots g WHERE g.run_id = ev.run_id AND abs(g.strike - ev.spot) <= ev.half_old AND g.oi_put > 0
             AND g.oi_put = (SELECT max(g2.oi_put) FROM public.gex_strike_snapshots g2 WHERE g2.run_id = ev.run_id AND abs(g2.strike - ev.spot) <= ev.half_old)) AS put_top_old,
         (SELECT count(*) FROM public.gex_strike_snapshots g WHERE g.run_id = ev.run_id AND abs(g.strike - ev.spot) <= ev.half_old AND g.oi_call > 0
             AND g.oi_call = (SELECT max(g2.oi_call) FROM public.gex_strike_snapshots g2 WHERE g2.run_id = ev.run_id AND abs(g2.strike - ev.spot) <= ev.half_old)) AS call_top_old,
         (SELECT count(*) FROM public.gex_strike_snapshots g WHERE g.run_id = ev.run_id AND abs(g.strike - ev.spot) <= ev.half_new AND g.oi_put > 0
             AND g.oi_put = (SELECT max(g2.oi_put) FROM public.gex_strike_snapshots g2 WHERE g2.run_id = ev.run_id AND abs(g2.strike - ev.spot) <= ev.half_new)) AS put_top_new,
         (SELECT count(*) FROM public.gex_strike_snapshots g WHERE g.run_id = ev.run_id AND abs(g.strike - ev.spot) <= ev.half_new AND g.oi_call > 0
             AND g.oi_call = (SELECT max(g2.oi_call) FROM public.gex_strike_snapshots g2 WHERE g2.run_id = ev.run_id AND abs(g2.strike - ev.spot) <= ev.half_new)) AS call_top_new
    FROM ev
)
SELECT '{sym}' AS symbol, count(*) AS runs,
       count(*) FILTER (WHERE put_top_old > 1 OR call_top_old > 1) AS runs_with_tie_full_day_window,
       count(*) FILTER (WHERE move_status = 'OK') AS ok_runs,
       count(*) FILTER (WHERE move_status = 'OK' AND (put_top_new > 1 OR call_top_new > 1)) AS ok_runs_with_tie_new_window
  FROM t;"""
out = "\n\n".join(f(s) for f in (d1, d2, d3) for s in ('NIFTY', 'SENSEX'))
open('h1b_replay_diag.sql', 'w').write("-- pk: lane=engine; git=meridian-engine:docs/research/s109/h1b_replay/h1b_replay_diag.sql\n-- S109 (engine). H1-B replay, three follow-up reads per index (counts and summary statistics only; days to 2026-11-30).\n-- Needs the s109_replay schema of h1b_replay.sql (blocks S1-S4) still present. One statement per block.\n\n" + out + "\n")
