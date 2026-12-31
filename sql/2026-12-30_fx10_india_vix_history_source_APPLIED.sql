-- =====================================================================================================================
-- FX-10 (fix lane, FIX1), 30 Dec 2026: india_vix_history gets a source column and a unique index on trade_date.
-- STATUS: APPLIED 31 Dec 2026, between 16:49 and 16:51 IST (operator, Supabase SQL editor, on the engine's word;
-- results reported 16:51 IST). STEP 1a as below, unchanged from #201 at 5b70476. Read-back: (a) 1957 / 175 / 1782 / 0;
-- (b) india_vix_history_pkey, india_vix_history_trade_date_key; (c) three tables, has_comment true; (d) true.
-- Not to be run again: STEP 1a's ADD COLUMN and CREATE UNIQUE INDEX fail on a second run (nothing changed).
-- Before it was applied (kept as written): PROPOSED; the operator runs it, in the Supabase SQL editor, one
-- statement (or one DO block) per run, only on the engine's word, AFTER the TD-S71-NEW-3 reader fix is on the box
-- and BEFORE capture_india_vix_close.py first runs with --apply (its insert names on_conflict=trade_date and fails
-- without the index).
--
-- Engine rulings 29-30 Dec 2026: 2c the source column, the 1,782 rows before 12 Mar 2026 stay NULL ("origin not
-- recorded"); the unique index in the same DDL; 2f table comments retiring india_vix_daily and
-- vix_percentile_reference (not dropped); the 11 Mar row unchanged here (FX-34 is separate); the DDL states whether
-- id and created_at have defaults (STEP 0: both do), and the writer never leaves created_at empty.
-- Read 29 Dec: columns id bigint NOT NULL, trade_date date NOT NULL, vix_value numeric NOT NULL, created_at
-- timestamptz NULL; only index india_vix_history_pkey (id); RLS off; no table comments; 1,957 rows 2019-01-01 to
-- 2026-11-26; duplicate trade_date 0; weekend-dated rows 7; created_at NULL on 0 rows.
-- =====================================================================================================================

-- ---------------------------------------------------------------------------------------------------------------------
-- STEP 0. READ, DONE 30 Dec 2026 (operator, SQL editor; recorded here, not to be run again):
--   created_at  column_default now()                                         is_identity NO
--   id          column_default nextval('india_vix_history_id_seq'::regclass)  is_identity NO
--   highest id 1957, sequence india_vix_history_id_seq last_value 1957.
-- Both columns fill themselves in, and the counter is not below the highest id, so the writer's insert (which omits
-- id) takes 1958 and on. NO default, identity or setval statement is needed: the former STEP 1b is removed
-- (engine, 30 Dec ~08:10 IST).
-- ---------------------------------------------------------------------------------------------------------------------
-- STEP 1a. ONE DO block. The column, the index, the 175 Fyers rows marked, the comments. It raises (and so writes
-- nothing) if the Fyers range does not hold exactly 175 rows or any trade_date is held twice.
-- ---------------------------------------------------------------------------------------------------------------------
DO $fx10$
DECLARE
  n_dup  int;
  n_fy   int;
BEGIN
  SELECT count(*) - count(DISTINCT trade_date) INTO n_dup FROM public.india_vix_history;
  IF n_dup <> 0 THEN
    RAISE EXCEPTION 'FX-10 DDL: % trade_date(s) held twice; nothing changed', n_dup;
  END IF;

  ALTER TABLE public.india_vix_history ADD COLUMN source text;
  CREATE UNIQUE INDEX india_vix_history_trade_date_key ON public.india_vix_history (trade_date);

  UPDATE public.india_vix_history
     SET source = 'fyers_history_daily (S110-16-1, loaded 16 Dec 2026)'
   WHERE trade_date BETWEEN DATE '2026-03-12' AND DATE '2026-11-26';
  GET DIAGNOSTICS n_fy = ROW_COUNT;
  IF n_fy <> 175 THEN
    RAISE EXCEPTION 'FX-10 DDL: % rows in 12 Mar to 26 Nov 2026, want 175; nothing changed', n_fy;
  END IF;

  COMMENT ON COLUMN public.india_vix_history.source IS
    'Where the close came from. NULL = one-off load before 12 Mar 2026, origin not recorded. '
    'fyers_history_daily (S110-16-1, loaded 16 Dec 2026) = 12 Mar to 26 Nov 2026, Fyers daily history. '
    'dhan_charts_historical_daily = capture_india_vix_close.py (FX-10), Dhan /v2/charts/historical IDX_I 21, '
    'adopted 30 Dec 2026 on a 175-day check against Fyers (0 days over 0.05).';
  COMMENT ON TABLE public.india_vix_history IS
    'Official India VIX close, one row per trading day (unique trade_date). Written by capture_india_vix_close.py '
    'at 08:53 IST Mon-Fri for the previous trading day; insert-only. Read live by compute_volatility_metrics_local.py '
    '(vix_percentile). The 2026-03-11 row differs from Dhan and Fyers by 0.145 (FX-34).';
  COMMENT ON TABLE public.india_vix_daily IS
    'RETIRED (FX-10, 30 Dec 2026): never written; 0 rows. The official close is in india_vix_history. Not dropped.';
  COMMENT ON TABLE public.vix_percentile_reference IS
    'RETIRED (FX-10, 30 Dec 2026): never written; 0 rows. vix_percentile is computed from india_vix_history. Not dropped.';
END
$fx10$;

-- ---------------------------------------------------------------------------------------------------------------------
-- STEP 2. READ BACK, one statement per run. Expected: 1,957 / 175 / 1,782 / 0; the index exists; four comments.
-- (c) gained ORDER BY 1 and (d) was added on 31 Dec 2026 (engine, 16:49 IST): the header promised four comments and
-- the read-back checked three. Both were run as written here at the apply.
-- ---------------------------------------------------------------------------------------------------------------------
SELECT count(*) AS n,
       count(*) FILTER (WHERE source LIKE 'fyers_history_daily%') AS fyers,
       count(*) FILTER (WHERE source IS NULL) AS no_source,
       count(*) FILTER (WHERE source = 'dhan_charts_historical_daily') AS dhan
FROM public.india_vix_history;

SELECT indexname FROM pg_indexes WHERE schemaname = 'public' AND tablename = 'india_vix_history' ORDER BY 1;

SELECT c.relname, obj_description(c.oid, 'pg_class') IS NOT NULL AS has_comment
FROM pg_class c
WHERE c.oid IN ('public.india_vix_history'::regclass, 'public.india_vix_daily'::regclass,
                'public.vix_percentile_reference'::regclass)
ORDER BY 1;

SELECT col_description('public.india_vix_history'::regclass,
       (SELECT attnum FROM pg_attribute
         WHERE attrelid = 'public.india_vix_history'::regclass AND attname = 'source')) IS NOT NULL
       AS source_has_comment;

-- ---------------------------------------------------------------------------------------------------------------------
-- ROLLBACK of STEP 1a, for the record only. Not to be run unless the engine says so, and then as its own run:
--   DROP INDEX public.india_vix_history_trade_date_key; ALTER TABLE public.india_vix_history DROP COLUMN source;
--   COMMENT ON TABLE public.india_vix_history IS NULL; COMMENT ON TABLE public.india_vix_daily IS NULL;
--   COMMENT ON TABLE public.vix_percentile_reference IS NULL;
-- ---------------------------------------------------------------------------------------------------------------------
