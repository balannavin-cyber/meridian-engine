-- FIX1 FX-23b rehearsal, for any SCRATCH PostgreSQL 12+ (never production): psql -f tests/fx23b_exp_cutoff700_rehearsal.sql
-- Expected lines: E1 61 61 | E2 20001 20001 | E3 ERROR (the -745 version, inside the band) | E4 parity 0 mismatches |
-- V1 BEFORE ERROR 22003 | V2 AFTER both symbols, SENSEX 0 | V3 identical t
\set ON_ERROR_STOP 0
DROP VIEW IF EXISTS public.v_mini; DROP TABLE IF EXISTS legs;
DROP FUNCTION IF EXISTS public.exp_or_zero(double precision) CASCADE;
DROP FUNCTION IF EXISTS public.exp_or_zero_745(double precision);
CREATE FUNCTION public.exp_or_zero(x double precision) RETURNS double precision LANGUAGE sql IMMUTABLE PARALLEL SAFE
  AS $$ SELECT CASE WHEN x < -700.0 THEN 0::double precision ELSE exp(x) END $$;
CREATE FUNCTION public.exp_or_zero_745(x double precision) RETURNS double precision LANGUAGE sql IMMUTABLE PARALLEL SAFE
  AS $$ SELECT CASE WHEN x < -745.0 THEN 0::double precision ELSE exp(x) END $$;
-- the view's per-leg expression with the exp argument given directly:
--   (G(x) / sqrt(2 pi)) / (s * sigma * sqrt(t)) * oi * s^2 / 1e7
\echo == E1: every integer argument -700..-760, full expression, the engine leg (s 85000, sigma 0.10, t 1/365, oi 100000)
SELECT 'E1', count(*) AS n, count(v) AS returned FROM (
  SELECT (public.exp_or_zero(x::float8) / sqrt(2.0 * pi())) / (85000::float8 * 0.10::float8 * sqrt((1/365.0)::float8))
         * 100000::float8 * power(85000::float8, 2) / 1e7 AS v
    FROM generate_series(-760, -700) x) q;
\echo == E2: engine grid 0..-2000 step 0.1 (s 90000, sigma 5, t 0.2, oi 1)
SELECT 'E2', count(*) AS n, count(v) AS returned FROM (
  SELECT (public.exp_or_zero(-g / 10.0) / sqrt(2.0 * pi())) / (90000::float8 * 5::float8 * sqrt(0.2::float8))
         * 1::float8 * power(90000::float8, 2) / 1e7 AS v
    FROM generate_series(0, 20000) g) q;
\echo == E3: the superseded -745 cut-off through the same expression (expected: ERROR underflow)
SELECT 'E3', count(*) AS n, count(v) AS returned FROM (
  SELECT (public.exp_or_zero_745(x::float8) / sqrt(2.0 * pi())) / (85000::float8 * 0.10::float8 * sqrt((1/365.0)::float8))
         * 100000::float8 * power(85000::float8, 2) / 1e7 AS v
    FROM generate_series(-760, -700) x) q;
\echo == E4: bit-for-bit exp() at and above -700 (0 to -700 in 0.01 steps)
SELECT 'E4', count(*) FILTER (WHERE public.exp_or_zero(-g / 100.0) <> exp((-g / 100.0)::float8)) AS mismatches
  FROM generate_series(0, 70000) g;
CREATE TABLE legs (symbol text, s_grid float8, k float8, sigma float8, t_years float8, r float8, oi float8, option_type text);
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
\echo == V1: BEFORE, all symbols (expected: ERROR underflow)
SELECT 'V1', symbol, total_gex FROM public.v_mini ORDER BY 2;
CREATE TEMP TABLE before_nifty AS SELECT total_gex FROM public.v_mini WHERE symbol = 'NIFTY';
DO $fx$
DECLARE d text := pg_get_viewdef('public.v_mini'::regclass, true); n int;
BEGIN
  n := (length(d) - length(replace(d, 'exp(', ''))) / 4;
  IF n <> 1 THEN RAISE EXCEPTION 'exp( found % times', n; END IF;
  EXECUTE 'CREATE OR REPLACE VIEW public.v_mini AS' || replace(d, 'exp(', 'public.exp_or_zero(');
END $fx$;
\echo == V2: AFTER, all symbols
SELECT 'V2', symbol, total_gex FROM public.v_mini ORDER BY 2;
\echo == V3: NIFTY identical bit for bit
SELECT 'V3', (SELECT total_gex FROM public.v_mini WHERE symbol = 'NIFTY') = (SELECT total_gex FROM before_nifty) AS identical;
DROP VIEW public.v_mini; DROP TABLE legs; DROP FUNCTION public.exp_or_zero_745(double precision);
