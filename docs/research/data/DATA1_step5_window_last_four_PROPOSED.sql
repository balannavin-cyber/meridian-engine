-- MR-DATA step 5, the last four months of the older year: NIFTY July and October 2025, February 2026, April 2025 (engine, 29 Dec 2026, point 7).
-- PROPOSED: for the engine's review. NOT to be applied before its word, and only after DATA1_step5_window_six_months_PROPOSED.sql.
-- Supabase SQL editor, as postgres, one execution. Touches the lane's own table data1_series_5m only. No row is touched; every row already there is tested.
--   days     the two months' gaps close: 1 April 2025 to 27 March 2026, NIFTY. The reserve begins on 30 March 2026
--   labels   two new names, SHORT_CARRY and SPECIAL_SESSION
--   rules    SHORT_CARRY stands on every row of 1 to 16 April 2025 and on no other; SPECIAL_SESSION on every row of 21 October 2025 and on no other
-- Undo (only while none of the four months is in): drop the two new rules, and the two changed ones as they stand in the six-months file and the first table file.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
  IF (SELECT pg_get_constraintdef(oid) NOT LIKE '%2025-05-01%2026-03-27%' FROM pg_constraint WHERE conname = 'data1_series_window' AND conrelid = 'public.data1_series_5m'::regclass)
    THEN RAISE EXCEPTION 'data1: the six months are not allowed yet; apply that change first'; END IF;
END $v$;

ALTER TABLE public.data1_series_5m DROP CONSTRAINT data1_series_window, DROP CONSTRAINT data1_series_label_names;
ALTER TABLE public.data1_series_5m
  ADD CONSTRAINT data1_series_window CHECK (symbol = 'NIFTY' AND trade_date BETWEEN date '2025-04-01' AND date '2026-03-27'),
  ADD CONSTRAINT data1_series_label_names CHECK (labels <@ ARRAY['OPENING', 'LATE_EXPIRY', 'THIN', 'THIN_FWD', 'THIN_ATM', 'FILLED_HIGH', 'NEAR_TIE', 'WALL_NEAR_TIE', 'NET_SMALL', 'SKEW_NOT_CHECKED',
        'DEX_NOT_CHECKED', 'WALL_STOP_NOT_CHECKED', 'FWD_NOT_PROVEN', 'NO_PREV_CLOSE', 'SHORT_CARRY', 'SPECIAL_SESSION']),
  ADD CONSTRAINT data1_series_short_carry CHECK (('SHORT_CARRY' = ANY (labels)) = (trade_date BETWEEN date '2025-04-01' AND date '2025-04-16')),
  ADD CONSTRAINT data1_series_special CHECK (('SPECIAL_SESSION' = ANY (labels)) = (trade_date = date '2025-10-21'));
COMMIT;
