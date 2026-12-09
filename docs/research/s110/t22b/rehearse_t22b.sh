set -u
P="psql -h /tmp/pgs -p 5499 -U postgres -v ON_ERROR_STOP=1 -qtA"
$P -c "TRUNCATE option_chain_snapshots, index_futures_snapshots;"
$P <<'SQL'
INSERT INTO index_futures_snapshots (symbol, ts, expiry_date, futures_price, spot_price)
SELECT sym, ts, fexp, sp*1.004, sp FROM
 (VALUES ('NIFTY', date '2026-12-29', 25800.0::numeric), ('SENSEX', date '2026-12-24', 84100.0::numeric)) v(sym,fexp,sp),
 generate_series(timestamptz '2026-12-07 04:00Z', timestamptz '2026-12-07 09:30Z', interval '30 min') ts;
INSERT INTO option_chain_snapshots (symbol, ts, expiry_date, strike, option_type, iv, oi, gamma, spot)
SELECT sym, ts, e.fexp, k::numeric, ot, (14 + abs(k - sp)/sp*100)::numeric, (1000 + (k % 700))::numeric,
       (0.0004 * exp(-power((k - sp)/(sp*0.01), 2)) + 1e-6)::numeric, sp
  FROM (VALUES ('NIFTY', 25800.0::numeric, 50, date '2026-12-08', date '2026-12-15'),
               ('SENSEX', 84100.0::numeric, 100, date '2026-12-10', date '2026-12-17')) v(sym,sp,step,e1,e2),
       LATERAL (VALUES (e1), (e2)) e(fexp),
       LATERAL generate_series((sp - 40*step)::int, (sp + 40*step)::int, step) k,
       (VALUES ('CE'), ('PE')) o(ot),
       (VALUES (timestamptz '2026-12-07 09:25Z'), (timestamptz '2026-12-07 09:30Z')) t(ts);
SQL
for n in v_dex_repriced_zero v_gex_greeks_l2_leg v_iv_surface; do
  $P -f live_$n.sql
  echo "== $n"
  echo -n "T0 good data, live view rows by symbol: "; $P -c "SELECT string_agg(symbol||'='||c, ',' ORDER BY symbol) FROM (SELECT symbol, count(*) c FROM $n GROUP BY 1) x"
  $P -c "UPDATE option_chain_snapshots SET spot = 0 WHERE symbol = 'SENSEX' AND ts = '2026-12-07 09:30Z'"
  echo -n "T1 zero SENSEX spot, LIVE view, NIFTY rows: "; $P -c "SELECT count(*) FROM $n WHERE symbol = 'NIFTY'" 2>&1 | tail -1
  $P -f new_$n.sql
  echo -n "T2 zero SENSEX spot, NEW view rows by symbol: "; $P -c "SELECT coalesce(string_agg(symbol||'='||c, ',' ORDER BY symbol),'none') FROM (SELECT symbol, count(*) c FROM $n GROUP BY 1) x" 2>&1 | tail -1
  $P -c "UPDATE option_chain_snapshots SET spot = 84100.0 WHERE symbol = 'SENSEX'"
  echo -n "T3 good data, NEW vs ORIGINAL EXCEPT ALL both ways: "
  $P -c "SELECT (SELECT count(*) FROM (SELECT * FROM $n EXCEPT ALL SELECT * FROM orig_$n) a)||'/'||(SELECT count(*) FROM (SELECT * FROM orig_$n EXCEPT ALL SELECT * FROM $n) b)||' rows='||(SELECT count(*) FROM $n)"
  echo -n "NEW len/md5/opts: "; $P -c "SELECT length(d)||' '||md5(d)||' '||coalesce((SELECT reloptions::text FROM pg_class WHERE oid='public.$n'::regclass),'null') FROM (SELECT pg_get_viewdef('public.$n'::regclass, true) d) x"
done
