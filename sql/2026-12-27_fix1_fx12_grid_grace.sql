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

-- Current values, read by the operator on 27 Dec 2026 ~09:30 IST (SQL editor, before STEP 1). The rollback below
-- restores exactly these; STEP 2 aborts unless the rows still hold them.
--   futures_oi_1m:NIFTY, :SENSEX        cadence_min 1, freshness_sla_min 5,  session_start_ist column ABSENT,
--                                       session_end_ist NULL,     valid_from 2026-11-29 09:52:23.070132+00
--   tape_live_cycle/label/wall:NIFTY,   cadence_min 5, freshness_sla_min 10, session_start_ist column ABSENT,
--   :SENSEX (6 rows)                    session_end_ist 15:30:00, valid_from 2026-12-04 12:14:47.532847+00
--   all eight valid_to NULL.
-- Versioning: data_contracts has product text PRIMARY KEY (sql/2026-10-05_s90_apply_S90E_r05_r11.sql line 38), so a
-- closed old row beside a new one cannot exist without a schema change (ADR). The established practice is an
-- in-place update with valid_from = now() (sql/2026-10-06_s90_spot_session_end.sql; sql/2026-11-30_futoi_futures_oi_1m.sql;
-- sql/2026-12-08_futoi_futures_oi_eod.sql); the checker then marks a past as-of before valid_from "contract applied
-- retroactively". The 23 Dec FX-12 draft omitted valid_from = now(); this step sets it.

-- STEP 2: the values (one run). Writes nothing unless all eight rows still hold the values above.
DO $$
DECLARE n_ok int; n_fut int; n_tape int;
BEGIN
  SELECT count(*) INTO n_ok FROM public.data_contracts
   WHERE valid_to IS NULL AND grid_grace_s IS NULL AND session_start_ist IS NULL AND (
         (product IN ('futures_oi_1m:NIFTY', 'futures_oi_1m:SENSEX') AND cadence_min = 1 AND freshness_sla_min = 5
          AND session_end_ist IS NULL AND valid_from = timestamptz '2026-11-29 09:52:23.070132+00')
      OR (product IN ('tape_live_cycle:NIFTY', 'tape_live_cycle:SENSEX', 'tape_live_label:NIFTY', 'tape_live_label:SENSEX',
                      'tape_live_wall:NIFTY', 'tape_live_wall:SENSEX') AND cadence_min = 5 AND freshness_sla_min = 10
          AND session_end_ist = time '15:30' AND valid_from = timestamptz '2026-12-04 12:14:47.532847+00'));
  IF n_ok <> 8 THEN
    RAISE EXCEPTION 'FX-12 step 2: % of 8 rows hold the recorded values; nothing written', n_ok;
  END IF;
  UPDATE public.data_contracts
     SET grid_grace_s = 120, valid_from = now(),
         change_reason = change_reason || ' | FIX1 FX-12 2026-12-27: grid_grace_s 120 (write delay 30 s, max 32 s, plus one missed 60 s poll; engine ruling 27 Dec); grid from 09:15 every minute'
   WHERE product IN ('futures_oi_1m:NIFTY', 'futures_oi_1m:SENSEX') AND valid_to IS NULL;
  GET DIAGNOSTICS n_fut = ROW_COUNT;
  UPDATE public.data_contracts
     SET grid_grace_s = 180, session_start_ist = time '09:20', valid_from = now(),
         change_reason = change_reason || ' | FIX1 FX-12 2026-12-27: grid 09:20 to 15:30 every 5 min, grid_grace_s 180 (written_at max 76.9 s, written_at only from mid-Dec; engine ruling 27 Dec)'
   WHERE product IN ('tape_live_cycle:NIFTY', 'tape_live_cycle:SENSEX', 'tape_live_label:NIFTY', 'tape_live_label:SENSEX',
                     'tape_live_wall:NIFTY', 'tape_live_wall:SENSEX') AND valid_to IS NULL;
  GET DIAGNOSTICS n_tape = ROW_COUNT;
  IF n_fut <> 2 OR n_tape <> 6 THEN
    RAISE EXCEPTION 'FX-12 step 2: expected 2 futures and 6 tape rows, got % and %: nothing written', n_fut, n_tape;
  END IF;
END $$;

-- Read-back (one statement):
-- select product, cadence_min, freshness_sla_min, session_start_ist, session_end_ist, grid_grace_s, valid_from from public.data_contracts where product in ('futures_oi_1m:NIFTY','futures_oi_1m:SENSEX','tape_live_cycle:NIFTY','tape_live_cycle:SENSEX','tape_live_label:NIFTY','tape_live_label:SENSEX','tape_live_wall:NIFTY','tape_live_wall:SENSEX') order by 1;
-- Expected: 8 rows. Futures: 1 / 5 / NULL / NULL / 120 / today. Tape: 5 / 10 / 09:20:00 / 15:30:00 / 180 / today.

-- ROLLBACK of STEP 2 (one run): restores the recorded values, including valid_from; change_reason keeps its note,
-- to which the rollback appends its own.
-- DO $$
-- DECLARE n int;
-- BEGIN
--   UPDATE public.data_contracts SET grid_grace_s = NULL, session_start_ist = NULL,
--          valid_from = timestamptz '2026-11-29 09:52:23.070132+00',
--          change_reason = change_reason || ' | FIX1 FX-12 rollback: grid_grace_s removed'
--    WHERE product IN ('futures_oi_1m:NIFTY', 'futures_oi_1m:SENSEX') AND valid_to IS NULL;
--   GET DIAGNOSTICS n = ROW_COUNT;
--   IF n <> 2 THEN RAISE EXCEPTION 'rollback: % futures rows', n; END IF;
--   UPDATE public.data_contracts SET grid_grace_s = NULL, session_start_ist = NULL, session_end_ist = time '15:30',
--          valid_from = timestamptz '2026-12-04 12:14:47.532847+00',
--          change_reason = change_reason || ' | FIX1 FX-12 rollback: grid_grace_s removed'
--    WHERE product IN ('tape_live_cycle:NIFTY', 'tape_live_cycle:SENSEX', 'tape_live_label:NIFTY', 'tape_live_label:SENSEX',
--                      'tape_live_wall:NIFTY', 'tape_live_wall:SENSEX') AND valid_to IS NULL;
--   GET DIAGNOSTICS n = ROW_COUNT;
--   IF n <> 6 THEN RAISE EXCEPTION 'rollback: % tape rows', n; END IF;
-- END $$;
-- ROLLBACK of STEP 1 (only after the STEP 2 rollback; both columns were absent before this file):
-- ALTER TABLE public.data_contracts DROP COLUMN IF EXISTS grid_grace_s, DROP COLUMN IF EXISTS session_start_ist;
