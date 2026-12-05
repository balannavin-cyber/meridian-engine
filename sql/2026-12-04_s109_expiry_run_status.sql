-- pk: lane=engine; git=meridian-engine:sql/2026-12-04_s109_expiry_run_status.sql
-- S109 (engine), DRAFT for the operator's review. Hand-off H1-A (FINAL v3, section 4.1), ruling R1-29 item 1.
-- ONE implementation of the expiry-day run status, in the database (rulings S92-G, S92-J).
-- Depends on public.expiry_contract_stop (applied 2026-12-04) and public.get_parameter_num(text).
-- Apply as postgres, ONE STATEMENT PER RUN, in order. Nothing calls the function yet.
-- Rollback: DROP FUNCTION public.expiry_run_status(text, date, timestamptz);
-- Off switch once views call it: merdian_parameters row 'expiry.status.enabled' = 0 (function then returns NULL).

-- 1. Function
CREATE FUNCTION public.expiry_run_status(p_symbol text, p_expiry_date date, p_ts timestamptz)
RETURNS text
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $f$
  SELECT CASE
           WHEN COALESCE(public.get_parameter_num('expiry.status.enabled'), 1) = 0 THEN NULL
           WHEN p_symbol IS NULL OR p_expiry_date IS NULL OR p_ts IS NULL THEN NULL
           WHEN x.exchange IS NULL THEN NULL                                   -- not an index this table covers
           WHEN (p_ts AT TIME ZONE 'Asia/Kolkata')::date <> p_expiry_date THEN NULL   -- not the contract's last day
           WHEN s.stop_time_ist IS NULL THEN 'STOP_UNKNOWN'                    -- expiry-day run, no regime row: never a default
           WHEN (p_ts AT TIME ZONE 'Asia/Kolkata')::time >= s.stop_time_ist THEN 'POST_STOP'
           WHEN (p_ts AT TIME ZONE 'Asia/Kolkata')::time >= s.stop_time_ist - interval '30 minutes' THEN 'LATE_EXPIRY'
           ELSE NULL
         END
    FROM (SELECT CASE p_symbol WHEN 'NIFTY' THEN 'NSE' WHEN 'SENSEX' THEN 'BSE' END AS exchange) x
    LEFT JOIN public.expiry_contract_stop s
      ON s.exchange = x.exchange
     AND s.valid_from <= p_expiry_date
     AND (s.valid_to IS NULL OR s.valid_to >= p_expiry_date);
$f$;

-- 2. Access: the function reads a table the Board's role cannot; it runs with its owner's rights and
--    returns one word. EXECUTE only to the reading roles.
REVOKE ALL ON FUNCTION public.expiry_run_status(text, date, timestamptz) FROM PUBLIC, anon, authenticated;

-- 3.
GRANT EXECUTE ON FUNCTION public.expiry_run_status(text, date, timestamptz) TO merdian_ro, marketview_ro, service_role;

-- 4.
COMMENT ON FUNCTION public.expiry_run_status(text, date, timestamptz) IS
  'S109 / H1-A. Status of a run on the expiring contract''s last day, from public.expiry_contract_stop: LATE_EXPIRY = stop minus 30 minutes <= run < stop; POST_STOP = run >= stop (the contract has stopped trading); STOP_UNKNOWN = expiry-day run with no regime row; NULL = any other run, a symbol other than NIFTY / SENSEX, or the parameter expiry.status.enabled = 0. p_ts is compared in IST. While a status is set, a pin computed on that run is kept for diagnostics and is not shown as authoritative (expiry lane H1 FINAL v3, 4.3). SECURITY DEFINER with a fixed search_path: callers need EXECUTE only.';

-- 5. Post-apply check, ONE execution. Expected values written by hand from the definition BEFORE any run:
--    role_now postgres | n_cases 20 | n_wrong 0 | wrong (empty) | anon_exec false | authenticated_exec false
--    ro_exec true | marketview_exec true
WITH cases(n, sym, exp, ts, want) AS (VALUES
  ( 1, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 14:55+05:30', NULL),
  ( 2, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 14:59:59+05:30', NULL),
  ( 3, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 15:00+05:30', 'LATE_EXPIRY'),
  ( 4, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 15:25+05:30', 'LATE_EXPIRY'),
  ( 5, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 15:30+05:30', 'POST_STOP'),
  ( 6, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 15:40+05:30', 'POST_STOP'),
  ( 7, 'NIFTY',  DATE '2026-12-01', TIMESTAMPTZ '2026-12-01 15:05+05:30', NULL),
  ( 8, 'NIFTY',  DATE '2026-12-01', TIMESTAMPTZ '2026-12-01 15:10+05:30', 'LATE_EXPIRY'),
  ( 9, 'NIFTY',  DATE '2026-12-01', TIMESTAMPTZ '2026-12-01 15:35+05:30', 'LATE_EXPIRY'),
  (10, 'NIFTY',  DATE '2026-12-01', TIMESTAMPTZ '2026-12-01 15:40+05:30', 'POST_STOP'),
  (11, 'SENSEX', DATE '2026-12-03', TIMESTAMPTZ '2026-12-03 15:10+05:30', 'LATE_EXPIRY'),
  (12, 'SENSEX', DATE '2026-12-10', TIMESTAMPTZ '2026-12-10 15:00+05:30', 'LATE_EXPIRY'),
  (13, 'NIFTY',  DATE '2026-07-28', TIMESTAMPTZ '2026-07-28 15:00+05:30', 'LATE_EXPIRY'),
  (14, 'NIFTY',  DATE '2026-07-28', TIMESTAMPTZ '2026-07-28 15:30+05:30', 'POST_STOP'),
  (15, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-07 15:35+05:30', NULL),   -- day before expiry
  (16, 'SENSEX', DATE '2026-12-10', TIMESTAMPTZ '2026-12-08 15:35+05:30', NULL),   -- other index's expiry day
  (17, 'NIFTY',  DATE '2025-03-27', TIMESTAMPTZ '2025-03-27 15:20+05:30', 'STOP_UNKNOWN'),  -- before the table's first row
  (18, 'BANKNIFTY', DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 15:35+05:30', NULL),
  (19, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 09:30:00+00', 'LATE_EXPIRY'),   -- 15:00 IST given in UTC
  (20, 'NIFTY',  DATE '2026-12-08', TIMESTAMPTZ '2026-12-08 10:10:06+00', 'POST_STOP')      -- the 15:40 cycle, in UTC
), got AS (
  SELECT n, want, public.expiry_run_status(sym, exp, ts) AS got FROM cases
)
SELECT current_user AS role_now,
       count(*) AS n_cases,
       count(*) FILTER (WHERE got IS DISTINCT FROM want) AS n_wrong,
       COALESCE(string_agg(n::text || ':' || COALESCE(got, 'NULL'), ', ' ORDER BY n) FILTER (WHERE got IS DISTINCT FROM want), '') AS wrong,
       has_function_privilege('anon', 'public.expiry_run_status(text, date, timestamptz)', 'execute') AS anon_exec,
       has_function_privilege('authenticated', 'public.expiry_run_status(text, date, timestamptz)', 'execute') AS authenticated_exec,
       has_function_privilege('merdian_ro', 'public.expiry_run_status(text, date, timestamptz)', 'execute') AS ro_exec,
       has_function_privilege('marketview_ro', 'public.expiry_run_status(text, date, timestamptz)', 'execute') AS marketview_exec
  FROM got;
