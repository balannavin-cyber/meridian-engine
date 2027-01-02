-- FX-69 (FIX1): the copy of equity_intraday_last taken for the FX-69 proof (P1 and Part 1), AS APPLIED by the engine
-- on 2 Jan 2027 at about 05:15 IST. Read back: 1,385 rows, 1,316 loaded on 1 Jan; row security on; anon and
-- authenticated cannot read it. Recorded verbatim from fix_lane_record_2027-01-02.md. Already run: NOT to be run
-- again (CREATE TABLE fails on a second run). Drop the table when FX-69 closes, on the engine's word.

DO $c$
BEGIN
  IF (SELECT count(*) FROM public.equity_intraday_last
      WHERE ts >= '2027-01-01 13:20:00+05:30' AND ts < '2027-01-02 00:00:00+05:30') < 1300 THEN
    RAISE EXCEPTION 'STOPPED: the closes loaded on 1 Jan are not there';
  END IF;
  CREATE TABLE public.equity_intraday_last_copy_20270102 AS
    SELECT ticker, last_price, ts FROM public.equity_intraday_last;
  ALTER TABLE public.equity_intraday_last_copy_20270102 ENABLE ROW LEVEL SECURITY;
  ALTER TABLE public.equity_intraday_last_copy_20270102 ADD PRIMARY KEY (ticker);
  REVOKE ALL ON public.equity_intraday_last_copy_20270102 FROM PUBLIC, anon, authenticated;
  COMMENT ON TABLE public.equity_intraday_last_copy_20270102 IS
    'FX-69 proof: copy of equity_intraday_last, closes of 31 Dec 2026 loaded 1 Jan 2027 13:23 IST. Drop when FX-69 closes.';
END
$c$;
