"""Independent implementation of the frozen study's counts, from the raw CSVs (not from SQL).
Usage: python3 indep.py gm.csv ocs.csv outdir  -> writes ind_<statement>.json in the same shape as the SQL outputs."""
import csv, json, math, sys, datetime as dt, collections, statistics
gm_path, ocs_path, outdir = sys.argv[1:4]
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
def pts(v): return dt.datetime.fromisoformat(v)
def f(v):
    if v in ("", None): return None
    return float(v)
def pctl(xs, p):                       # percentile_cont
    xs = sorted(xs); n = len(xs)
    if n == 0: return None
    r = p * (n - 1); lo = math.floor(r); hi = math.ceil(r)
    return xs[lo] + (xs[hi] - xs[lo]) * (r - lo)
gm = list(csv.DictReader(open(gm_path)))
rows_by_run = collections.defaultdict(list)
for r in csv.DictReader(open(ocs_path)): rows_by_run[r["run_id"]].append(r)
def ist_date(ts): return ts.astimezone(IST).date()
def runs(frm, to, post):
    a = dt.datetime.combine(dt.date.fromisoformat(frm), dt.time(0), IST); b = dt.datetime.combine(dt.date.fromisoformat(to), dt.time(0), IST)
    out = set()
    for g in gm:
        ts = pts(g["ts"]); li = ts.astimezone(IST)
        if not (a <= ts < b): continue
        t = li.time()
        if post:
            if t < dt.time(15, 30): continue
        else:
            if not (dt.time(9, 15) <= t < dt.time(15, 30)) or li.minute % 15 >= 5: continue
        out.add((g["run_id"], g["symbol"], ts))
    return out
def legs(rs):
    best = {}
    for rid, sym, ts in rs:
        for o in rows_by_run.get(rid, []):
            if o["symbol"] != sym or o["option_type"] not in ("CE", "PE"): continue
            k, s = f(o["strike"]), f(o["spot"])
            if not (k and k > 0 and s and s > 0): continue
            e = dt.date.fromisoformat(o["expiry_date"]); key = (rid, e, k, o["option_type"])
            gam = f(o["gamma"])
            if key in best and (best[key]["gam"] is not None and (gam is None or gam <= best[key]["gam"])): continue
            bid, ask, ltp = f(o["bid"]), f(o["ask"]), f(o["ltp"])
            mid = (bid + ask) / 2 if (bid is not None and bid > 0 and ask is not None and ask >= bid) else (ltp if (ltp is not None and ltp > 0) else None)
            best[key] = dict(run=rid, sym=sym, ts=ts, e=e, k=k, cp=o["option_type"], s=s, iv=f(o["iv"]), gam=gam, vega=f(o["vega"]), bid=bid, ltp=ltp, mid=mid)
    return best
def strikes(L):
    st = collections.defaultdict(dict)
    for (rid, e, k, cp), v in L.items(): st[(rid, e, k)][cp] = v
    re = collections.defaultdict(list)
    for (rid, e, k), d in st.items():
        any_ = d.get("CE") or d.get("PE")
        s = max(x["s"] for x in d.values())
        c, p = d.get("CE"), d.get("PE")
        re[(rid, e)].append(dict(run=rid, sym=any_["sym"], ts=any_["ts"], e=e, k=k, s=s, c=c, p=p))
    out = []
    for (rid, e), lst in re.items():
        xs = [x["k"] + x["c"]["mid"] - x["p"]["mid"] for x in lst if x["c"] and x["p"] and abs(x["k"] / x["s"] - 1) <= 0.004 and x["c"]["mid"] is not None and x["p"]["mid"] is not None]
        fpar = pctl(xs, 0.5)
        for x in lst:
            x["f_par"] = fpar; x["d"] = ist_date(x["ts"]); x["dte"] = (e - x["d"]).days; out.append(x)
    return out
SPECS = {"P1": ("15:30", True), "P2": ("15:30", False), "P3": ("24:00", True), "P4": ("24:00", False)}
def T(x, conv):
    end = dt.datetime.combine(x["e"], dt.time(15, 30), IST) if conv == "15:30" else dt.datetime.combine(x["e"] + dt.timedelta(days=1), dt.time(0), IST)
    return (end - x["ts"]).total_seconds() / 86400 / 365
