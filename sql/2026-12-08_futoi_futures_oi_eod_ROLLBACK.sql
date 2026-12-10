-- Rollback of sql/2026-12-08_futoi_futures_oi_eod.sql. Operator, SQL editor, as postgres. Stop the eod timer first.
-- Destroys every loaded row; the files can be re-loaded. One statement at a time, in this order.
UPDATE public.data_contracts
   SET valid_to = now(), change_reason = change_reason || ' | retired: futures_oi_eod rolled back'
 WHERE relation_name = 'futures_oi_eod' AND valid_to IS NULL;
DROP TABLE IF EXISTS public.futures_oi_eod;
REVOKE USAGE ON SCHEMA public FROM futoi_eod_w;
DROP ROLE IF EXISTS futoi_eod_w;
