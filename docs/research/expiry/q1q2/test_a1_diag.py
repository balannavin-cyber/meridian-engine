# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/test_a1_diag.py
"""Test of a1_diag.py: hand-built runs with a planted class, a parity test against the solver's own P3
statistic, the fresh-day refusal, and an end-to-end run on synthetic files in the extracts' formats.

  python3 docs/research/expiry/q1q2/test_a1_diag.py WORKDIR

Prints each check and exits 1 if any fails.
"""
from __future__ import annotations
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import a1_diag as ad  # noqa: E402
import expiry_solver as es  # noqa: E402
import run_q as rq  # noqa: E402
import synth  # noqa: E402
import test_run_q as T  # noqa: E402

FAILS = []


def check(name, ok, detail=""):
    print("%-4s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILS.append(name)


def one_run(peak_off=0, t=700, edit=None):
    """A synthetic expiry-day run at minute t. peak_off: the OI peak that many strikes from the money (None: no
    planted peak). edit(K, C, P): changes the quoted prices in place."""
    pk = None if peak_off is None else 24000.0 + 50.0 * peak_off
    d = synth.day(11, dte=0, run_from=t, run_to=t, every=5, oi_peak=pk)[0]
    K = d["K"]
    C, P = synth.quote(d["C"]), synth.quote(d["P"])
    if edit:
        edit(K, C, P)
    legs = {float(k): {"C": None if np.isnan(C[i]) else float(C[i]), "P": None if np.isnan(P[i]) else float(P[i]),
                       "oic": float(d["oic"][i]), "oip": float(d["oip"][i])} for i, k in enumerate(K)}
    r = rq.mk_run(float(t), d["S"], legs)
    return r, rq.solve(r), pk


def at(K, k):
    return int(np.argmin(np.abs(K - k)))


def unit_tests():
    r, s, pk = one_run()
    c = ad.classify(r, s)
    check("clean run: A1 true, no class", c["A1"] is True and "cls" not in c and c["A1c"] is True, c)
    check("clean run: rule pin at the planted OI peak, on both legs",
          es.pin(s["S"], s["K"], s["gc"], s["gp"], r["oic"], r["oip"])[0] == pk and c["own_legs"] == "both")

    def blank_call(K, C, P):
        C[at(K, 24000.0)] = np.nan
    r, s, pk = one_run(edit=blank_call)
    c = ad.classify(r, s)
    check("call price removed at the pin: miss classed absent, call:no_price",
          c["A1"] is False and c["cls"] == "absent" and c["why"] == ["call:no_price"], c)
    check("... and the common-universe statistic agrees (A1c true), rule pin put_only",
          c["A1c"] is True and c["own_legs"] == "put_only", c)

    # an in-the-money call at the pin whose last trade sits at intrinsic (a stale print, as on thin ITM strikes):
    # it has no w, while the put at the same strike is solved. Under consistent prices this cannot happen (by
    # parity the call's time value is the put's price), so it is planted.
    def stale_itm(K, C, P):
        C[at(K, 23950.0)] = 50.0
    r, s, pk = one_run(peak_off=-1, edit=stale_itm)
    i = at(s["K"], pk)
    found = ad.classify(r, s)
    check("ITM call printed at intrinsic at the pin: no w for the call, a w for the put",
          not np.isfinite(s["wc"][i]) and np.isfinite(s["wp"][i]), (s["wc"][i], s["wp"][i]))
    check("... classed absent with call:at_intrinsic; A1c true", found["A1"] is False and found.get("cls") == "absent"
          and found["why"] == ["call:at_intrinsic"] and found["A1c"] is True, found)

    # both legs present: the put's price at the clean pin strike raised until the put arm prefers another strike
    r, s, _ = one_run(peak_off=None)
    pin0 = es.pin(s["S"], s["K"], s["gc"], s["gp"], r["oic"], r["oip"])[0]
    c = None
    for f in (1.5, 2.0, 3.0, 5.0, 8.0):
        def bump(K, C, P, f=f):
            P[at(K, pin0)] = round(P[at(K, pin0)] * f / 0.05) * 0.05
        r, s, _ = one_run(peak_off=None, edit=bump)
        c = ad.classify(r, s)
        if c["A1"] is False:
            break
    check("put price distorted at the pin: a miss with both legs present", c["A1"] is False and c["cls"] in ("both_units", "both_not_units"), c)
    check("... the common-universe statistic misses too (a real disagreement), with e reported",
          c["A1c"] is False and len(c.get("e", [])) == 2 and max(c["e"]) > 0.05, c)

    try:
        ad.guard("2026-12-01"); ok = False
    except SystemExit as e:
        ok = "STOP" in str(e)
    check("a day after 2026-11-30 is refused", ok)
    try:
        ad.guard("2026-11-30"); ok = True
    except SystemExit:
        ok = False
    check("2026-11-30 is accepted", ok)


def parity_test():
    """a1_diag.two_step must give es.p3_two_step's ratios on the same pairs (compared, not asserted in a comment)."""
    pairs = []
    for seed in range(40, 46):
        runs = synth.day(seed, dte=0, run_from=560, run_to=920, every=5)
        sol = {}
        for d in runs:
            legs = {float(k): {"C": float(c), "P": float(p), "oic": float(a), "oip": float(b)}
                    for k, c, p, a, b in zip(d["K"], synth.quote(d["C"]), synth.quote(d["P"]), d["oic"], d["oip"])}
            sol[float(d["t"])] = rq.solve(rq.mk_run(float(d["t"]), d["S"], legs))
        pairs += ad.pairs_for(sol, 930, 0, "day%d" % seed, (4, 6))
    mine = sorted(v for b in ad.two_step(pairs)[1] for v in ((b["y"] - b["k"] * b["d"]) / b["x"]).tolist())
    ref = sorted(v for row in es.p3_two_step(pairs) for v in row["ratio"])
    check("two_step reproduces es.p3_two_step (legs %d)" % len(ref), len(ref) > 100 and len(mine) == len(ref)
          and np.allclose(mine, ref, rtol=0, atol=1e-12))
    a = ad.agg_p3(pairs)
    check("clean synthetic: band B ratio near 1, noise under 2 ticks",
          0.8 <= a["B"]["all"]["median"] <= 1.25 and a["B"]["noise_sd_ticks"] < 2.0, a["B"])


def end_to_end(wd):
    q, _ = T.build(os.path.join(wd, "clean"))
    out = os.path.join(wd, "diag_out")
    p = subprocess.run([sys.executable, os.path.join(HERE, "a1_diag.py"), q, out, "--p3noise"], capture_output=True, text=True)
    check("end to end: exit 0 and DIAG DONE", p.returncode == 0 and p.stdout.strip().endswith("DIAG DONE"), p.stderr[-800:])
    if p.returncode != 0:
        return
    a1 = json.load(open(os.path.join(out, "diag_a1.json")))
    p3 = json.load(open(os.path.join(out, "diag_p3noise.json")))
    for g, n in (("b1 NIFTY", 5), ("b1 SENSEX", 5), ("b3 NIFTY", 4), ("b3 SENSEX", 4)):
        v = a1[g]["expiry"]["A"]
        check("%s: expiry days %d, band A runs 32 a day" % (g, n), v["days"] == n and v["runs"] == 32 * n, (v["days"], v["runs"]))
        check("%s: misses add up to the classes" % g, v["misses"] == sum(v["miss_class"].values()), v["miss_class"])
        check("%s: A1c has a value and is >= A1 on clean data" % g, v["A1c"][0] is not None and v["A1c"][0] >= (v["A1"][0] or 0) - 1e-9, (v["A1"], v["A1c"]))
    check("part 2: three arms an index (b1 ltp, b3 ltp, b3 mid)",
          sorted(p3) == sorted("%s %s" % (a, s) for a in ("b1 ltp", "b3 ltp", "b3 mid") for s in ("NIFTY", "SENSEX")), sorted(p3))
    v = p3["b3 mid NIFTY"]["expiry"]
    check("part 2: steps 5, 10 and 15 present", sorted(v) == ["10", "15", "5"], sorted(v))
    check("part 2: predicted convexity grows with the step (median x, band B)",
          v["5"]["B"]["x_ticks_p25_50_75_90"][1] < v["15"]["B"]["x_ticks_p25_50_75_90"][1],
          (v["5"]["B"]["x_ticks_p25_50_75_90"], v["15"]["B"]["x_ticks_p25_50_75_90"]))
    # a file for a fresh day in the tree must never be read: add one and a manifest line, rerun, same output
    man = os.path.join(q, "manifest.tsv")
    open(man, "a").write("\t".join(["ocs", "NIFTY", "2026-12-01", "2026-12-01", "10", "1", "", "", "1.0", ""]) + "\n")
    open(os.path.join(q, "ocs", "NIFTY_2026-12-01.csv"), "w").write("not,a,real,file\n")
    out2 = os.path.join(wd, "diag_out2")
    p = subprocess.run([sys.executable, os.path.join(HERE, "a1_diag.py"), q, out2], capture_output=True, text=True)
    check("a fresh day in the directory is not read (same part 1 output)", p.returncode == 0
          and json.load(open(os.path.join(out2, "diag_a1.json"))) == a1, p.stderr[-400:])
    check("without --p3noise no part 2 file is written", not os.path.exists(os.path.join(out2, "diag_p3noise.json")))


def main():
    wd = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/tmp/a1_diag_test")
    unit_tests()
    parity_test()
    end_to_end(wd)
    print("%d checks, %d failed" % (CHECKS[0], len(FAILS)))
    sys.exit(1 if FAILS else 0)


CHECKS = [0]
_check = check


def check(name, ok, detail=""):  # noqa: F811  (count every check)
    CHECKS[0] += 1
    _check(name, ok, detail)


if __name__ == "__main__":
    main()
