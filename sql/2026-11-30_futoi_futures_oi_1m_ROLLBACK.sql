-- Rollback of sql/2026-11-30_futoi_futures_oi_1m.sql. Operator action, SQL editor, as postgres.
-- Stop the writer first on the box: systemctl stop futoi-1m.timer futoi-1m.service
-- THIS DESTROYS every captured row. Export first if any day is to be kept.
-- Run one statement at a time, in this order.

-- 1. Retire the contract rows. Not DELETE: cycle_health references data_contracts(product), and after the
--    first runner cycle a DELETE fails on that foreign key. The runner reads only rows with valid_to IS NULL.
UPDATE public.data_contracts
   SET valid_to = now(), change_reason = change_reason || ' | retired: futures_oi_1m rolled back'
 WHERE relation_name = 'futures_oi_1m' AND valid_to IS NULL;

-- 2. The table, with its indexes, policies, comments and table grants.
DROP TABLE IF EXISTS public.futures_oi_1m;

-- 3. The role's one remaining privilege.
REVOKE USAGE ON SCHEMA public FROM futoi_w;

-- 4. The role. Fails if a session is still connected as futoi_w (stop the writer; wait for the pooler to drop it).
DROP ROLE IF EXISTS futoi_w;

-- Re-applying the forward file after this rollback is supported: its INSERT revives the two retired rows.
