-- FX-67 (FIX1): comment on public.instruments.lot_size, so no reader takes its per-symbol figure for sizing.
-- STATUS: APPLIED 31 Dec 2026, between 16:49 and 16:51 IST (operator, Supabase SQL editor, on the engine's
-- word of 16:49 IST; results reported 16:51 IST). Read-back returned the text below exactly.
-- Why: instruments holds one lot size per symbol (NIFTY 65, SENSEX 20, read 31 Dec 2026 09:01 IST); SENSEX
-- contracts expiring after 31 Dec 2026 are 25. Its only code readers are two S31 research scripts
-- (s31_no_gate_pnl_test.py, s31_working_back_test.py) and a comment in the DEX view.
-- Safe to run again (COMMENT replaces the comment).

COMMENT ON COLUMN public.instruments.lot_size IS
  'One lot size per symbol, not by expiry: NIFTY 65, SENSEX 20 as stored. SENSEX contracts expiring after 31 Dec 2026 are 25. Not for sizing: use merdian_utils.lot_size_for(symbol, expiry), or public.contract_lot_sizes by first_expiry (FX-67, 31 Dec 2026).';

-- READ BACK (one statement): expect the text above.
SELECT col_description('public.instruments'::regclass,
       (SELECT attnum FROM pg_attribute WHERE attrelid = 'public.instruments'::regclass AND attname = 'lot_size')) AS lot_size_comment;
