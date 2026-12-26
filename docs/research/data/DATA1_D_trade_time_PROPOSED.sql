-- MR-DATA DATA1, question D (26 Dec 2026). ACCEPTED by the engine the same day (review of 263cebd). Applied by the operator.
-- Supabase SQL editor, as postgres, one execution. Touches only this lane's two tables.
-- Why: Fyers fills a minute without a trade with a copy of the bar before it. bar_ts proves a row holds nothing later than its
-- mark; it does not say how old the reading is. trade_ts does: the start of the last bar WITH VOLUME that day, or empty.
-- The tables are emptied and loaded again from the second cut: the load role cannot change rows, and must not be able to.
-- The second cut is compared with the first, row by row: only the new column may differ. Gate G1a does not read trade_ts.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
END $v$;
TRUNCATE public.data1_overlap_bars, public.data1_next_expiry_fill;
ALTER TABLE public.data1_overlap_bars ADD COLUMN trade_ts timestamptz,
  ADD CONSTRAINT data1_overlap_trade CHECK (trade_ts <= bar_ts AND (trade_ts AT TIME ZONE 'Asia/Kolkata')::date = (asof_ts AT TIME ZONE 'Asia/Kolkata')::date);
ALTER TABLE public.data1_next_expiry_fill ADD COLUMN trade_ts timestamptz,
  ADD CONSTRAINT data1_fill_trade CHECK (trade_ts <= bar_ts AND (trade_ts AT TIME ZONE 'Asia/Kolkata')::date = (asof_ts AT TIME ZONE 'Asia/Kolkata')::date);
COMMENT ON COLUMN public.data1_overlap_bars.trade_ts IS 'Start (true UTC) of the last 1-minute bar with volume that day, finished by asof_ts. Empty: no trade yet that day. This is the age of price and open interest; bar_ts is not, because Fyers copies the last bar into quiet minutes.';
COMMENT ON COLUMN public.data1_next_expiry_fill.trade_ts IS 'As data1_overlap_bars.trade_ts.';
COMMIT;
