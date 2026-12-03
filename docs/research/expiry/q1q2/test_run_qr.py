# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/test_run_qr.py
"""Test of run_qr.py on synthetic data only (frozen text, section 8): every outcome of both conclusions is reached,
each kind of INADEQUATE, and P2-R as AGREES, PRICE-FIELD DISCREPANCY and UNAVAILABLE without changing either
conclusion. Nothing here is market data.

  ( ulimit -v 700000; python3 test_run_qr.py [WORKDIR] )
"""
from __future__ import annotations
import math, os, shutil, sys
from datetime import date, timedelta
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import expiry_solver as es  # noqa: E402
import synth  # noqa: E402
import test_run_q as T  # noqa: E402
import run_qr as Q  # noqa: E402

FAIL = []
SEEN = {"c1": set(), "c2": set(), "p2": set()}


def check(name, ok, detail=""):
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("  [" + str(detail) + "]") if detail and not ok else ""), flush=True)
    if not ok:
        FAIL.append(name)


# ------------------------------------------------------------------ synthetic days in the Q1-R window
def expiries(sym, n):
    d, wd, out = date(2026, 12, 1), (1 if sym == "NIFTY" else 3), []
    while len(out) < n:
        if d.weekday() == wd:
            out.append(str(d))
        d += timedelta(days=1)
    return out


def prev_weekdays(e, n):
    out, x = [], date.fromisoformat(e)
    while len(out) < n:
        x -= timedelta(days=1)
        if x.weekday() < 5:
            out.append(str(x))
    return out


def tick(x):
    return np.round(np.asarray(x, dtype=float) / es.TICK) * es.TICK


def qday(root, man, sym, d, e, dte, stop, seed, rng, every=5, put_skew=0.0, plant=0.0, ltp="at"):
    runs = synth.day(seed, dte=dte, spot0=T.SPOT0[sym], step_k=T.STEP[sym], stop=stop, run_from=555, run_to=stop - 1, every=every)
    for i, r in enumerate(runs):
        w = r["w"]
        if plant:  # volatility at every strike rises with the size of the move over the last 15 minutes
            j = max(i - 3, 0)
            z = abs(math.log(r["S"] / runs[j]["S"])) / (0.12 * math.sqrt(15.0 / synth.YEAR_TM))
            w = w * math.exp(plant * z)
            r["C"] = es.b76(r["F"], r["K"], w, True)
        if plant or put_skew:  # put_skew: the puts are priced off a volatility that rises away from the forward
            m = np.abs(np.log(r["K"] / r["F"])) / r["w_at"]
            r["P"] = es.b76(r["F"], r["K"], w * np.exp(put_skew * np.minimum(m, 3.0)), False)
        g = np.exp(-0.5 * (np.log(r["F"] / r["K"]) / w) ** 2) / w * (r["oic"] + r["oip"])
        g[np.abs(r["K"] - r["S"]) > es.PIN_BAND * r["S"]] = 0.0
        r["top"] = int(np.argmax(g))  # the strike carrying the most gross gamma
    rows = []
    for i, r in enumerate(runs):
        C, P = synth.quote(r["C"], rng, 0.5), synth.quote(r["P"], rng, 0.5)
        ts = T.stamp(d, r["t"], True, sec=7 + (i % 3) * 11)
        kp = T.keep(len(r["K"]))
        for j, k in enumerate(r["K"]):
            if not kp[j]:
                continue
            for side, px in (("CE", float(C[j])), ("PE", float(P[j]))):
                bid, ask = round(px - es.TICK, 2), round(px + es.TICK, 2)
                stale = ltp == "out" or (ltp == "pin_out" and j == r["top"])  # a last trade far from the quote
                last = round(px * 1.5 + 1.0, 2) if stale else px
                rows.append([ts, e, k, side, round(r["S"], 2), last, int(r["oic" if side == "CE" else "oip"][j]),
                             "", "", bid, ask, "", "", ""])
    T.write(os.path.join(root, "ocs", "%s_%s.csv" % (sym, d)),
            ["ts_utc", "expiry_date", "strike", "option_type", "spot", "ltp", "oi", "iv", "gamma", "bid", "ask", "delta", "theta", "vega"], rows)
    man.append(["ocs", sym, d, e, len(rows), len(runs), "", "", "1.0", ""])


