-- pk: lane=engine; git=meridian-engine:sql/2026-12-04_s109_tape_live_contracts.sql
-- S109 (engine). E-4 of STREAMS X3: data_contracts rows for the four tape_live_* products, both symbols.
-- Ruling S105 item 6 (writer-start day, after rows exist for both symbols); operator ruling 2026-12-04
-- "fix the monitor" (check_contracts_shadow.py S109-TIMECOL, main a5ad99d) so intraday rows on ts_ist are judged.
-- Apply as postgres. Statement 1 is ONE DO block: it refuses if any tape_live row exists, and raises
-- (rolling everything back) unless exactly 8 rows land. Rollback: retire, never delete (cycle_health has a
-- foreign key): UPDATE public.data_contracts SET valid_to = now() WHERE product LIKE 'tape\_live\_%';
--
-- Measured 2026-12-04 over 5 sessions (30 Nov - 4 Dec), 375 cycles per symbol per table:
--   cycle  NIFTY 83 / 83 / 83 (min / median / max)   SENSEX 103 / 103 / 129
--   wall   1 / 1 / 1 both      label  2 / 2 / 2 both
-- Ranges: cycle low = the constant band count (NIFTY 2x41+1, SENSEX 2x51+1); high = low + 38, the largest
-- one-day subscription addition on record (SENSEX 2026-11-05). Freshness 10 min: a grid row lands by
-- T + 240 s (gate R8-C), so just before the next write the newest row is at most 300 + 240 s old; + 1 min.
-- Events are DAILY on trading_day: they land at arbitrary minutes and can be absent for long stretches,
-- so an age check would false-alarm; the daily form says whether the day's events arrived.
-- Accepted: the six intraday rows read MISSING at the 09:15 check (first grid point is 09:20).

-- 1.
DO $c$
DECLARE n int;
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'tape_live contracts: apply as postgres, not %', current_user; END IF;
  SELECT count(*) INTO n FROM public.data_contracts WHERE product LIKE 'tape\_live\_%';
  IF n <> 0 THEN RAISE EXCEPTION 'tape_live contracts: % row(s) already exist; nothing done', n; END IF;

  INSERT INTO public.data_contracts
   (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, freshness_sla_min,
    expected_per_cycle, movement_cols, movement_window_cycles, calendar, tier, writer, owner, access_rls,
    change_reason, session_end_ist)
  SELECT t.rel || ':' || s.sym, t.rel, s.sym, 'symbol', t.time_col, t.grain, t.cadence, t.sla,
         CASE WHEN t.rel = 'tape_live_cycle' THEN jsonb_build_object('rows', jsonb_build_array(s.cyc_lo, s.cyc_lo + 38))
              ELSE t.exp END,
         '{}'::text[], 3, s.cal, 3,
         'services/tape_live (cli live --db-write, role tape_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
         'S109 E-4 seed 2026-12-04 (STREAMS X3; ruling S105 item 6). ' || t.why
           || ' Measured over 5 sessions 2026-11-30..12-04, 375 cycles per symbol. Display-only product, never scored.',
         NULL::time
    FROM (VALUES
      ('tape_live_cycle',  'ts_ist',      ARRAY['symbol','trading_day','instrument_token','ts_ist'], 5, 10, NULL::jsonb,
       'Rows at the newest grid point = instruments in the recorder band: low = the constant count seen on all 5 days, high = low + 38 (largest one-day subscription addition on record, 2026-11-05). Freshness 10 = 300 s cadence + 240 s write bound + 1 min.'),
      ('tape_live_wall',   'ts_ist',      ARRAY['symbol','trading_day','expiry','ts_ist'],           5, 10, '{"rows": [1, 1]}'::jsonb,
       'One wall row per grid point (measured 1 / 1 / 1). Freshness as tape_live_cycle.'),
      ('tape_live_label',  'ts_ist',      ARRAY['symbol','trading_day','ts_ist','wall','rule_version'], 5, 10, '{"rows": [2, 2]}'::jsonb,
       'One call and one put label per grid point (measured 2 / 2 / 2). Insert-only, first label wins. Freshness as tape_live_cycle.'),
      ('tape_live_events', 'trading_day', ARRAY['symbol','trading_day','expiry','strike','leg','kind','ts_ist','side'], 1440, 1440, '{}'::jsonb,
       'DAILY on trading_day by decision: events land at arbitrary minutes and can be absent for long stretches, so an intraday age check would false-alarm. No row-count range. Writer liveness is carried by cycle, wall and label.')
    ) AS t(rel, time_col, grain, cadence, sla, exp, why)
    CROSS JOIN (VALUES ('NIFTY', 'NSE_FO', 83), ('SENSEX', 'BSE_FO', 103)) AS s(sym, cal, cyc_lo);

  SELECT count(*) INTO n FROM public.data_contracts WHERE product LIKE 'tape\_live\_%' AND valid_to IS NULL;
  IF n <> 8 THEN RAISE EXCEPTION 'tape_live contracts: expected 8 rows, found % (rolled back)', n; END IF;
END $c$;

-- 2. Read-back. Expected, written before any run: 8 rows;
--    tape_live_cycle:NIFTY ts_ist 5 10 {"rows":[83,121]} NSE_FO | tape_live_cycle:SENSEX ts_ist 5 10 {"rows":[103,141]} BSE_FO
--    tape_live_events:* trading_day 1440 1440 {} | tape_live_label:* ts_ist 5 10 {"rows":[2,2]} | tape_live_wall:* ts_ist 5 10 {"rows":[1,1]}
--    all tier 3, ENABLED_WITH_RO_POLICY, valid_to null.
SELECT product, time_col, cadence_min, freshness_sla_min, expected_per_cycle, calendar, tier, access_rls, valid_to
  FROM public.data_contracts WHERE product LIKE 'tape\_live\_%' ORDER BY product;
