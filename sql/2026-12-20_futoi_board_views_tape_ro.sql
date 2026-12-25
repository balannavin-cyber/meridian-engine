-- FOI: read access for the operator /tape page to the two futures-OI board views.
-- Applied by the operator on 2026-12-20, SQL editor, as postgres. Committed 2026-12-25 under
-- engine ruling 4 of that date; spec: docs/research/futoi/futoi_to_ofl_futures_block_2026-12-20.md §5.
--
-- SELECT on the two views only. Both views run with definer rights (security_invoker = false), so
-- tape_ro needs no grant on the base tables futures_oi_1m / futures_oi_eod, and gets none.
-- marketview_ro, anon and authenticated are not touched (CLAUDE.md rule 26; R3-L). The views have
-- no data_contracts rows (engine ruling, 9 Dec §5.5).
GRANT SELECT ON public.v_futoi_board_minute, public.v_futoi_board_day TO tape_ro;

-- Read-back, one execution. Expect t, t, f, f, f, f:
-- SELECT has_table_privilege('tape_ro', 'public.v_futoi_board_minute', 'SELECT') AS tape_ro_minute,
--        has_table_privilege('tape_ro', 'public.v_futoi_board_day', 'SELECT')    AS tape_ro_day,
--        has_table_privilege('marketview_ro', 'public.v_futoi_board_minute', 'SELECT') AS mv_minute,
--        has_table_privilege('anon', 'public.v_futoi_board_minute', 'SELECT')          AS anon_minute,
--        has_table_privilege('authenticated', 'public.v_futoi_board_minute', 'SELECT') AS auth_minute,
--        has_table_privilege('tape_ro', 'public.futures_oi_1m', 'SELECT')              AS tape_ro_base_table;
