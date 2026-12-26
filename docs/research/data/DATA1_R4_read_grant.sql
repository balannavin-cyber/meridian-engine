-- MR-DATA DATA1, engine ruling R4 (24 Dec 2026). TEMPORARY read of fyers_chain_bars_1m for the box's read-only role.
-- Supabase SQL editor, as postgres. Run on the day the extraction starts, not before. Undo: DATA1_R4_read_grant_UNDO.sql.
-- The table has row security with one policy (loader_rw), so a grant alone would show merdian_ro no rows.
BEGIN;
GRANT SELECT ON public.fyers_chain_bars_1m TO merdian_ro;
CREATE POLICY ro_select_merdian_data1 ON public.fyers_chain_bars_1m FOR SELECT TO merdian_ro USING (true);
COMMIT;
SELECT has_table_privilege('merdian_ro','public.fyers_chain_bars_1m','SELECT') AS can_read,
       has_table_privilege('merdian_ro','public.fyers_chain_bars_1m','INSERT, UPDATE, DELETE, TRUNCATE') AS can_write,
       (SELECT string_agg(policyname || ' ' || roles::text, '; ' ORDER BY policyname) FROM pg_policies
        WHERE schemaname = 'public' AND tablename = 'fyers_chain_bars_1m') AS policies;
-- expect: true, false, loader_rw {fyers_loader}; ro_select_merdian_data1 {merdian_ro}
