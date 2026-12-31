-- APPLIED. Dhan data-API paid-until row for preopen_probe.py (TD-S110-NEW-10 part 1).
-- Stored by the operator in the SQL editor on 2026-12-30; valid_from 2026-12-30 12:36:07.353126+00 (18:06:07 IST).
-- Reconstructed, NOT the original apply text: the statement below was emitted by quote_nullable() from the live
-- row on 2026-12-31 (06:28 IST read), so it reproduces the stored row exactly, including its prose columns.
-- Re-runnable: it inserts nothing when a row with this key and valid_from exists.
-- A renewal is a new row with the old one's valid_to set (engine ruling c, 30 Dec 2026); it is not made here.
INSERT INTO public.merdian_parameters (key, value_text, value_type, category, description, valid_from, changed_by, change_reason) SELECT 'dhan.data_api.paid_until', '2027-01-27', 'text', 'broker_access', 'Last day the Dhan data-API subscription is paid for (IST). preopen_probe.py warns from 7 days before.', '2026-12-30 12:36:07.353126+00', 'operator', 'TD-S110-NEW-10 part 1; renewal due 2027-01-28' WHERE NOT EXISTS (SELECT 1 FROM public.merdian_parameters WHERE key = 'dhan.data_api.paid_until' AND valid_from = '2026-12-30 12:36:07.353126+00');
