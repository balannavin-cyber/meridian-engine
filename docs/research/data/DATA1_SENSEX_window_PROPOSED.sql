-- MR-DATA step 4, SENSEX (engine, 31 Dec 2026). PROPOSED: for the engine's review. NOT to be applied before its word.
-- Supabase SQL editor, as postgres, one execution. Touches one check of this lane's own proof table; no row is changed.
-- The proof table takes nine of its windows for NIFTY only: 2 to 13 November 2026 and eight weeks of the older year. This opens the same nine to SENSEX. No date is added.
-- 30 October 2026 (the anchor) and the four October closes lie in the fifth window, which was never for NIFTY alone. All dates are outside the reserve (30 Mar to 22 May 2026),
-- the hold-out (25 May to 21 Aug 2026) and the reserved index-days (SENSEX: from 1 Dec 2026).
-- The new check is tested against every row already there, about 5.4 million, and the table is locked for that long; nobody else reads it. It stops if the check is not the expected one.
-- Undo: DATA1_overlap_four_weeks_window_PROPOSED.sql, after deleting the SENSEX rows of these nine windows.
BEGIN;
SET LOCAL lock_timeout = '10s';
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
  IF (SELECT count(*) FROM pg_constraint WHERE conrelid = 'public.data1_overlap_bars'::regclass AND conname = 'data1_overlap_window' AND pg_get_constraintdef(oid) LIKE '%2026-02-13%' AND pg_get_constraintdef(oid) LIKE '%NIFTY%') <> 1
    THEN RAISE EXCEPTION 'data1: the window is not the one of 29 Dec; nothing is changed'; END IF;
END $v$;
ALTER TABLE public.data1_overlap_bars DROP CONSTRAINT data1_overlap_window, ADD CONSTRAINT data1_overlap_window CHECK (
       (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-06-16' AND date '2025-06-20'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-09-15' AND date '2025-09-19'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-12-15' AND date '2025-12-19'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-03-09' AND date '2026-03-13'
    OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-10-05' AND date '2026-10-30'
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-11-02' AND date '2026-11-13')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-05-19' AND date '2025-05-23')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-08-18' AND date '2025-08-22')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-11-10' AND date '2025-11-14')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-01-19' AND date '2026-01-23')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-04-21' AND date '2025-04-25')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-07-14' AND date '2025-07-18')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-10-13' AND date '2025-10-17')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-02-09' AND date '2026-02-13')
);
COMMIT;
