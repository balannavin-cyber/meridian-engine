-- FIX1 FX-12 redesign (fix lane, drafted 2026-12-27, on the engine's rulings of 27 Dec 2026 ~08:00 and ~08:25 IST).
-- Why: the checker judged futures OI and the tape products by the age of their newest row at its own cycle mark,
-- so they read MISSING at 09:15 (futures) and 09:15/09:20 (tape) every day. check_contracts_shadow.grid_judgement
-- (same branch) judges a product that has grid_grace_s by its rows' own time on its grid instead.
-- Ruled values: futures_oi_1m 120 s after ts (measured write delay 30 s, max 32 s, plus one missed 60 s poll);
-- tape_live_cycle / tape_live_label / tape_live_wall 180 s after ts_ist (measured max 76.9 s on written_at, which
-- exists only from NIFTY 16 Dec / SENSEX 14 Dec 2026), first grid point 09:20, last 15:30.
-- Order: the checker change merges first (a missing column reads as NULL = old rules, no effect); then STEP 1; then
-- STEP 2. Engine reviews; operator applies, out of hours, Supabase SQL editor, one run per step.
-- Rollback at the bottom.

-- STEP 1: the columns (one run). session_start_ist is the 23 Dec column; IF NOT EXISTS makes this safe either way.
DO $$
BEGIN
  ALTER TABLE public.data_contracts ADD COLUMN IF NOT EXISTS session_start_ist time;
  ALTER TABLE public.data_contracts ADD COLUMN IF NOT EXISTS grid_grace_s integer;
  EXECUTE $c$COMMENT ON COLUMN public.data_contracts.grid_grace_s IS 'FIX1 FX-12 redesign (2026-12-27): seconds after a grid point''s own time by which its row must exist. When set, check_contracts_shadow.py judges presence and freshness on the product''s grid (session_start_ist, NULL = 09:15, every cadence_min, to the last point at or before session_end_ist, NULL = the session close of the date): the newest row must be at or after the grid point before the latest due one (one point may be absent), and the product reads CLOSED until that point exists. NULL = the old rule (newest row''s age against freshness_sla_min). Set from measured write delay with a stated derivation, never from the first OK observed.'$c$;
  IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'data_contracts' AND column_name = 'grid_grace_s' AND data_type = 'integer') THEN
    RAISE EXCEPTION 'grid_grace_s not present after ALTER';
  END IF;
END $$;

-- Post-check (one statement):
-- select column_name, data_type from information_schema.columns where table_schema = 'public' and table_name = 'data_contracts' and column_name in ('session_start_ist','grid_grace_s') order by 1;

-- STEP 2: the values (one run). Aborts, writing nothing, unless exactly 2 futures and 6 tape rows are current.
DO $$
DECLARE n_fut int; n_tape int;
BEGIN
  UPDATE public.data_contracts
     SET grid_grace_s = 120, session_start_ist = NULL,
         change_reason = change_reason || ' | FIX1 FX-12 2026-12-27: grid_grace_s 120 (write delay 30 s, max 32 s, plus one missed 60 s poll; engine ruling 27 Dec); grid from 09:15'
   WHERE product IN ('futures_oi_1m:NIFTY', 'futures_oi_1m:SENSEX') AND valid_to IS NULL;
  GET DIAGNOSTICS n_fut = ROW_COUNT;
  UPDATE public.data_contracts
     SET grid_grace_s = 180, session_start_ist = time '09:20', session_end_ist = time '15:30',
         change_reason = change_reason || ' | FIX1 FX-12 2026-12-27: grid 09:20 to 15:30 every 5 min, grid_grace_s 180 (written_at max 76.9 s, from mid-Dec; engine ruling 27 Dec)'
   WHERE product IN ('tape_live_cycle:NIFTY', 'tape_live_cycle:SENSEX', 'tape_live_label:NIFTY', 'tape_live_label:SENSEX',
                     'tape_live_wall:NIFTY', 'tape_live_wall:SENSEX') AND valid_to IS NULL;
  GET DIAGNOSTICS n_tape = ROW_COUNT;
  IF n_fut <> 2 OR n_tape <> 6 THEN
    RAISE EXCEPTION 'expected 2 futures and 6 tape rows, got % and %: nothing written', n_fut, n_tape;
  END IF;
END $$;

-- Read-back (one statement):
-- select product, cadence_min, session_start_ist, session_end_ist, grid_grace_s from public.data_contracts where grid_grace_s is not null and valid_to is null order by 1;
-- Expected: 8 rows; futures 1 / NULL / NULL / 120; tape 5 / 09:20:00 / 15:30:00 / 180.

-- ROLLBACK (one run; the checker falls back to the old rules when grid_grace_s is NULL):
-- update public.data_contracts set grid_grace_s = null where grid_grace_s is not null;
-- The tape session_start_ist / session_end_ist values set in STEP 2 stay unless also reverted:
-- update public.data_contracts set session_start_ist = null, session_end_ist = null where product like 'tape_live_%' and product <> 'tape_live_events' and valid_to is null;
