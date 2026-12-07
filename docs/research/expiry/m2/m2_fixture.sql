-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m2/m2_fixture.sql
-- Synthetic fixture with planted walls. Not market data.
DROP TABLE IF EXISTS gamma_metrics, volatility_snapshots, gex_strike_snapshots;
CREATE OR REPLACE FUNCTION get_parameter_num(text) RETURNS numeric LANGUAGE sql AS 'SELECT NULL::numeric';
CREATE TABLE gamma_metrics(symbol text, ts timestamptz, run_id uuid, straddle_atm numeric, expiry_date date);
CREATE TABLE volatility_snapshots(symbol text, ts timestamptz, atm_iv_avg numeric);
CREATE TABLE gex_strike_snapshots(run_id uuid, symbol text, ts timestamptz, expiry_date date, dte int, strike numeric, spot numeric, oi_call numeric, oi_put numeric);
-- sigma_view = 24000 * 15.874/100 * sqrt(1/252) = 240 -> window +/-360. Strikes every 100 from 23500 to 24500.
INSERT INTO volatility_snapshots VALUES ('NIFTY','2026-11-01 00:00+00',15.874);
-- Run 1 (expiry 2026-11-24, 10:00 IST): straddle 95.76 -> sigma_priced 120 -> window +/-180.
--   put OI max inside +/-360 is 23700 (outside +/-180); inside +/-180 the max is 23900. Call max 24100 in both. -> put differs.
-- Run 2 (10:05): straddle 191.52 -> sigma_priced 240 = sigma_view -> nothing differs.
-- Run 3 (14:30): straddle 15.96 -> sigma_priced 20 -> window +/-30: only 24000 eligible, which has no put OI -> priced wall undefined.
-- Run 4 (dte 1, 2026-11-23 15:05): straddle 191.52 -> identical -> control row, no difference.
-- Run 5 (dte 1, 2026-11-23 11:00): must be absent (control keeps 15:00 onward only).
INSERT INTO gamma_metrics VALUES
 ('NIFTY','2026-11-24 04:30+00','00000000-0000-0000-0000-000000000001', 95.76,'2026-11-24'),
 ('NIFTY','2026-11-24 04:35+00','00000000-0000-0000-0000-000000000002',191.52,'2026-11-24'),
 ('NIFTY','2026-11-24 09:00+00','00000000-0000-0000-0000-000000000003', 15.96,'2026-11-24'),
 ('NIFTY','2026-11-23 09:35+00','00000000-0000-0000-0000-000000000004',191.52,'2026-11-24'),
 ('NIFTY','2026-11-23 05:30+00','00000000-0000-0000-0000-000000000005', 95.76,'2026-11-24');
INSERT INTO gex_strike_snapshots
SELECT r.run_id, 'NIFTY', r.ts, DATE '2026-11-24', r.dte, k.strike, 24000,
       CASE k.strike WHEN 24100 THEN 900 WHEN 24300 THEN 500 WHEN 24500 THEN 9999 ELSE 10 END,
       CASE k.strike WHEN 23700 THEN 900 WHEN 23900 THEN 500 WHEN 23500 THEN 9999 WHEN 24000 THEN 0 ELSE 10 END
FROM (VALUES ('00000000-0000-0000-0000-000000000001'::uuid, TIMESTAMPTZ '2026-11-24 04:30+00', 0),
             ('00000000-0000-0000-0000-000000000002'::uuid, TIMESTAMPTZ '2026-11-24 04:35+00', 0),
             ('00000000-0000-0000-0000-000000000003'::uuid, TIMESTAMPTZ '2026-11-24 09:00+00', 0),
             ('00000000-0000-0000-0000-000000000004'::uuid, TIMESTAMPTZ '2026-11-23 09:35+00', 1),
             ('00000000-0000-0000-0000-000000000005'::uuid, TIMESTAMPTZ '2026-11-23 05:30+00', 1)) AS r(run_id, ts, dte)
CROSS JOIN (SELECT generate_series(23500, 24500, 100)::numeric AS strike) k;
