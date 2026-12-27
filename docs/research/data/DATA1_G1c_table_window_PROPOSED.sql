-- MR-DATA gate G1c (plan section 14.2; engine ruling of 27 Dec 2026). PROPOSED: for the engine's review. NOT to be applied before its word.
-- Supabase SQL editor, as postgres, one execution. Touches one check of this lane's own proof table; no row is changed.
-- The proof table accepts six windows today. This adds the four G1c weeks, NIFTY only: 19 to 23 May, 18 to 22 Aug, 10 to 14 Nov 2025 and
-- 19 to 23 Jan 2026. All four are in the older year, outside the reserve, the hold-out and the reserved index-days.
-- The new check is tested against every row already there. The table stays temporary: it is dropped whole after the gates.
-- Undo: run the same statement without the last four lines, after deleting the rows of these four weeks.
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
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-05-19' AND date '2025-05-23' AND underlying = 'NIFTY')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-08-18' AND date '2025-08-22' AND underlying = 'NIFTY')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-11-10' AND date '2025-11-14' AND underlying = 'NIFTY')
    OR ((asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-01-19' AND date '2026-01-23' AND underlying = 'NIFTY')
);
COMMIT;
