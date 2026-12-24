-- FIX1 FX-12 rollback: removes data_contracts.session_start_ist. The checker reads a missing key as NULL, so the
-- code change needs no rollback of its own; to remove it as well, revert its commit.
BEGIN;
ALTER TABLE public.data_contracts DROP COLUMN IF EXISTS session_start_ist;
COMMIT;
