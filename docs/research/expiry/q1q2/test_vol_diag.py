# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/test_vol_diag.py
"""Test of vol_diag.py: a comparison of its leg formulas with the solver's P3, an end-to-end run on clean
synthetic files (no volatility response: it must find none), and one on files with a planted response
(volatility up by 4 % per realised sd of the last 15 minutes' move: it must find it, and the fitted response
must explain the residual better than fixed volatility).

  python3 docs/research/expiry/q1q2/test_vol_diag.py WORKDIR
"""
from __future__ import annotations
import json, math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import expiry_solver as es  # noqa: E402
import run_q as rq  # noqa: E402
import synth  # noqa: E402
import test_run_q as T  # noqa: E402
import vol_diag as vd  # noqa: E402

FAILS, N = [], [0]


def check(name, ok, detail=""):
    N[0] += 1
    print("%-4s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILS.append(name)


def parity():
    runs = synth.day(77, dte=0, run_from=560, run_to=920, every=5)
    sol = {}
    for d in runs:
        keep = T.keep(len(d["K"]))
        legs = {float(k): {"C": float(c), "P": float(p), "oic": float(a), "oip": float(b)}
                for k, c, p, a, b, kp in zip(d["K"], synth.quote(d["C"]), synth.quote(d["P"]), d["oic"], d["oip"], keep) if kp}
        sol[float(d["t"])] = rq.solve(rq.mk_run(float(d["t"]), d["S"], legs))
    ts = sorted(sol); n = 0; ok = True
    for t in ts:
        if t + 15 not in sol:
            continue
        mine = vd.pair(sol[t], sol[t + 15], 930 - t, 15)
        ref = es.p3(sol[t], rq.align(sol[t + 15], sol[t]["K"]), 930 - t, 15)
        if mine is None or ref is None:
            ok = ok and (mine is None) == (ref is None or not ref["full"])
            continue
        for q in ("y", "x", "d"):
            ok = ok and len(mine[q]) == len(ref[q]) and np.allclose(mine[q], ref[q], rtol=0, atol=1e-12)
        n += len(mine["y"])
    check("pair() gives es.p3's y, x and d on runs with different strike sets (legs %d)" % n, ok and n > 500)
    o = vd.pair(sol[ts[10]], sol[ts[13]], 930 - ts[10], 15)
    check("clean smile: the change at the forward beyond decay is near zero", abs(o["a"]) < 0.01, o["a"])


def run(q, out):
    p = subprocess.run([sys.executable, os.path.join(HERE, "vol_diag.py"), q, out], capture_output=True, text=True)
    check("run on %s: exit 0 and VOLDIAG DONE" % os.path.basename(os.path.dirname(q)), p.returncode == 0 and p.stdout.strip().endswith("VOLDIAG DONE"), p.stderr[-800:])
    return json.load(open(os.path.join(out, "vol_diag.json"))) if p.returncode == 0 else None


def planted_day(orig, g=0.04):
    def day(seed, **kw):
        runs = orig(seed, **kw)
        if kw.get("every", 5) != 5:
            return runs
        sig = kw.get("sig", 0.12)
        for i, r in enumerate(runs):
            j = max(i - 3, 0)
            z = abs(math.log(r["S"] / runs[j]["S"])) / (sig * math.sqrt(15.0 / synth.YEAR_TM))
            r["w"] = r["w"] * math.exp(g * z)
            r["C"] = es.b76(r["F"], r["K"], r["w"], True); r["P"] = es.b76(r["F"], r["K"], r["w"], False)
        return runs
    return day


def main():
    wd = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/tmp/vol_diag_test")
    parity()
    q, _ = T.build(os.path.join(wd, "clean"))
    R = run(q, os.path.join(wd, "clean_out"))
    if R:
        for sym in ("NIFTY", "SENSEX"):
            e = R[sym]["expiry"]
            check("clean %s: 4 expiry days, steps classed" % sym, e["days"] == 4 and e["steps"] > 150, (e["days"], e["steps"]))
            for b in "AB":
                v = e["vol_by_class"][b]
                check("clean %s band %s: no response found (|big - quiet| under 0.005)" % (sym, b),
                      abs(v["up_minus_quiet_a"]) < 0.005 and abs(v["down_minus_quiet_a"]) < 0.005, (v["up_minus_quiet_a"], v["down_minus_quiet_a"]))
                x = e["external"][b]
                check("clean %s band %s: fixed ratio within 0.85-1.15; the fitted response adds nothing to the slide" % (sym, b),
                      0.85 <= x["ratio"]["fixed"]["median"] <= 1.15 and abs(x["ratio"]["response"]["median"] - x["ratio"]["slide"]["median"]) < 0.03,
                      (x["ratio"]["fixed"]["median"], x["ratio"]["slide"]["median"], x["ratio"]["response"]["median"]))
            sp = R[sym]["spreads"]["expiry"]["A"]
            check("clean %s: spreads read as written (2 ticks), none crossed" % sym,
                  sp["spread_ticks_p50_75_90_95"][0] == 2.0 and sp["crossed"] == 0 and sp["usable"] > 1000, sp["spread_ticks_p50_75_90_95"])
    orig = synth.day
    synth.day = planted_day(orig)
    try:
        q2, _ = T.build(os.path.join(wd, "planted"))
    finally:
        synth.day = orig
    P = run(q2, os.path.join(wd, "planted_out"))
    if P:
        for sym in ("NIFTY", "SENSEX"):
            e = P[sym]["expiry"]
            for b in "AB":
                v = e["vol_by_class"][b]
                check("planted %s band %s: response found in both directions (over 0.02)" % (sym, b),
                      v["up_minus_quiet_a"] > 0.02 and v["down_minus_quiet_a"] > 0.02, (v["up_minus_quiet_a"], v["down_minus_quiet_a"]))
                x = e["external"][b]; r = x["ratio"]; er = x["median_abs_error_ticks"]
                check("planted %s band %s: fixed ratio above 1.1; with the fitted response nearer 1 and a smaller error" % (sym, b),
                      r["fixed"]["median"] > 1.1 and abs(r["response"]["median"] - 1) < abs(r["fixed"]["median"] - 1) and er["response"] < er["fixed"],
                      (r["fixed"]["median"], r["response"]["median"], er["fixed"], er["response"]))
    # a fresh day in the directory must not be read
    open(os.path.join(q, "manifest.tsv"), "a").write("\t".join(["ocs", "NIFTY", "2026-12-01", "2026-12-01", "10", "1", "", "", "1.0", ""]) + "\n")
    open(os.path.join(q, "ocs", "NIFTY_2026-12-01.csv"), "w").write("not,a,real,file\n")
    R2 = run(q, os.path.join(wd, "clean_out2"))
    check("a fresh day in the directory is not read (same output)", R2 == R)
    print("%d checks, %d failed" % (N[0], len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
