import json, subprocess, sys
sys.path.insert(0, '.')
import backfill_cycle as bc
V = json.load(open('views_live_20261207.json')); DEFS = {k: v['def'] for k, v in V.items()}
def q(sql):
    p = subprocess.run(["psql","-h","/tmp/pgs","-p","5499","-U","postgres","-d","hv","-v","ON_ERROR_STOP=1","-qtA"],
                       input=sql, capture_output=True, text=True)
    if p.returncode: raise SystemExit(p.stderr)
    return p.stdout
A = '11111111-1111-1111-1111-111111111111'; B = '22222222-2222-2222-2222-222222222222'
TA, TB = '2026-12-07 09:35:06+00', '2026-12-07 09:40:06+00'
def load_run(run, ts, spot, shift):
    q(f"""
INSERT INTO gex_strike_snapshots (id, run_id, symbol, ts, expiry_date, dte, strike, spot, oi_call, oi_put, gex_cr, gamma_call, gamma_put)
SELECT row_number() over () + {shift}, '{run}', 'SENSEX', '{ts}', '2026-12-10', 3, k, {spot},
       (1000 + ((k*7 + {shift}) % 900))::bigint, (1200 + ((k*11 + {shift}) % 800))::bigint,
       (CASE WHEN (k/100)::int % 3 = 0 THEN -1 ELSE 1 END) * (50 + ((k*13 + {shift}) % 400))::numeric,
       0.0001, 0.0001
  FROM generate_series({spot}-3000, {spot}+3000, 100) k;
INSERT INTO volatility_snapshots VALUES ('SENSEX', '{ts}', {14 + shift/1000});
INSERT INTO option_chain_snapshots (symbol, ts, expiry_date, strike, option_type, iv, oi, gamma, spot, run_id)
SELECT 'SENSEX', '{ts}', '2026-12-10', k, ot, (14 + abs(k-{spot})/{spot}*100)::numeric, (1000 + ((k*3+{shift}) % 700))::numeric,
       (0.0004*exp(-power((k-{spot})/({spot}*0.01),2)) + 1e-6)::numeric, {spot}, '{run}'
  FROM generate_series({spot}-3000, {spot}+3000, 100) k, (VALUES ('CE'),('PE')) o(ot);
""")
q("""INSERT INTO index_futures_snapshots SELECT 'SENSEX', ts, '2026-12-24', 84500, 84100
     FROM generate_series(timestamptz '2026-12-07 04:00+00', timestamptz '2026-12-07 09:35+00', interval '30 min') ts;""")
load_run(A, TA, 84100, 0)
COLS = {
 "v_gex_strike_rank": "*", "v_gex_concentration": "*", "v_gex_strike_walls": "*", "v_gex_strike_pin_zone": "*",
 "v_gex_max_pain": "symbol,run_id,ts,expiry_date,dte,candidate_strike,total_pain,max_pain_strike,max_pain_value,side,n_strikes,call_oi_coverage_pct,put_oi_coverage_pct,stale_floor_min_used",
 "v_gex_pin_maxpain": "symbol,run_id,ts,expiry_date,dte,spot,sigma,atm_iv_used,max_pain_strike,peak_pin_strike,pin_lower,pin_upper,strike_step,gap_points,gap_strikes,gap_sigma,max_pain_spot_sigma,peak_pin_spot_sigma,max_pain_in_pin_band,max_pain_in_corridor,corridor_state,corridor_width_sigma,pin_n_strikes,tau_used,chain_n_strikes,call_oi_coverage_pct,put_oi_coverage_pct,sigma_overstated_expiry_day,expiry_status",
}
q("CREATE TABLE snap AS SELECT 1 AS x WHERE false;")
for v, cols in COLS.items():
    q(f"CREATE TABLE before_{v} AS SELECT {cols} FROM {v} WHERE symbol='SENSEX';")
q("CREATE TABLE before_flip AS SELECT * FROM v_gex_repriced_flip WHERE symbol='SENSEX';")
nA = {v: int(q(f"SELECT count(*) FROM before_{v}")) for v in COLS}
print("rows from live views while A is newest:", nA, "flip:", q("SELECT count(*)||' '||status FROM before_flip GROUP BY status").strip())
load_run(B, TB, 84300, 500)
print("live walls now show run:", q("SELECT DISTINCT left(run_id::text,8) FROM v_gex_strike_walls WHERE symbol='SENSEX'").strip())
sc = bc.Scoped(DEFS); sc.set_run('SENSEX', A, '2026-12-07T09:35:06+00:00', '2026-12-07T09:36:10+00:00')
bad = 0
for v, cols in COLS.items():
    s = sc._sql(v)
    d = q(f"""SELECT (SELECT count(*) FROM (SELECT {cols} FROM ({s}) z WHERE symbol='SENSEX' EXCEPT ALL SELECT * FROM before_{v}) a)
                 ||'/'||(SELECT count(*) FROM (SELECT * FROM before_{v} EXCEPT ALL SELECT {cols} FROM ({s}) z WHERE symbol='SENSEX') b)
                 ||' rows='||(SELECT count(*) FROM ({s}) z)""").strip()
    print(f"  {v}: scoped(A) vs live-when-A-newest differ {d}")
    bad += d.split(' ')[0] != '0/0'
fs = bc.scope_repriced_flip(DEFS['v_gex_repriced_flip'], 'SENSEX', '2026-12-07T09:35:06+00:00')
d = q(f"""SELECT (SELECT count(*) FROM (SELECT * FROM ({fs}) z EXCEPT ALL SELECT * FROM before_flip) a)||'/'||
              (SELECT count(*) FROM (SELECT * FROM before_flip EXCEPT ALL SELECT * FROM ({fs}) z) b)""").strip()
print(f"  v_gex_repriced_flip: differ {d}"); bad += d != '0/0'
age = q(f"SELECT DISTINCT snapshot_age_min||' '||is_fresh FROM ({sc._sql('v_gex_max_pain')}) z").strip()
print("  max pain age with now=ts+64s:", age, "(expect 1.1 true)")
bad += age != '1.1 true'
# mutant: a scoping that silently keeps 'newest run' must be caught
mut = bc._body(DEFS['v_gex_strike_walls'])
d = q(f"""SELECT count(*) FROM (SELECT * FROM ({mut}) z WHERE symbol='SENSEX' EXCEPT ALL SELECT * FROM before_v_gex_strike_walls) a""").strip()
print("  control: UNSCOPED live walls vs before (must differ):", d); bad += d == '0'
print("SCOPE TEST", "PASS" if bad == 0 else f"FAIL ({bad})")
