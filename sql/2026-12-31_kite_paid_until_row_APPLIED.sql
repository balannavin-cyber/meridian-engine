-- APPLIED. Kite Connect paid-until row for preopen_probe.py (engine order 30 Dec 2026; PR #209).
-- Stored by the operator in the SQL editor on 2026-12-31; valid_from 2026-12-31 00:50:13.825277+00 (06:20:13 IST).
-- 2027-01-22 is the last safe day (Kite Connect expires Sat 2027-01-23): the 7-day WARN starts Fri 2027-01-15.
-- Reconstructed, NOT the original apply text: the statement below was emitted by quote_nullable() from the live
-- row on 2026-12-31 (06:28 IST read), so it reproduces the stored row exactly, including its prose columns.
-- Re-runnable: it inserts nothing when a row with this key and valid_from exists.
-- A renewal is a new row with the old one's valid_to set (engine ruling c, 30 Dec 2026); it is not made here.
INSERT INTO public.merdian_parameters (key, value_text, value_type, category, description, valid_from, changed_by, change_reason) SELECT 'kite.connect.paid_until', '2027-01-22', 'text', 'broker_access', 'Last safe day of the Kite Connect subscription (IST). preopen_probe.py warns from 7 days before.', '2026-12-31 00:50:13.825277+00', 'operator', 'engine order 30 Dec 2026; Kite Connect expires 2027-01-23' WHERE NOT EXISTS (SELECT 1 FROM public.merdian_parameters WHERE key = 'kite.connect.paid_until' AND valid_from = '2026-12-31 00:50:13.825277+00');