def bs(F, K, S, sig, t):
    if t is None or sig is None or F is None or not (t > 0 and sig > 0 and F > 0): return None
    d1 = (math.log(F / K) + sig * sig * t / 2) / (sig * math.sqrt(t))
    return math.exp(max(-700.0, -d1 * d1 / 2)) / math.sqrt(2 * math.pi) / (S * sig * math.sqrt(t))
def g(c, x, sid, mult=1.0, iv=None):
    conv, par = SPECS[sid]; F = x["f_par"] if par else x["s"]; t = T(x, conv)
    v = (iv if iv is not None else (c["iv"] if c else None))
    if v is None: return None
    return bs(F, x["k"], x["s"], mult * v / 100, t)
def gt(a, b): return a is not None and b is not None and a > b
def run_a(frm, to):
    rs = runs(frm, to, False); L = legs(rs); S = strikes(L)
    g1 = collections.defaultdict(lambda: {"n": 0, "n_le": 0, "n_le_ctl": 0}); cells = collections.defaultdict(lambda: [0] * 5); excl = collections.defaultdict(lambda: [0, 0])
    for x in S:
        c, p = x["c"], x["p"]
        if not (c and p): continue
        if not (abs(x["k"] / x["s"] - 1) <= 0.05 and gt(c["iv"], 0) and gt(p["iv"], 0) and gt(c["gam"], 0) and gt(p["gam"], 0)): continue
        gc, gp = c["gam"], p["gam"]; ratio = max(gc, gp) / min(gc, gp)
        for sid in SPECS:
            excl[(x["sym"], sid)]
            rc, rp, kc, kp = g(c, x, sid), g(p, x, sid), g(c, x, sid, 1.5), g(p, x, sid, 1.5)
            rm = g(None, x, sid, 1.0, (c["iv"] + p["iv"]) / 2)
            if gc >= 2e-4 and gp >= 2e-4 and ratio <= 1.25 and x["dte"] >= 1:
                for leg, gm_, r_, k_ in (("CE", gc, rc, kc), ("PE", gp, rp, kp)):
                    if gt(r_, 0) and gt(k_, 0):
                        a = g1[(x["sym"], sid, leg)]; a["n"] += 1; a["n_le"] += abs(math.log(gm_ / r_)) <= 0.10; a["n_le_ctl"] += abs(math.log(gm_ / k_)) <= 0.10
            if ratio > 2 and not (gc >= 2e-4 and gp >= 2e-4): excl[(x["sym"], sid)][0] += 1
            if ratio > 2 and gc >= 2e-4 and gp >= 2e-4 and x["f_par"] is None: excl[(x["sym"], sid)][1] += 1
            if gc >= 2e-4 and gp >= 2e-4 and ratio > 2 and x["f_par"] is not None and gt(rc, 0) and gt(rp, 0) and gt(rm, 0) and x["dte"] >= 0:
                st = "S2" if x["dte"] == 0 else ("S3" if x["dte"] <= 2 else "S4"); side = "below" if x["k"] < x["f_par"] else "above"
                ec, ep, ec2, ep2 = abs(math.log(gc / rc)), abs(math.log(gp / rp)), abs(math.log(gc / rm)), abs(math.log(gp / rm))
                z = cells[(x["sym"], sid, st, side, x["d"].isoformat())]
                z[0] += ec < ep and ep - ec >= 0.01; z[1] += ep < ec and ec - ep >= 0.01; z[2] += abs(ec - ep) < 0.01
                z[3] += ec2 < ep2 and ep2 - ec2 >= 0.01; z[4] += ep2 < ec2 and ec2 - ep2 >= 0.01
    nofwd = len({(x["run"], x["e"]) for x in S if x["f_par"] is None})
    return dict(runs=len(rs), run_expiries_no_forward=nofwd,
                g1=[dict(symbol=k[0], spec=k[1], leg=k[2], **v) for k, v in sorted(g1.items())],
                cells=[dict(symbol=k[0], spec=k[1], stratum=k[2], side=k[3], d=k[4], cn=v[0], pn=v[1], tie=v[2], cn2=v[3], pn2=v[4]) for k, v in sorted(cells.items())],
                excl=[dict(symbol=k[0], spec=k[1], n_disagree_below_floor=v[0], n_unit_no_forward=v[1]) for k, v in sorted(excl.items())])
