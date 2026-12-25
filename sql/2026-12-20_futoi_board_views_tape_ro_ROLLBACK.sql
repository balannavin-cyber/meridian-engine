-- Rollback of sql/2026-12-20_futoi_board_views_tape_ro.sql. Operator, SQL editor, as postgres.
-- The /tape Futures block stops reading at once (HTTP 200 with zero rows, or a permission error).
REVOKE SELECT ON public.v_futoi_board_minute, public.v_futoi_board_day FROM tape_ro;

-- Read-back, one execution. Expect f, f:
-- SELECT has_table_privilege('tape_ro', 'public.v_futoi_board_minute', 'SELECT') AS tape_ro_minute,
--        has_table_privilege('tape_ro', 'public.v_futoi_board_day', 'SELECT')    AS tape_ro_day;
