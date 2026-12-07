-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/cov2.sql
WITH b AS (
  SELECT CASE WHEN o.instrument_id = (SELECT id FROM instruments WHERE symbol = 'NIFTY') THEN 'NIFTY' ELSE 'SENSEX' END AS symbol,
         o.trade_date AS d, o.expiry_date, o.bar_ts, o.oi, o.close
  FROM hist_option_bars_1m o
  WHERE (o.instrument_id = (SELECT id FROM instruments WHERE symbol = 'NIFTY')
         AND o.trade_date IN (DATE '2026-03-23', DATE '2026-03-24'))
     OR (o.instrument_id = (SELECT id FROM instruments WHERE symbol = 'SENSEX')
         AND o.trade_date IN (DATE '2026-03-23', DATE '2026-03-24', DATE '2026-03-25'))
), bf AS (
  SELECT symbol, d, min(expiry_date) FILTER (WHERE expiry_date >= d) AS front
  FROM b GROUP BY symbol, d
)
SELECT b.symbol, b.d::text AS day, f.front, (f.front = b.d) AS bar_is_expiry,
       count(*) FILTER (WHERE b.expiry_date = f.front)                  AS bar_rows,
       count(DISTINCT b.bar_ts) FILTER (WHERE b.expiry_date = f.front)  AS bar_minutes,
       count(*) FILTER (WHERE b.expiry_date = f.front AND b.oi > 0)     AS bar_oi_pos,
       count(*) FILTER (WHERE b.expiry_date = f.front AND b.close > 0)  AS bar_px_pos,
       to_char(min(b.bar_ts) AT TIME ZONE 'UTC', 'HH24:MI')             AS bar_first_label,
       to_char(max(b.bar_ts) AT TIME ZONE 'UTC', 'HH24:MI')             AS bar_last_label
FROM b JOIN bf f ON f.symbol = b.symbol AND f.d = b.d
GROUP BY b.symbol, b.d, f.front
ORDER BY b.symbol, b.d;
