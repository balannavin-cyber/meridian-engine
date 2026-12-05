-- pk: lane=engine; git=meridian-engine:sql/2026-12-05_s109_h1b_gex_cycle_history_wall_provenance.sql
-- S109 (engine). H1-B step 5, the schema half. Three nullable columns on public.gex_cycle_history that record,
-- for each cycle, which wall window produced call_wall_strike / put_wall_strike and why a wall is absent.
-- Additive: no default, no rewrite, no existing column touched. Rows written before this stay NULL in all three,
-- which reads as "written before provenance existed" (every such row used the full-day window).
-- Apply BEFORE the writer change is deployed: the writer's upsert names these columns.
-- v_pin_board lists its columns explicitly and is not affected. Table grants and row security are unchanged.
-- Rollback: the writer first (git revert), then ALTER TABLE ... DROP COLUMN for the three.

-- 1.
DO $c$
BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'apply as postgres, not %', current_user; END IF;
  IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'gex_cycle_history'
              AND column_name IN ('wall_window_kind', 'wall_move_status', 'wall_move_to_stop_points')) THEN
    RAISE EXCEPTION 'gex_cycle_history already has a wall provenance column; nothing done';
  END IF;
  ALTER TABLE public.gex_cycle_history
    ADD COLUMN wall_window_kind text,
    ADD COLUMN wall_move_status text,
    ADD COLUMN wall_move_to_stop_points numeric;
  COMMENT ON COLUMN public.gex_cycle_history.wall_window_kind IS
    'S109 H1-B. v_gex_strike_walls.window_kind at write time: FULL_DAY_SIGMA | MOVE_TO_STOP | UNAVAILABLE. NULL on rows written before 2026-12-05 (all of those used the full-day window).';
  COMMENT ON COLUMN public.gex_cycle_history.wall_move_status IS
    'S109 H1-B. v_gex_strike_walls.move_status at write time (NULL off the contract''s last day). When wall_window_kind is UNAVAILABLE this is the reason call_wall_strike and put_wall_strike are NULL.';
  COMMENT ON COLUMN public.gex_cycle_history.wall_move_to_stop_points IS
    'S109 H1-B. v_gex_strike_walls.move_to_stop_points at write time, index points. An approximation of the priced move to the stop; not a sigma.';
  IF (SELECT count(*) FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'gex_cycle_history') <> 43 THEN
    RAISE EXCEPTION 'expected 43 columns after the change (rolled back)';
  END IF;
END $c$;

-- 2. Read-back. Expected: three rows, text / text / numeric, all nullable, ordinal 41, 42, 43; rows_total unchanged
--    from before and non_null 0.
SELECT c.ordinal_position, c.column_name, c.data_type, c.is_nullable,
       (SELECT count(*) FROM public.gex_cycle_history) AS rows_total,
       (SELECT count(*) FROM public.gex_cycle_history WHERE wall_window_kind IS NOT NULL OR wall_move_status IS NOT NULL OR wall_move_to_stop_points IS NOT NULL) AS non_null
  FROM information_schema.columns c
 WHERE c.table_schema = 'public' AND c.table_name = 'gex_cycle_history' AND c.column_name LIKE 'wall\_%'
   AND c.column_name NOT IN ('call_wall_strike', 'put_wall_strike')
 ORDER BY 1;
