-- MR-DATA DATA1, undo of R4. Run on the day the extraction ends.
BEGIN;
DROP POLICY ro_select_merdian_data1 ON public.fyers_chain_bars_1m;
REVOKE SELECT ON public.fyers_chain_bars_1m FROM merdian_ro;
COMMIT;
SELECT has_table_privilege('merdian_ro','public.fyers_chain_bars_1m','SELECT') AS can_read,
       has_table_privilege('merdian_ro','public.fyers_chain_bars_1m','INSERT, UPDATE, DELETE, TRUNCATE') AS can_write,
       (SELECT string_agg(policyname || ' ' || roles::text, '; ' ORDER BY policyname) FROM pg_policies
        WHERE schemaname = 'public' AND tablename = 'fyers_chain_bars_1m') AS policies;
-- expect: false, false, loader_rw {fyers_loader}
