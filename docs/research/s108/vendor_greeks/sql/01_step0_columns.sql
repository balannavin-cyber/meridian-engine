-- Vendor-greeks study, statement 1 of 9. Pre-registration: engine_prereg_vendor_greeks_FROZEN_2026-11-27.md
-- (sha256 1419b1e52ae149c02bf6c7da2433806e0414adafac257900b60294f6737c0de5). Read-only. Run once, outside 08:30-15:40 IST.
-- Step 0a: the columns the study reads exist, with their types. Catalogue only.
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND ((table_name = 'option_chain_snapshots' AND column_name IN ('run_id', 'symbol', 'ts', 'expiry_date', 'strike', 'option_type', 'spot', 'iv', 'gamma', 'vega', 'bid', 'ask', 'ltp'))
    OR (table_name = 'gamma_metrics' AND column_name IN ('run_id', 'symbol', 'ts')))
ORDER BY table_name, column_name;
