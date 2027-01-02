-- FX-69 (FIX1): the contamination row for 1 Jan 2027's market breadth, AS APPLIED by the engine on 2 Jan 2027
-- (one row returned, 7 tables). Recorded verbatim from fix_lane_record_2027-01-02.md. Already run; safe to run
-- again (WHERE NOT EXISTS), but not to be run again.

INSERT INTO public.data_contamination_ranges
  (contamination_id, field_scope, contamination_start, contamination_end, affected_tables,
   root_cause, remediation, created_session, notes, symbols)
SELECT
  'BREADTH-PREVCLOSE-STALE-2027-01-01',
  'Market breadth measured against the wrong previous closes: market_breadth_intraday and breadth_intraday_history (every figure); weighted_constituent_breadth_snapshots (every figure built on a price change); and what was carried from them into momentum_snapshots (breadth_score_change and the advance-decline delta), market_state_snapshots (breadth_features, wcb_features), signal_snapshots (breadth and wcb fields, and what was decided from them) and shadow_signal_snapshots_v3.',
  '2027-01-01 11:25:00+05:30'::timestamptz,
  '2027-01-01 13:30:00+05:30'::timestamptz,
  '{market_breadth_intraday,breadth_intraday_history,weighted_constituent_breadth_snapshots,momentum_snapshots,market_state_snapshots,signal_snapshots,shadow_signal_snapshots_v3}'::text[],
  'Kite login at 11:24 IST, feed from 11:25:02. refresh_equity_intraday_last.py failed at 09:05 and ran again at 13:23:25 (1,316 rows). Until then equity_intraday_last held the closes loaded on 31 Dec 2026, which are those of 30 Dec.',
  'None yet. FX-69 is to rebuild the breadth rows after a proof. Signals are not recomputed: they record what was known at the time.',
  'S111 / FIX1',
  'The end is 13:30, not 13:24: the cycle after the repair still compares a right breadth row with a wrong one. From 09:15 to 11:25 there are no breadth rows; that is absence and not covered here.',
  NULL
WHERE NOT EXISTS (
  SELECT 1 FROM public.data_contamination_ranges
  WHERE contamination_id = 'BREADTH-PREVCLOSE-STALE-2027-01-01')
RETURNING contamination_id, contamination_start, contamination_end, array_length(affected_tables, 1) AS n_tables;