def run_b(frm, to):
    rs = runs(frm, to, False); S = strikes(legs(rs))
    cnt = collections.defaultdict(lambda: [0, 0, 0, 0]); nc = collections.defaultdict(lambda: [0, 0])
    for x in S:
        for leg in (x["c"], x["p"]):
            if not leg or leg["gam"] is None: continue
            m = abs(x["k"] / x["s"] - 1)
            for sid in SPECS:
                gr = g(leg, x, sid)
                if x["dte"] >= 3 and gt(leg["iv"], 0) and 0.05 < m <= 0.075 and leg["gam"] > 5e-5:
                    z = cnt[(x["sym"], sid, "5-6" if m <= 0.06 else "6-7.5", x["d"].isoformat())]
                    z[0] += 1; z[1] += gr is None; z[2] += gt(gr, 0) and abs(leg["gam"] - gr) <= max(1e-5, 0.10 * gr); z[3] += gt(gr, 0) and leg["gam"] > 2 * gr
                if x["dte"] >= 3 and gt(leg["iv"], 0) and m <= 0.02 and leg["gam"] >= 2e-4:
                    z = nc[(x["sym"], sid, x["d"].isoformat())]; z[0] += 1; z[1] += gt(gr, 0) and abs(leg["gam"] - gr) <= max(1e-5, 0.10 * gr)
    return dict(runs=len(rs), counts=[dict(symbol=k[0], spec=k[1], bin=k[2], d=k[3], n=v[0], n_noref=v[1], n_cons=v[2], n_above=v[3]) for k, v in sorted(cnt.items())],
                neg_control=[dict(symbol=k[0], spec=k[1], d=k[2], n=v[0], n_cons=v[1]) for k, v in sorted(nc.items())])
def run_s1():
    rs = runs("2026-09-01", "2026-11-27", True); S = strikes(legs(rs))
    ratios = collections.defaultdict(list); runs_ = collections.defaultdict(set); e = collections.defaultdict(lambda: ([], []))
    for x in S:
        c, p = x["c"], x["p"]
        if not (c and p) or x["dte"] != 0 or abs(x["k"] / x["s"] - 1) > 0.05: continue
        if not (gt(c["gam"], 0) and gt(p["gam"], 0) and gt(c["iv"], 0) and gt(p["iv"], 0)): continue
        ratios[x["sym"]].append(c["gam"] / p["gam"]); runs_[x["sym"]].add(x["run"])
        for sid in ("P3", "P4"):
            rc, rp = g(c, x, sid), g(p, x, sid)
            if c["gam"] >= 2e-4 and p["gam"] >= 2e-4 and gt(rc, 0) and gt(rp, 0):
                e[(x["sym"], sid)][0].append(abs(math.log(c["gam"] / rc))); e[(x["sym"], sid)][1].append(abs(math.log(p["gam"] / rp)))
    return dict(by_symbol=[dict(symbol=s, n_runs=len(runs_[s]), n_strikes=len(v), ratio_p50=pctl(v, 0.5)) for s, v in sorted(ratios.items())],
                e_medians=[dict(symbol=k[0], spec=k[1], n=len(v[0]), med_e_call=round(pctl(v[0], 0.5), 4), med_e_put=round(pctl(v[1], 0.5), 4)) for k, v in sorted(e.items())])
MONTHS = [("2026-09-01", "2026-10-01"), ("2026-10-01", "2026-11-01"), ("2026-11-01", "2026-11-27")]
for i, (a, b) in enumerate(MONTHS):
    json.dump(run_a(a, b), open(f"{outdir}/ind_0{3+i}.json", "w"), default=str)
    json.dump(run_b(a, b), open(f"{outdir}/ind_0{6+i}.json", "w"), default=str)
json.dump(run_s1(), open(f"{outdir}/ind_09.json", "w"), default=str)
print("done")
