# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/test_eng_val.py
"""Test of eng_val.py on synthetic data: each measure must be able to move for the reason it names.
  ( ulimit -v 700000; python3 test_eng_val.py [WORKDIR] )
"""
from __future__ import annotations
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import expiry_solver as es  # noqa: E402
import synth  # noqa: E402
import run_q as rq  # noqa: E402
import test_run_q as T  # noqa: E402
import eng_val as V  # noqa: E402

FAIL = []


def check(name, ok, detail=""):
    print("%s  %s  %s" % ("PASS" if ok else "FAIL", name, detail if not ok else ""), flush=True)
    if not ok:
        FAIL.append(name)


def mkrun(d, half=0.05, oic=None, oip=None):
    """A run dict as V.load gives it, from one synthetic run: quotes of half-width `half` (rupees, or a share if < 0)."""
    C, P = synth.quote(d["C"]), synth.quote(d["P"])
    hw = lambda x: np.where(half > 0, half, -half * x)
    n = len(d["K"])
    r = {"t": float(d["t"]), "S": d["S"], "K": d["K"].astype(float), "C": C, "P": P, "Cq": C.copy(), "Pq": P.copy(),
         "Cb": C - hw(C), "Ca": C + hw(C), "Pb": P - hw(P), "Pa": P + hw(P),
         "oic": (d["oic"] if oic is None else oic).astype(float), "oip": (d["oip"] if oip is None else oip).astype(float),
         "vgc": np.full(n, np.nan), "vgp": np.full(n, np.nan), "arms": {"C": ["tick"] * n, "P": ["tick"] * n}}
    return r


