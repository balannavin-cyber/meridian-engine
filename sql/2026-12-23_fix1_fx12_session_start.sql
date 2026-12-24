-- FIX1 FX-12 (fix lane, drafted 2026-12-23): data_contracts.session_start_ist.
-- Why: cycle_health 14-17 Dec read futures_oi_1m MISSING at 09:15 and tape_live_cycle/label/wall MISSING at
-- 09:15 and 09:20 every day, because each product's first grid point is after the 09:15 open. These false
-- alarms hid real ones (register FX-12; FX-14 folded in). check_contracts_shadow.own_status (same commit) reads a
-- product as CLOSED before its session_start_ist; from the start on, no row today is still MISSING.
-- Order: the checker change may go first (a missing column reads as NULL: no effect); then STEP 1; then STEP 2 once
-- the FOI lane (futures_oi_1m) and the OFL lane (tape_live_cycle, tape_live_label, tape_live_wall) have confirmed
-- their intended first grid point. Engine authors and reviews; operator applies, out of hours, Supabase SQL editor.
-- Rollback: sql/2026-12-23_fix1_fx12_session_start_ROLLBACK.sql.

-- STEP 1: the column (one run).
BEGIN;
ALTER TABLE public.data_contracts ADD COLUMN IF NOT EXISTS session_start_ist time;
COMMENT ON COLUMN public.data_contracts.session_start_ist IS
'FIX1 FX-12 (2026-12-23): the IST time of the product''s first grid point on a trading day, when later than the market open. check_contracts_shadow.py reads an intraday product as CLOSED for 5-minute cycle marks before it, instead of MISSING. NULL = the product starts at the market open (09:15). From this time on, a product with no row today reads MISSING as before. Set from the owning lane''s intended first grid point, not from the first OK observed.';
COMMIT;

-- Post-check (one statement):
-- select column_name, data_type, is_nullable from information_schema.columns where table_schema = 'public' and table_name = 'data_contracts' and column_name = 'session_start_ist';

-- STEP 2: the values. NOT TO RUN until both lanes confirm. Observed first OK on 23 Dec (NIFTY): futures_oi_1m 09:20,
-- tape products 09:25. The lanes may confirm other values; write the confirmed time and its source into both lines.
-- update public.data_contracts set session_start_ist = time 'HH:MM', change_reason = change_reason || ' | FIX1 FX-12: session_start_ist HH:MM (FOI lane, <date>)' where product in ('futures_oi_1m:NIFTY', 'futures_oi_1m:SENSEX') and valid_to is null;
-- update public.data_contracts set session_start_ist = time 'HH:MM', change_reason = change_reason || ' | FIX1 FX-12: session_start_ist HH:MM (OFL lane, <date>)' where product in ('tape_live_cycle:NIFTY', 'tape_live_cycle:SENSEX', 'tape_live_label:NIFTY', 'tape_live_label:SENSEX', 'tape_live_wall:NIFTY', 'tape_live_wall:SENSEX') and valid_to is null;
