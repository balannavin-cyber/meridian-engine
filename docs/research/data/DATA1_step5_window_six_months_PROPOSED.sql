-- MR-DATA step 5, months 1 to 6 of the accepted order (engine, 29 Dec 2026): NIFTY May, August, November, December 2025, January 2026 and 2 to 27 March 2026.
-- PROPOSED: for the engine's review. NOT to be applied before its word, and only after September 2025 is loaded.
-- Supabase SQL editor, as postgres, one execution. Changes ONE rule of the lane's own table data1_series_5m: which days it takes. No row is touched; every other
-- rule, the grants and the row security stay as they are. March ends on the 27th: the reserve begins on 30 March 2026. December is allowed here, but waits.
-- Undo (only while none of the new months is in): the same two ALTER lines with June and September alone.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
  IF (SELECT count(*) FROM public.data1_series_5m) <> 6106 OR (SELECT count(*) FROM public.data1_series_5m WHERE trade_date BETWEEN date '2025-06-01' AND date '2025-06-30') <> 2982
     OR (SELECT count(*) FROM public.data1_series_5m WHERE trade_date BETWEEN date '2025-09-01' AND date '2025-09-30') <> 3124
    THEN RAISE EXCEPTION 'data1: the table does not hold June (2982 rows) and September 2025 (3124 rows) alone'; END IF;
END $v$;

ALTER TABLE public.data1_series_5m DROP CONSTRAINT data1_series_window;
ALTER TABLE public.data1_series_5m ADD CONSTRAINT data1_series_window CHECK (symbol = 'NIFTY' AND (
       trade_date BETWEEN date '2025-05-01' AND date '2025-05-31'
    OR trade_date BETWEEN date '2025-06-01' AND date '2025-06-30'
    OR trade_date BETWEEN date '2025-08-01' AND date '2025-08-31'
    OR trade_date BETWEEN date '2025-09-01' AND date '2025-09-30'
    OR trade_date BETWEEN date '2025-11-01' AND date '2025-11-30'
    OR trade_date BETWEEN date '2025-12-01' AND date '2025-12-31'
    OR trade_date BETWEEN date '2026-01-01' AND date '2026-01-31'
    OR trade_date BETWEEN date '2026-03-01' AND date '2026-03-27'));
COMMIT;