def build(root, syms=("NIFTY",), n=9, exp_kw=None, ctl_kw=None, **kw):
    shutil.rmtree(root, ignore_errors=True)
    rng = np.random.default_rng(20261203)
    man, seed = [], 5000
    for sym in syms:
        for e in expiries(sym, n):
            try:
                stop = es.stop_minute(e, "NSE" if sym == "NIFTY" else "BSE")
            except ValueError:
                stop = 930
            for k, d in enumerate([e] + prev_weekdays(e, 2)):
                seed += 1
                extra = dict(kw, **((exp_kw if k == 0 else ctl_kw) or {}))
                qday(root, man, sym, d, e, k, stop, seed, rng, **extra)
    hdr = ["source", "symbol", "day", "front_expiry", "rows", "stamps", "first", "last", "seconds", "sha256"]
    with open(os.path.join(root, "manifest.tsv"), "w") as fh:
        fh.write("\t".join(hdr) + "\n")
        for r in man:
            fh.write("\t".join(map(str, r)) + "\n")
    return root


def show(tag, res, sym="NIFTY"):
    o = res["symbols"][sym]
    print("--- %s %s: %d expiry days, %d control days, held %d" % (tag, sym, len(o["expiry_days"]), len(o["control_days"]), len(o["held_for_D10"])))
    for b, v in o["bands"].items():
        e, c = v["P1"]["expiry"], v["P1"]["control"]
        p3 = "" if b == "D" else " | slide %s %s" % (v["P3"]["expiry"]["ratio"]["slide"] and round(v["P3"]["expiry"]["ratio"]["slide"]["median"], 2), v["P3"]["expiry"]["result"])
        print("  %s | %s | %s | R1 %s/%s A1c %s/%s | NC1 %s | P2 %s%s" % (b, v["conclusion_1"], v["conclusion_2"], e["R1"] and round(e["R1"], 3), c["R1"] and round(c["R1"], 3),
              e["A1c"], c["A1c"], v["NC1"]["rise"] and round(v["NC1"]["rise"], 3), v["P2"]["expiry"]["result"], p3), flush=True)
        SEEN["c1"].add(v["conclusion_1"].split(" (")[0]); SEEN["c2"].add(v["conclusion_2"]); SEEN["p2"].add(v["P2"]["expiry"]["result"])
    return o["bands"]


def concl(bands):
    return {b: (v["conclusion_1"], v["conclusion_2"]) for b, v in bands.items()}


# ------------------------------------------------------------------ the rules as pure functions
def st(**kw):
    base = {"days_index": 9, "runs": 200, "R1_n": 200, "A1c_n": 200, "R1": 0.02, "A1c": 0.99, "days_counted": 9, "days_hold": 9,
            "days_R1_miss": 0, "days_A1c_miss": 0}
    base.update(kw)
    return base


def p3s(med=1.0, lo=0.9, hi=1.1, legs=200, days=9, es_=1.0, en=3.0):
    r = {"legs": legs, "days": days, "ratio": {"slide": None if med is None else {"median": med, "lo": lo, "hi": hi}},
         "error_ticks": {"slide": es_, "none": en}}
    r["result"] = Q.p3_result(r)
    return r


