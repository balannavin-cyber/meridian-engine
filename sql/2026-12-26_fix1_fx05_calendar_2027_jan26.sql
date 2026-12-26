-- pk: lane=fix; FX-05 (FIX1, 2026-12-26). Run by the operator in the Supabase SQL editor, ONE statement a run.
-- Why: the seeder upserts open days but inserts closed days with ignore-duplicates, so a row it already wrote as
-- open is never turned closed by a later holiday-list change (as with 25 Dec 2026, FX-04). On 26 Dec the table held
-- 2027 rows to 2027-01-29 and read 2027-01-26 (Republic Day) as open. This is the one 2027 holiday row that exists
-- today; the other nine are written closed by the seeder from the corrected json when their dates come into range.
-- Source: NSE/FAOP/78112 and BSE notice 20261222-8, both 22 Dec 2026.

-- Statement 1 (the change; touches at most one row, and only while it still reads open):
update public.trading_calendar
   set is_open = false, open_time = null, close_time = null, final_eod_ltp_time = null,
       holiday_name = 'Republic Day', notes = 'closed (FX-05, NSE/FAOP/78112, BSE 20261222-8)'
 where trade_date = '2027-01-26' and is_open;

-- Statement 2 (read-back; expect one row: is_open false, Republic Day):
-- select trade_date, is_open, holiday_name, notes from public.trading_calendar where trade_date = '2027-01-26';

-- Rollback (only if wrong): set is_open = true and the times back as the seeder wrote them for an ordinary weekday.