def main():
    wd = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/tmp/engval_test")
    rng = np.random.default_rng(1)
    day = synth.day(31, dte=0, run_from=560, run_to=920, every=5)
    d = day[20]
    r = mkrun(d)
    m, s = V.run_metrics(r, rng)
    check("clean run: solved, a pin, noise leaves it, both gates leave it", m["solved"] and m["pin"] is not None and m["noise_same"] == V.NDRAW and m["G1"]["pin"] == "same" and m["G2"]["pin"] == "same", m)
    check("clean run: strikes counted, both-leg share and OI share within 0..1", 0 < m["both"] <= m["strikes"] and 0 < m["oi_share_solved"] <= 1.0)
    # noise can move the pin: two strikes with near-equal gross and quotes 4 % wide
    oi = d["oic"] + d["oip"]
    i = int(np.argmin(np.abs(d["K"] - m["pin"])))
    oic, oip = d["oic"].copy(), d["oip"].copy()
    g = np.nanmean(np.vstack([s["gc"], s["gp"]]), axis=0) * oi
    j = i + 1
    f = g[i] / g[j] * 0.999
    oic[j] *= f; oip[j] *= f
    m2, _ = V.run_metrics(mkrun(d, half=-0.02, oic=oic, oip=oip), np.random.default_rng(2))
    check("quote noise moves the pin when two strikes are level and quotes are wide", m2["pin"] is not None and m2["noise_same"] < V.NDRAW, m2.get("noise_same"))
    check("... and the margin reads close to 1", m2["margin"] is not None and m2["margin"] > 0.97, m2.get("margin"))
    # the gates can move the pin: all the OI on a strike whose legs are cheap and tick-sensitive
    late = day[-2]
    sl = es.solve_run(late["S"], late["K"].astype(float), synth.quote(late["C"]), synth.quote(late["P"]))
    cand = [k for k in range(len(late["K"])) if abs(late["K"][k] - late["S"]) <= 0.05 * late["S"] and np.isfinite(sl["gc"][k]) and synth.quote(late["C"])[k] < 0.6]
    check("a cheap far call with a gamma exists in the late run (set-up)", bool(cand))
    if cand:
        k = cand[0]
        oic = np.full(len(late["K"]), 10.0); oip = np.full(len(late["K"]), 10.0); oic[k] = 1e12
        r3 = mkrun(late, oic=oic, oip=oip)
        for key in ("Pq", "Pb", "Pa"):   # no put quote at that strike: the strike rests on the cheap call alone
            r3[key][k] = np.nan
        m3, _ = V.run_metrics(r3, np.random.default_rng(3))
        check("price floor G1 changes the pin when the pin rests on a leg under 1 rupee", m3["pin"] == late["K"][k] and m3["G1"]["pin"] in ("changed", "none") and m3["G1"]["exp_removed"] > 0.5, (m3.get("pin"), m3.get("G1")))
        check("sensitivity gate G2 changes it too", m3["G2"]["pin"] in ("changed", "none"), m3.get("G2"))
    # the vendor pin can differ
    r4 = mkrun(d)
    r4["vgc"] = s["gc"].copy(); r4["vgp"] = s["gp"].copy()
    m4, _ = V.run_metrics(r4, rng)
    check("vendor gammas equal to the own solve give the same pin", m4["vendor_pin"] == m4["pin"])
    r4["vgc"] = np.where(np.arange(len(d["K"])) == i + 4, s["gc"] * 50, s["gc"])
    m5, _ = V.run_metrics(r4, rng)
    check("a vendor gamma 50 times too large moves the vendor pin, and the gap is 4 strikes", m5["vendor_pin"] != m5["pin"] and abs(m5["vendor_gap_strikes"] - 4) < 1e-9, (m5.get("vendor_pin"), m5.get("pin")))
    # sources
    other = rq.mk_run(float(d["t"]), d["S"], {float(k): {"C": float(c), "P": float(p), "oic": 1.0, "oip": 1.0} for k, c, p in zip(d["K"], synth.quote(d["C"]), synth.quote(d["P"]))})
    p = V.pair_sources(other, r, "oic", "oip")
    check("sources: the same prices give a zero gamma gap and the same pin", p is not None and p["R2"] < 1e-9 and p["A2"] is True, p)
    stale = day[14]
    other2 = rq.mk_run(float(d["t"]), d["S"], {float(k): {"C": float(c), "P": float(pp), "oic": 1.0, "oip": 1.0} for k, c, pp in zip(d["K"], synth.quote(d["C"]), synth.quote(stale["P"]))})
    p2 = V.pair_sources(other2, r, "oic", "oip")
    check("sources: puts 30 minutes stale give a gamma gap", p2 is not None and p2["R2"] > 0.02, p2)
    # lines
    a = V.agg([m, m2]); L = V.lines(a, "control")
    check("aggregate: counts and the lines compute", a["runs"] == 2 and a["with_pin"] == 2 and L["E1"] is True and a["noise"]["draws"] >= V.NDRAW)
    check("line E3 can read MISSES", bool(cand) and V.lines(V.agg([m3]), "expiry")["E3_G1"] is False)
    # end to end
    q, f = T.build(os.path.join(wd, "clean"))
    pr = subprocess.run([sys.executable, os.path.join(HERE, "eng_val.py"), q, f, os.path.join(wd, "out")], capture_output=True, text=True)
    check("end to end: exit 0 and ENGVAL DONE", pr.returncode == 0 and pr.stdout.strip().endswith("ENGVAL DONE"), pr.stderr[-600:])
    if pr.returncode == 0:
        R = json.load(open(os.path.join(wd, "out", "eng_val.json")))
        a = R["inputs"]["NIFTY"]["ocs"]["expiry"]["A"]
        check("end to end: quoted source has pins on every run of band A", a["pin_share"] == 1.0 and a["lines"]["E1"] is True)
        h = R["inputs"]["NIFTY"]["hocs"]["expiry"]["A"]
        check("end to end: a source with no quotes gives no pin and reads MISSES, not a crash", h["with_pin"] == 0 and h["lines"]["E1"] is False and h["legs_usable_share"] == 0.0)
    open(os.path.join(q, "manifest.tsv"), "a").write("\t".join(["ocs", "NIFTY", "2026-12-01", "2026-12-01", "10", "1", "", "", "1.0", ""]) + "\n")
    open(os.path.join(q, "ocs", "NIFTY_2026-12-01.csv"), "w").write("not,a,real,file\n")
    try:
        V.load(q, "ocs", "NIFTY", "2026-12-01", {})
        check("a day after 2026-11-30 is refused", False)
    except SystemExit:
        check("a day after 2026-11-30 is refused", True)
    print("\n%d FAILED %s" % (len(FAIL), FAIL) if FAIL else "\nALL PASS")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
