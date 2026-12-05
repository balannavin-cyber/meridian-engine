-- pk: lane=engine; git=meridian-engine:sql/2026-12-05_s109_gamma_v2_contracts.sql
-- S109 (engine). TD-S107-NEW-2: data_contracts rows for the Gamma V2 tables (ADR-033), both symbols.
-- Apply as postgres. Statement 1 is ONE DO block: it refuses if any gex_*_v2 contract row exists, and raises
-- (rolling everything back) unless exactly 4 rows land. Rollback: retire, never delete (cycle_health has a
-- foreign key): UPDATE public.data_contracts SET valid_to = now() WHERE relation_name IN ('gex_run_v2','gex_strike_v2');
--
-- Measured 2026-12-05 on live rule v2-1.2, 1-4 Dec, 345 runs per symbol (87 + 87 + 84 + 87):
--   gex_strike_v2 rows per run   NIFTY 134 / 134 / 158 (min / median / max)   SENSEX 133 / 188 / 224
--   one expiry per run on both; gex_run_v2 is one row per (run_id, symbol, expiry_date).
-- Strike ranges: low = 90 % of the measured minimum rounded down to a ten (120, 110);
--                high = 110 % of the measured maximum rounded up to a ten (180, 250).
-- Tier 3 by proposal: no Board read uses V2 until step 12; raise to tier 1 when a reader moves.
-- Access: row security on, one SELECT policy to merdian_ro on each table (read 2026-12-05).

-- 1.
DO $c$
DECLARE n int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'gamma v2 contracts: apply as postgres, not %', current_user; END IF;
  SELECT count(*) INTO n FROM public.data_contracts WHERE relation_name IN ('gex_run_v2', 'gex_strike_v2');
  IF n <> 0 THEN RAISE EXCEPTION 'gamma v2 contracts: % row(s) already exist; nothing done', n; END IF;

  INSERT INTO public.data_contracts
   (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, freshness_sla_min,
    expected_per_cycle, movement_cols, movement_window_cycles, calendar, tier, writer, owner, access_rls,
    change_reason, session_end_ist)
  SELECT t.rel || ':' || s.sym, t.rel, s.sym, 'symbol', 'ts', t.grain, 5, 10,
         CASE WHEN t.rel = 'gex_strike_v2'
              THEN jsonb_build_object('rows', jsonb_build_array(s.lo, s.hi), 'expiries', jsonb_build_array(1, 1))
              ELSE '{"rows": [1, 1], "expiries": [1, 1]}'::jsonb END,
         t.mov, 3, s.cal, 3,
         'compute_gamma_metrics_local.py (V2 hook, flag MERDIAN_GAMMA_V2, rule v2-1.2)', 'operator', 'ENABLED_WITH_RO_POLICY',
         'S109 seed 2026-12-05 (TD-S107-NEW-2; ADR-033). ' || t.why
           || ' Measured on rule v2-1.2 over 2026-12-01..12-04, 345 runs per symbol. Tier 3 until step 12 moves a reader to V2.',
         NULL::time
    FROM (VALUES
      ('gex_run_v2',    ARRAY['run_id','symbol','expiry_date'], ARRAY['net_cr','spot'],
       'One row per run and one expiry per run (unique run_id, symbol, expiry_date). Cadence, freshness and movement columns mirror gamma_metrics.'),
      ('gex_strike_v2', ARRAY['run_id','strike','expiry_date'], ARRAY['net_cr'],
       'Rows per run measured NIFTY 134 / 134 / 158 and SENSEX 133 / 188 / 224 (min / median / max); range = 90 % of min rounded down to a ten .. 110 % of max rounded up to a ten. Not the V1 ranges: V2 keeps a different strike set.')
    ) AS t(rel, grain, mov, why)
    CROSS JOIN (VALUES ('NIFTY', 'NSE_FO', 120, 180), ('SENSEX', 'BSE_FO', 110, 250)) AS s(sym, cal, lo, hi);

  SELECT count(*) INTO n FROM public.data_contracts WHERE relation_name IN ('gex_run_v2', 'gex_strike_v2') AND valid_to IS NULL;
  IF n <> 4 THEN RAISE EXCEPTION 'gamma v2 contracts: expected 4 rows, found % (rolled back)', n; END IF;
END $c$;

-- 2. Read-back. Expected, written before any run: 4 rows, all time_col ts, cadence 5, sla 10, tier 3,
--    ENABLED_WITH_RO_POLICY, valid_to null:
--    gex_run_v2:NIFTY     {"rows":[1,1],"expiries":[1,1]}      {net_cr,spot}  NSE_FO
--    gex_run_v2:SENSEX    {"rows":[1,1],"expiries":[1,1]}      {net_cr,spot}  BSE_FO
--    gex_strike_v2:NIFTY  {"rows":[120,180],"expiries":[1,1]}  {net_cr}       NSE_FO
--    gex_strike_v2:SENSEX {"rows":[110,250],"expiries":[1,1]}  {net_cr}       BSE_FO
SELECT product, time_col, grain, cadence_min, freshness_sla_min, expected_per_cycle, movement_cols, calendar, tier, access_rls, valid_to
  FROM public.data_contracts WHERE relation_name IN ('gex_run_v2', 'gex_strike_v2') ORDER BY product;