def unit():
    q = Q.quote_arm
    check("quote: no bid refused", q(0.0, 1.0) == (None, None))
    check("quote: crossed refused", q(1.0, 0.95) == (None, None))
    check("quote: 5 % arm", q(100.0, 104.0)[0] == "pct" and abs(q(100.0, 104.0)[1] - 102.0) < 1e-9)
    check("quote: 4-tick arm only when over 5 %", q(1.00, 1.20)[0] == "tick" and q(100.0, 100.2)[0] == "pct")
    check("quote: over both limits refused", q(1.00, 1.30) == (None, None) and q(100.0, 106.0) == (None, None))
    p2 = lambda **k: Q.p2_result(dict({"runs": 100, "R2_n": 90, "R2": 0.02, "A2": 0.97, "days_counted": 9, "days_agree": 9}, **k))
    check("P2-R AGREES", p2() == "AGREES")
    check("P2-R DISCREPANCY on R2", p2(R2=0.2) == "PRICE-FIELD DISCREPANCY")
    check("P2-R DISCREPANCY on pin", p2(A2=0.8) == "PRICE-FIELD DISCREPANCY")
    check("P2-R DISCREPANCY on days", p2(days_agree=7) == "PRICE-FIELD DISCREPANCY")
    check("P2-R UNAVAILABLE under half the runs, or no day counted", p2(R2_n=49) == "UNAVAILABLE" and p2(runs=0, R2_n=0, R2=None) == "UNAVAILABLE" and p2(days_counted=0, days_agree=0) == "UNAVAILABLE")
    check("P3-R WITHIN", p3s()["result"] == "WITHIN 25 %")
    check("P3-R OUTSIDE needs the whole interval outside", p3s(1.6, 1.3, 1.9)["result"] == "OUTSIDE 25 %" and p3s(1.3, 1.2, 1.4)["result"] == "NO VERDICT")
    check("P3-R OUTSIDE below", p3s(0.6, 0.5, 0.7)["result"] == "OUTSIDE 25 %")
    check("P3-R NO VERDICT: interval too wide", p3s(1.0, 0.6, 1.2)["result"] == "NO VERDICT")
    check("P3-R NO VERDICT: slide error not under the no-gamma error", p3s(es_=3.0, en=3.0)["result"] == "NO VERDICT")
    check("P3-R NO VERDICT: under the floor", p3s(legs=29)["result"] == "NO VERDICT" and p3s(days=3)["result"] == "NO VERDICT")
    ok_nc = {"rise": 0.05}
    c = lambda band="B", e=None, c_=None, nc=ok_nc, pe=None, pc=None: Q.conclusions(band, e or st(), c_ or st(), nc, pe or p3s(), pc or p3s())
    check("C1 none / C2 within", (c()["conclusion_1"], c()["conclusion_2"]) == ("NO EXPIRY-SPECIFIC DEFECT SHOWN", "CONSISTENT; PRICE RESPONSE WITHIN 25 %"))
    bad = st(R1=0.30, days_hold=0, days_R1_miss=9)
    v = c(e=bad)
    check("C1 defect on R1 / C2 not consistent", v["conclusion_1"] == "EXPIRY-SPECIFIC DEFECT SHOWN" and v["conclusion_2"] == "NOT CONSISTENT" and v["defect_on"] == ["R1"])
    v = c(e=bad, c_=bad)
    check("same on controls: C1 none, C2 not consistent", v["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN" and v["conclusion_2"] == "NOT CONSISTENT")
    v = c(e=st(R1=0.08), c_=st(R1=0.02))
    check("worse than controls but inside the absolute line: no defect", v["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN" and v["comparisons"]["R1"]["worse"])
    v = c(e=st(A1c=0.70, days_hold=0, days_A1c_miss=8))
    check("C1 defect on A1c", v["conclusion_1"] == "EXPIRY-SPECIFIC DEFECT SHOWN" and v["defect_on"] == ["A1c"] and v["conclusion_2"] == "NOT CONSISTENT")
    v = c(pe=p3s(1.8, 1.5, 2.1))
    check("C1 defect on P3-R / C2 consistent, outside", v["conclusion_1"] == "EXPIRY-SPECIFIC DEFECT SHOWN" and v["defect_on"] == ["P3-R"] and v["conclusion_2"] == "CONSISTENT; PRICE RESPONSE OUTSIDE 25 %")
    v = c(pe=p3s(1.8, 1.5, 2.1), pc=p3s(1.7, 1.4, 2.0))
    check("P3-R outside on both, intervals overlap: no defect", v["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN")
    v = c(pe=p3s(1.0, 0.6, 1.4))
    check("C2 external unresolved", v["conclusion_2"] == "CONSISTENT; EXTERNAL UNRESOLVED" and v["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN")
    v = c(e=st(days_index=7), c_=st(days_index=14))
    check("INADEQUATE: under 8 days", (v["conclusion_1"], v["conclusion_2"]) == ("INADEQUATE", "INADEQUATE"))
    v = c(pe=p3s(legs=10))
    check("INADEQUATE: a comparison unavailable (C1 only)", v["conclusion_1"] == "INADEQUATE" and v["conclusion_2"] == "CONSISTENT; EXTERNAL UNRESOLVED")
    v = c(e=bad, nc={"rise": 0.01})
    check("INADEQUATE: NC1 not behaving, even where the figures miss", (v["conclusion_1"], v["conclusion_2"]) == ("INADEQUATE", "INADEQUATE"))
    v = c(nc={"rise": None})
    check("NC1 without a value: C1 inadequate; missing evidence is not favourable", v["conclusion_1"] == "INADEQUATE")
    v = c(band="A", nc={"rise": None})
    check("band A carries no NC1 condition", v["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN")
    v = Q.conclusions("D", st(), st(), ok_nc, None, None)
    check("band D: consistency checks only, external unresolved", v["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN (consistency checks only)" and v["conclusion_2"] == "CONSISTENT; EXTERNAL UNRESOLVED" and "P3-R" not in v["comparisons"])
    v = c(e=st(runs=20, R1_n=20, A1c_n=20))
    check("INADEQUATE: run floor", (v["conclusion_1"], v["conclusion_2"]) == ("INADEQUATE", "INADEQUATE"))
    v = c(e=st(R1_n=90))
    check("INADEQUATE: value on under half the runs", (v["conclusion_1"], v["conclusion_2"]) == ("INADEQUATE", "INADEQUATE"))


# ------------------------------------------------------------------ end to end
def main():
    wd = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/tmp/run_qr_test")
    unit()

    r = Q.run(build(os.path.join(wd, "clean"), syms=("NIFTY", "SENSEX")), bse_stop=930)
    clean = show("clean", r); show("clean", r, "SENSEX")
    for b in "ABC":
        check("clean %s: no defect, consistent" % b, clean[b]["conclusion_1"] == "NO EXPIRY-SPECIFIC DEFECT SHOWN" and clean[b]["conclusion_2"].startswith("CONSISTENT"), concl(clean)[b])
    check("clean: price response within 25 % in a band", any(clean[b]["conclusion_2"] == "CONSISTENT; PRICE RESPONSE WITHIN 25 %" for b in "ABC"))
    check("clean D: consistency checks only", concl(clean)["D"] == ("NO EXPIRY-SPECIFIC DEFECT SHOWN (consistency checks only)", "CONSISTENT; EXTERNAL UNRESOLVED"), concl(clean)["D"])
    check("clean: P2-R AGREES", all(clean[b]["P2"]["expiry"]["result"] == "AGREES" for b in "ABCD"))
    check("clean: NC1 behaves in B, C, D", all(clean[b]["NC1_behaves"] for b in "BCD"))
    check("clean: 9 expiry days, 18 controls", len(r["symbols"]["NIFTY"]["expiry_days"]) == 9 and len(r["symbols"]["NIFTY"]["control_days"]) == 18)
    check("clean: summary writes", "Conclusion 1" in Q.summary(r))
    r0 = Q.run(os.path.join(wd, "clean"))
    s0 = r0["symbols"]["SENSEX"]
    check("without the BSE stop time: SENSEX days from 2026-12-07 held, 1 day read, INADEQUATE", len(s0["held_for_D10"]) == 8 and len(s0["expiry_days"]) == 1
          and all(v["conclusion_1"] == "INADEQUATE" and v["conclusion_2"] == "INADEQUATE" for v in s0["bands"].values()))
    rx = Q.run(os.path.join(wd, "clean"), bse_stop=930, excl=frozenset({("NIFTY", "2026-12-08"), ("NIFTY", "2026-12-14")}))
    nx = rx["symbols"]["NIFTY"]
    check("exclusions: the day and a control leave", len(nx["expiry_days"]) == 8 and "2026-12-14" not in nx["control_days"] and len(nx["control_days"]) == 15, (nx["expiry_days"], nx["control_days"]))

    b_ = show("puts distorted on expiry days only", Q.run(build(os.path.join(wd, "exp_only"), exp_kw={"put_skew": 0.5})))
    check("expiry-only distortion, band A: defect shown, not consistent", concl(b_)["A"] == ("EXPIRY-SPECIFIC DEFECT SHOWN", "NOT CONSISTENT"), concl(b_)["A"])
    check("expiry-only distortion: controls unaffected", b_["A"]["P1"]["control"]["R1"] <= 0.10)
    nb = [b for b in "BCD" if b_[b]["NC1"]["rise"] is not None and not b_[b]["NC1_behaves"]]
    check("NC1 not behaving (a value under 0.03) gives INADEQUATE on both, though the figures miss", bool(nb) and all(concl(b_)[b] == ("INADEQUATE", "INADEQUATE") for b in nb), concl(b_))

    b_ = show("puts distorted on all days", Q.run(build(os.path.join(wd, "all_days"), put_skew=0.5)))
    check("all-days distortion, band A: no expiry-specific defect, not consistent", concl(b_)["A"][1] == "NOT CONSISTENT" and concl(b_)["A"][0] != "EXPIRY-SPECIFIC DEFECT SHOWN", concl(b_)["A"])

    b_ = show("volatility response planted on expiry days", Q.run(build(os.path.join(wd, "vol"), exp_kw={"plant": 0.25})))
    out = [b for b in "ABC" if b_[b]["conclusion_2"] == "CONSISTENT; PRICE RESPONSE OUTSIDE 25 %"]
    check("planted response: consistent, price response outside 25 % in a band", bool(out), concl(b_))
    check("planted response: defect shown on P3-R in such a band", any(b_[b]["defect_on"] == ["P3-R"] for b in out), concl(b_))

    b_ = show("7 expiry days", Q.run(build(os.path.join(wd, "few"), n=7)))
    check("under 8 days: INADEQUATE everywhere", all(v == ("INADEQUATE", "INADEQUATE") for v in concl(b_).values()), concl(b_))

    b_ = show("runs every 20 minutes", Q.run(build(os.path.join(wd, "sparse"), every=20)))
    check("no 15-minute steps, band A: C1 INADEQUATE (P3-R unavailable), C2 external unresolved", concl(b_)["A"] == ("INADEQUATE", "CONSISTENT; EXTERNAL UNRESOLVED"), concl(b_)["A"])
    check("no 15-minute steps, band B: NC1 has no value, INADEQUATE", concl(b_)["B"][0] == "INADEQUATE" and b_["B"]["NC1"]["rise"] is None, concl(b_)["B"])

    b_ = show("last trade stale at the top strike", Q.run(build(os.path.join(wd, "pin_out"), ltp="pin_out")))
    check("P2-R PRICE-FIELD DISCREPANCY in a band", any(b_[b]["P2"]["expiry"]["result"] == "PRICE-FIELD DISCREPANCY" for b in "ABCD"))
    check("... and neither conclusion moves", concl(b_) == concl(clean), (concl(b_), concl(clean)))

    b_ = show("last trades outside the quotes", Q.run(build(os.path.join(wd, "outside"), ltp="out")))
    check("P2-R UNAVAILABLE", all(b_[b]["P2"]["expiry"]["result"] == "UNAVAILABLE" for b in "ABCD"))
    check("... and neither conclusion moves", concl(b_) == concl(clean), (concl(b_), concl(clean)))

    want = {"c1": {"EXPIRY-SPECIFIC DEFECT SHOWN", "NO EXPIRY-SPECIFIC DEFECT SHOWN", "INADEQUATE"},
            "c2": {"CONSISTENT; PRICE RESPONSE WITHIN 25 %", "CONSISTENT; PRICE RESPONSE OUTSIDE 25 %", "CONSISTENT; EXTERNAL UNRESOLVED", "NOT CONSISTENT", "INADEQUATE"},
            "p2": {"AGREES", "PRICE-FIELD DISCREPANCY", "UNAVAILABLE"}}
    for k in want:
        check("every outcome reached end to end: %s" % k, want[k] <= SEEN[k], sorted(want[k] - SEEN[k]))
    print("\n%d FAILED: %s" % (len(FAIL), FAIL) if FAIL else "\nALL PASS")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
