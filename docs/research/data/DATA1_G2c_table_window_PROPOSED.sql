-- MR-DATA gate G2c (engine ruling of 26 Dec 2026, item 3). PROPOSED: for the engine's review. NOT to be applied before its word.
-- Supabase SQL editor, as postgres, one execution. Touches one check of this lane's own proof table; no row is changed.
-- The proof table accepts only the five pulled windows. This adds a sixth: 2 to 13 November 2026 (NIFTY, free days, before 26 Nov).
-- 30 October 2026, the anchor, is already inside the fifth window. The new check is tested against every row already there.
-- Undo: run the same statement with the sixth line removed, after deleting the November rows.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
END $v$;
ALTER TABLE public.data1_overlap_bars DROP CONSTRAINT data1_overlap_window, ADD CONSTRAINT data1_overlap_window CHECK (
       (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-06-16' AND date '2025-06-20'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-09-15' AND date '2025-09-19'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-12-15' AND date '2025-12-19'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-03-09' AND date '2026-03-13'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-10-05' AND date '2026-10-30'
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-11-02' AND date '2026-11-13' AND underlying = 'NIFTY')
);
COMMIT;
