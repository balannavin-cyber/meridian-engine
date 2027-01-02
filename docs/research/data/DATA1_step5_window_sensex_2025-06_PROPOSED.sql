-- MR-DATA step 5, SENSEX's older year, first file: JUNE 2025 ONLY (proposal DATA1_SENSEX_build_proposal_2027-01-02.md, accepted by the engine 2 Jan 2027, 09:09 IST, with three additions).
-- PROPOSED: for the engine's review. NOT to be applied before its word. Supabase SQL editor, as postgres, one execution.
-- Touches the lane's own table data1_series_5m only. No row is touched; every row already there is tested against every changed rule, or nothing is changed.
--   days      SENSEX, 1 to 30 June 2025, beside NIFTY's older year. The other SENSEX months need a second file
--   empty     open interest, its carried share and max pain may be empty on SENSEX's next row, and there they must be. Everywhere else they may not
--   labels    four new names, each with its rule: none missing, none where the rule does not hold
--   unchanged SKEW_NOT_CHECKED. The rule data1_series_expiry_day names no index, so it binds SENSEX as it is: an expiring contract's skew on its expiry day must carry it. The same holds for
--             OPENING, LATE_EXPIRY, NO_PREV_CLOSE, SHORT_CARRY and SPECIAL_SESSION
--   comment   the two indices apart; the width of the wall window on SENSEX's expiry days
-- Undo, only while no SENSEX row is in: drop the seven rules added below and set the two changed ones, the NOT NULLs and the comment back as DATA1_step5_window_last_four_PROPOSED.sql and
-- DATA1_step5_table_PROPOSED.sql have them.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
  IF (SELECT pg_get_constraintdef(oid) NOT LIKE '%NIFTY%2025-04-01%2026-03-27%' OR pg_get_constraintdef(oid) LIKE '%SENSEX%' FROM pg_constraint WHERE conname = 'data1_series_window' AND conrelid = 'public.data1_series_5m'::regclass)
    THEN RAISE EXCEPTION 'data1: the table is not in the state this file expects (NIFTY, 1 April 2025 to 27 March 2026)'; END IF;
END $v$;

ALTER TABLE public.data1_series_5m DROP CONSTRAINT data1_series_window, DROP CONSTRAINT data1_series_label_names,
  ALTER COLUMN call_oi DROP NOT NULL, ALTER COLUMN put_oi DROP NOT NULL, ALTER COLUMN carried_oi_pct DROP NOT NULL;
ALTER TABLE public.data1_series_5m
  ADD CONSTRAINT data1_series_window CHECK ((symbol = 'NIFTY' AND trade_date BETWEEN date '2025-04-01' AND date '2026-03-27') OR (symbol = 'SENSEX' AND trade_date BETWEEN date '2025-06-01' AND date '2025-06-30')),
  ADD CONSTRAINT data1_series_label_names CHECK (labels <@ ARRAY['OPENING', 'LATE_EXPIRY', 'THIN', 'THIN_FWD', 'THIN_ATM', 'FILLED_HIGH', 'NEAR_TIE', 'WALL_NEAR_TIE', 'NET_SMALL', 'SKEW_NOT_CHECKED',
        'DEX_NOT_CHECKED', 'WALL_STOP_NOT_CHECKED', 'FWD_NOT_PROVEN', 'NO_PREV_CLOSE', 'SHORT_CARRY', 'SPECIAL_SESSION', 'WALL_WINDOW_NOT_PROVEN', 'SKEW_PUT_OPENING', 'SKEW_WEAK_CONTROL', 'NEXT_PRICES_ONLY']),
  -- open interest: on SENSEX's next row nothing that rests on it, on every other row always there
  ADD CONSTRAINT data1_series_oi CHECK (CASE WHEN symbol = 'SENSEX' AND expiry_rank = 2
        THEN num_nonnulls(call_oi, put_oi, call_oi_chg, put_oi_chg, carried_oi_pct, oldest_carry_date, max_pain, put_wall, call_wall, wall_window_pts) = 0 AND NOT 'WALL_NEAR_TIE' = ANY (labels)
        ELSE num_nulls(call_oi, put_oi, carried_oi_pct, max_pain) = 0 END),
  -- gate S4, and the engine, 2 Jan 2027: never on SENSEX
  ADD CONSTRAINT data1_series_sensex_never CHECK (symbol <> 'SENSEX' OR (num_nonnulls(net_cr, net_sign, dex_net_cr, dex_gross_cr, put_wall_stop, call_wall_stop, wall_stop_window_pts, wall_stop_status) = 0
        AND NOT labels && ARRAY['NET_SMALL', 'DEX_NOT_CHECKED', 'WALL_STOP_NOT_CHECKED'])),
  -- SENSEX's spot is the vendor's own; on 28 April 2025 alone it is Fyers' index close
  ADD CONSTRAINT data1_series_sensex_sources CHECK (symbol <> 'SENSEX' OR (chain_source = 'hist_option_bars_1m' AND spot_source = CASE WHEN trade_date = date '2025-04-28' THEN 'fyers_index_candles' ELSE 'hist_spot_bars_1m' END)),
  ADD CONSTRAINT data1_series_wall_window CHECK (('WALL_WINDOW_NOT_PROVEN' = ANY (labels)) = (symbol = 'SENSEX' AND expiry_rank = 1 AND trade_date <> expiry_date AND num_nonnulls(put_wall, call_wall) > 0)),
  ADD CONSTRAINT data1_series_skew_opening CHECK (('SKEW_PUT_OPENING' = ANY (labels)) = (symbol = 'SENSEX' AND expiry_rank = 1 AND trade_date <> expiry_date AND (ts AT TIME ZONE 'Asia/Kolkata')::time < time '10:00')
        AND (NOT 'SKEW_PUT_OPENING' = ANY (labels) OR skew_put IS NULL)),
  ADD CONSTRAINT data1_series_skew_control CHECK (('SKEW_WEAK_CONTROL' = ANY (labels)) = (symbol = 'SENSEX' AND expiry_rank = 2 AND num_nonnulls(skew_put, skew_call) > 0)),
  ADD CONSTRAINT data1_series_next_prices CHECK (('NEXT_PRICES_ONLY' = ANY (labels)) = (symbol = 'SENSEX' AND expiry_rank = 2));

COMMENT ON TABLE public.data1_series_5m IS 'MR-DATA rebuilt series, 5-minute marks, front and next expiry. TWO INDICES: every query must name the symbol. RESEARCH ONLY: not read by the Board or any live writer. '
  'Not used by research before the engine accepts the month. ts and all *_ts columns are true UTC. Methods, labels and limits: docs/research/data/DATA1_step5_proposal_2026-12-28.md; for SENSEX DATA1_SENSEX_build_proposal_2027-01-02.md and DATA_register.md, section 5. '
  'Limit: on about 0.13 % of leg readings the older vendor''s open interest may be up to one minute ahead of Fyers''; which vendor has the right minute is not shown. '
  'SENSEX EXPIRY DAYS (trade_date = expiry_date): THE WIDTH OF THE WALL WINDOW IS NOT PROVEN. In gate S7 the walls agreed, but our window and the stored one lay 60.8 % apart; such rows carry no label for it. '
  'SENSEX, ordinary days: the walls carry WALL_WINDOW_NOT_PROVEN (gate S7 failed), and no study uses them without saying so. '
  'SENSEX has no net gamma, sign, DEX or walls to the stop in any row (gate S4), and its next expiry has prices only.';
COMMIT;
