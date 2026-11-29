"""Synthetic gex_strike_snapshots + gex_run_v2 (via the real gamma_v2 module) with planted effects. Writes gss.csv, grv.csv."""
import sys, csv, math, random, uuid, datetime as dt
sys.path.insert(0, "/tmp/eng")
from merdian_compute import gamma_v2 as G
random.seed(20261129)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
gss = csv.writer(open("gss.csv", "w", newline="")); grv = csv.writer(open("grv.csv", "w", newline=""))
gss.writerow(["run_id","symbol","ts","expiry_date","dte","strike","spot","gamma_call","gamma_put","oi_call","oi_put","gex_cr"])
grv.writerow(["run_id","symbol","ts","expiry_date","dte","spot","net_cr","net_top_share","gross_band_cr","gross_top_share","gross_hhi","n_map","n_zero","rule_version"])
spot = {"NIFTY": 25000.0, "SENSEX": 82000.0}; step = {"NIFTY": 50, "SENSEX": 100}; wd = {"NIFTY": 1, "SENSEX": 3}
d = dt.date(2026, 9, 28); end = dt.date(2026, 11, 14); nr = 0
while d < end:
    if d.weekday() < 5:
        for sym in spot:
            spot[sym] *= math.exp(random.gauss(0, 0.007))
            exp = d + dt.timedelta(days=(wd[sym] - d.weekday()) % 7); dte = (exp - d).days
            for m in [8*60+40, 9*60+10] + list(range(9*60+15, 15*60+30, 25)) + [15*60+30, 15*60+35]:
                s = round(spot[sym] * math.exp(random.gauss(0, 0.002)), 2)
                ts = dt.datetime.combine(d, dt.time(m // 60, m % 60), IST)
                T = max(dte + (15.5*60 - m) / 1440.0, 0.02) / 365.0; sig = 0.13; sd = sig * math.sqrt(T)
                rid = str(uuid.uuid4()); rows = []
                k0 = round(s / step[sym]) * step[sym]
                heavy_far = (d.day % 4 == 0)          # plant: on some days a big far-strike OI wall, so the guard matters
                for i in range(-60, 61):
                    k = k0 + i * step[sym] * (2 if sym == "NIFTY" else 4)
                    d1 = (math.log(s / k) + sd * sd / 2) / sd
                    g = math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi) / (s * sd)
                    gc = round(g * random.uniform(0.9, 1.1), 5); gp = round(g * random.uniform(0.9, 1.1), 5)
                    dist = abs(k - s) / s
                    if dist > 0.05 and dte >= 3: gc = round(gc + random.choice([0, 0, 6e-5, 9e-5]) * (25000 / s), 5)   # far gammas around the limit
                    if dist > 0.10 and random.random() < 0.05: gp = 7e-5                                               # artefact-like
                    if random.random() < 0.03: gc = 0.0
                    if random.random() < 0.01: gp = None
                    oc = int(random.expovariate(1 / 40000)); op = int(random.expovariate(1 / 40000))
                    if heavy_far and i == 34: oc *= 60
                    if random.random() < 0.02: oc = 0
                    if random.random() < 0.004: oc, op = 0, 0
                    if random.random() < 0.002: op = None
                    rows.append({"run_id": rid, "symbol": sym, "ts": ts.isoformat(), "expiry_date": exp.isoformat(), "dte": dte,
                                 "strike": k, "spot": s, "gamma_call": gc, "gamma_put": gp, "oi_call": oc, "oi_put": op, "gex_cr": 0})
                for r in rows: gss.writerow([r[c] if r[c] is not None else "" for c in ["run_id","symbol","ts","expiry_date","dte","strike","spot","gamma_call","gamma_put","oi_call","oi_put","gex_cr"]])
                sr = G.build_v2_strike_rows_from_gss(rows); su = G.summarise_v2_run(sr)
                grv.writerow([rid, sym, ts.isoformat(), exp.isoformat(), dte, s, repr(su["net_cr"]), su["net_top_share"] or "", repr(su["gross_band_cr"]),
                              su["gross_top_share"] or "", su["gross_hhi"] or "", su["n_map"], su["n_zero"], "v2-1.2-gss"]); nr += 1
    d += dt.timedelta(days=1)
print("runs", nr)
