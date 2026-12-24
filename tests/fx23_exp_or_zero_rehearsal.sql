-- FIX1 FX-23 rehearsal, for any SCRATCH PostgreSQL 12+ (never production): psql -f tests/fx23_exp_or_zero_rehearsal.sql
-- A reduced view with the same Gaussian expression as v_gex_repriced_flip. Expected: the BEFORE all-symbol read raises
-- 22003 underflow; AFTER returns both symbols (SENSEX 0); identical = t; every function cell t; mismatches_0_to_745 = 0.
-- The fix body below is the production statements 1 and 2 with the view name and the md5 precondition changed.
\set ON_ERROR_STOP 0
DROP VIEW IF EXISTS public.v_mini; DROP TABLE IF EXISTS legs; DROP FUNCTION IF EXISTS public.exp_or_zero(double precision);
CREATE TABLE legs (symbol text, s_grid float8, k float8, sigma float8, t_years float8, r float8, oi float8, option_type text);
-- normal legs (NIFTY) and one SENSEX leg built to underflow: far strike, tiny T, low sigma
INSERT INTO legs VALUES ('NIFTY', 26000, 26100, 0.12, 6/365.0, 0.05, 1000, 'CE'),
                        ('NIFTY', 26000, 25800, 0.13, 6/365.0, 0.05, 2000, 'PE'),
                        ('SENSEX', 85000, 85000*1.25, 0.06, 0.5/365.0, 0.05, 500, 'CE');
CREATE VIEW public.v_mini AS
SELECT l.symbol, sum(
         (CASE WHEN l.option_type = 'PE' THEN -1.0 ELSE 1.0 END)
         * ( exp(-0.5 * power(
               ( ln(l.s_grid / l.k) + (l.r + 0.5 * power(l.sigma, 2)) * l.t_years )
               / (l.sigma * sqrt(l.t_years)), 2))
             / sqrt(2.0 * pi()) )
           / (l.s_grid * l.sigma * sqrt(l.t_years))
         * l.oi * power(l.s_grid, 2) / 1e7) AS total_gex
  FROM legs l GROUP BY l.symbol;
\echo == BEFORE: NIFTY only (filter on symbol)
SELECT symbol, total_gex FROM public.v_mini WHERE symbol = 'NIFTY';
\echo == BEFORE: all
SELECT symbol, total_gex FROM public.v_mini ORDER BY 1;
CREATE TEMP TABLE before_nifty AS SELECT total_gex FROM public.v_mini WHERE symbol = 'NIFTY';
\set ON_ERROR_STOP 1
CREATE OR REPLACE FUNCTION public.exp_or_zero(x double precision) RETURNS double precision
  LANGUAGE sql IMMUTABLE PARALLEL SAFE
  AS $$ SELECT CASE WHEN x < -745.0 THEN 0::double precision ELSE exp(x) END $$;
DO $fx23$
DECLARE
  d  text := pg_get_viewdef('public.v_mini'::regclass, true);
  n  int;
  d2 text;
BEGIN
  n := (length(d) - length(replace(d, 'exp(', ''))) / 4;
  IF n <> 1 THEN RAISE EXCEPTION 'FX-23: exp( found % times, expected 1; nothing done', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_mini AS' || replace(d, 'exp(', 'public.exp_or_zero(');
  d2 := pg_get_viewdef('public.v_mini'::regclass, true);
  IF position('exp(' in d2) > 0 OR (length(d2) - length(replace(d2, 'exp_or_zero(', ''))) / 12 <> 1 THEN
    RAISE EXCEPTION 'FX-23: result does not hold exactly one exp_or_zero( and no exp(; rolled back';
  END IF;
  RAISE NOTICE 'FX-23 rehearsal: viewdef % -> % chars', length(d), length(d2);
END $fx23$;

\echo == AFTER: all
SELECT symbol, total_gex FROM public.v_mini ORDER BY 1;
\echo == parity NIFTY (bit-for-bit)
SELECT (SELECT total_gex FROM public.v_mini WHERE symbol='NIFTY') = (SELECT total_gex FROM before_nifty) AS identical;
\echo == function cells
SELECT public.exp_or_zero(0) = 1 AS f0, public.exp_or_zero(-700) = exp(-700::float8) AS f700,
       public.exp_or_zero(-745) = exp(-745::float8) AS f745, public.exp_or_zero(-746) = 0 AS f746, public.exp_or_zero(-1e6) = 0 AS fbig,
       public.exp_or_zero(NULL) IS NULL AS fnull,
       (SELECT count(*) FROM generate_series(0, 74500) g WHERE public.exp_or_zero(-g/100.0) <> exp((-g/100.0)::float8)) AS mismatches_0_to_745;
