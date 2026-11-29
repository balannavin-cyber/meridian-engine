"""Independent Python reference for the guard study: reads gss.csv / grv.csv, prints the same aggregates as the SQL."""
import csv, json, sys, statistics, datetime as dt
from decimal import Decimal as D
from collections import defaultdict
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
VS = ["V0", "VN", "VS1", "VS2", "VA"]
def guard(v, g, far, sf):
    if g is None or not far: return g
    if v == "V0" and g > 5e-5: return None
    if v == "VS1" and g * sf > 1.2: return None
    if v == "VS2" and g * sf > 4.0: return None
    if v == "VA": return None
    return g
def main(a, b):
    a = dt.datetime.fromisoformat(a + "T00:00:00+05:30"); b = dt.datetime.fromisoformat(b + "T00:00:00+05:30")
    runs = {}
    for r in csv.DictReader(open("grv.csv")):
        ts = dt.datetime.fromisoformat(r["ts"])
        if r["rule_version"] == "v2-1.2-gss" and a <= ts < b: runs[r["run_id"]] = (r, ts)
    legs = defaultdict(list)
    for r in csv.DictReader(open("gss.csv")):
        if r["run_id"] in runs and r["expiry_date"] == runs[r["run_id"]][0]["expiry_date"] and D(r["strike"]) > 0: legs[r["run_id"]].append(r)
    agg = defaultdict(lambda: defaultdict(float)); dns = defaultdict(list); c3 = defaultdict(lambda: defaultdict(int))
    for rid, (run, ts) in runs.items():
        per = {v: [] for v in VS}; dte = None
        for r in legs[rid]:
            k, s = D(r["strike"]), D(r["spot"]); sf = float(s)
            oc = max(float(r["oi_call"] or 0), 0.0); op = max(float(r["oi_put"] or 0), 0.0)
            if oc + op <= 0: continue
            gc = float(r["gamma_call"]) if r["gamma_call"] not in ("", None) and float(r["gamma_call"]) > 0 else None
            gp = float(r["gamma_put"]) if r["gamma_put"] not in ("", None) and float(r["gamma_put"]) > 0 else None
            far = abs(k - s) > D("0.05") * s; dte = int(r["dte"]) if dte is None else min(dte, int(r["dte"]))
            if far:
                dist = abs(k - s) / s; bn = "b05_075" if dist <= D("0.075") else "b075_10" if dist <= D("0.10") else "b10p"
                c = c3[(run["symbol"], bn)]
                for g in (gc, gp):
                    if g is not None:
                        c["legs_with_gamma"] += 1; c["legs_above"] += g > 5e-5; c["legs_above_s1"] += g * sf > 1.2; c["legs_above_s2"] += g * sf > 4.0
            for v in VS:
                a_, b_ = guard(v, gc, far, sf), guard(v, gp, far, sf)
                gs = (a_ + b_) / 2.0 if a_ is not None and b_ is not None else (a_ if a_ is not None else b_)
                net = gs * (oc - op) * sf * sf / 1e7 if gs is not None else 0.0
                gross = gs * (oc + op) * sf * sf / 1e7 if gs is not None else 0.0
                rm = int(far and ((gc is not None and a_ is None) or (gp is not None and b_ is None)))
                per[v].append((k, s, gc is not None or gp is not None, net, gross, far, rm))
        if not per["V0"]: continue
        R = {}
        for v in VS:
            m = [x for x in per[v] if x[2]]
            net = sum(x[3] for x in m); A = sum(abs(x[3]) for x in m)
            pk = sorted(m, key=lambda x: (-abs(x[3]), abs(x[0] - x[1]), x[0]))[0][0] if m else None
            R[v] = dict(net=net, a=A, mx=max((abs(x[3]) for x in m), default=None), peak=pk, nmap=len(m),
                        fg=sum(x[4] for x in per[v] if x[5]), bg=sum(x[4] for x in per[v] if not x[5]), rm=sum(x[6] for x in per[v]))
        loc = ts.astimezone(IST); t = loc.time()
        sess = "pre" if t < dt.time(9, 15) else "post" if t >= dt.time(15, 30) else "in"
        ds = "d0" if dte <= 0 else "d1_2" if dte <= 2 else "d3p"
        step = 50 if run["symbol"] == "NIFTY" else 100
        b0, bn_ = R["V0"], R["VN"]
        for v in VS:
            x = R[v]; g = agg[(loc.date().isoformat(), run["symbol"], sess, ds, v)]
            valid = x["a"] > 0 and b0["a"] > 0
            z = abs(x["net"]) / x["a"] if x["a"] > 0 else None; z0 = abs(b0["net"]) / b0["a"] if b0["a"] > 0 else None
            sg = lambda q: (q > 0) - (q < 0)
            flip = valid and x["net"] != 0 and b0["net"] != 0 and sg(x["net"]) != sg(b0["net"])
            pk = valid and x["peak"] != b0["peak"]; steps = abs(x["peak"] - b0["peak"]) / step if valid else None
            top = valid and abs(x["mx"] / x["a"] - b0["mx"] / b0["a"]) >= 0.05
            dn = abs(x["net"] - b0["net"]) / bn_["a"] if valid and bn_["a"] > 0 else None
            g["n_runs"] += 1; g["n_valid"] += valid; g["n_flip"] += flip; g["n_flip_robust"] += bool(flip and z >= 0.05 and z0 >= 0.05)
            g["n_peak"] += pk; g["n_peak_2"] += bool(pk and steps >= 2); g["n_peak_5"] += bool(pk and steps >= 5)
            g["n_top"] += top; g["n_net"] += bool(dn is not None and dn >= 0.10)
            g["n_any"] += bool(valid and (flip or pk or top or (dn is not None and dn >= 0.10)))
            if dn is not None: dns[(loc.date().isoformat(), run["symbol"], sess, ds, v)].append(dn)
            g["n_differs"] += x["rm"] != b0["rm"]; g["n_nearzero0"] += bool(z0 is not None and z0 < 0.05)
            g["far_gross"] += x["fg"]; g["far_gross_n"] += bn_["fg"]; g["band_gross"] += x["bg"]
            st = float(run["net_cr"])
            g["c1_fail"] += bool(v == "V0" and abs(b0["net"] - st) > 1e-6 + 1e-9 * abs(st))
            g["c2_fail"] += bool(v == "V0" and b0["nmap"] != int(run["n_map"]))
            g["c4_fail"] += bool(v == "VN" and b0["rm"] == 0 and abs(x["net"] - b0["net"]) > 1e-9 * max(bn_["a"], 1.0))
    rows = []
    for key in sorted(agg):
        g = dict(agg[key]); g.update(d=key[0], symbol=key[1], sess=key[2], dstr=key[3], v=key[4])
        g["med_dn"] = statistics.median(dns[key]) if dns[key] else None; rows.append(g)
    c3r = [dict(symbol=k[0], bin=k[1], **{n: c3[k][n] for n in ("legs_above", "legs_with_gamma", "legs_above_s1", "legs_above_s2")}) for k in sorted(c3)]
    json.dump({"runs": len(runs), "rows": rows, "c3": c3r}, sys.stdout)
main(sys.argv[1], sys.argv[2])
