-- MR-DATA step 5, the second month: NIFTY September 2025. PROPOSED: for the engine's review. NOT to be applied before its word.
-- Supabase SQL editor, as postgres, one execution. Changes ONE rule of the lane's own table data1_series_5m: which days it takes.
-- June 2025 stays, September 2025 is added. No row is touched; every other rule, the grants and the row security stay as they are.
-- Undo (only while no September row is in): the same two ALTER lines with June alone.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
  IF (SELECT count(*) FROM public.data1_series_5m) <> 2982 OR (SELECT count(*) FROM public.data1_series_5m WHERE trade_date NOT BETWEEN date '2025-06-01' AND date '2025-06-30') <> 0
    THEN RAISE EXCEPTION 'data1: the table does not hold June 2025 alone, 2982 rows'; END IF;
END $v$;

ALTER TABLE public.data1_series_5m DROP CONSTRAINT data1_series_window;
ALTER TABLE public.data1_series_5m ADD CONSTRAINT data1_series_window CHECK (symbol = 'NIFTY' AND (
       trade_date BETWEEN date '2025-06-01' AND date '2025-06-30'
    OR trade_date BETWEEN date '2025-09-01' AND date '2025-09-30'));
COMMIT;
