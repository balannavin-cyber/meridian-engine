# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/test_run_q.py
"""End-to-end test of run_q.py on synthetic files written in exactly the extracts' formats, with planted answers.

  python3 docs/research/expiry/q1q2/test_run_q.py WORKDIR

Strikes drop in and out at random from run to run (about 5 %), as untraded strikes do (added 2026-12-02 after the
first real run stopped on a different strike count between runs). Cases: CLEAN (consistent prices, vendor clock +330 min after the stop), STALE (own-snapshot puts 30 minutes
stale on expiry days), TRADING (vendor IV on a trading-minute clock, not a fixed time). Prints each check and
exits 1 if any fails.
"""
from __future__ import annotations
import csv, json, math, os, shutil, subprocess, sys
from datetime import date, datetime, timedelta
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import synth  # noqa: E402
import expiry_solver as es  # noqa: E402

SPOT0 = {"NIFTY": 24000.0, "SENSEX": 78000.0}
STEP = {"NIFTY": 50.0, "SENSEX": 100.0}
B1 = {"NIFTY": ["2026-04-07", "2026-04-21", "2026-04-28", "2026-05-05", "2026-05-12"],
      "SENSEX": ["2026-04-09", "2026-04-23", "2026-04-30", "2026-05-07", "2026-05-21"]}
B3 = {"NIFTY": ["2026-09-01", "2026-09-08", "2026-09-15", "2026-09-22"],
      "SENSEX": ["2026-09-03", "2026-09-10", "2026-09-17", "2026-09-24"]}
FY = {"NIFTY": ["2026-06-09", "2026-06-16", "2026-06-23", "2026-06-30"],
      "SENSEX": ["2026-06-11", "2026-06-18", "2026-07-02", "2026-07-09"]}
GA = {"NIFTY": ("2026-03-24", ["2026-03-23"]), "SENSEX": ("2026-03-25", ["2026-03-24", "2026-03-23"])}
HOL = {date(2026, 4, 3), date(2026, 4, 14), date(2026, 5, 1), date(2026, 5, 28), date(2026, 6, 26), date(2026, 3, 26), date(2026, 3, 31)}


def prev_sessions(d, n):
    out, x = [], date.fromisoformat(d)
    while len(out) < n:
        x -= timedelta(days=1)
        if x.weekday() < 5 and x not in HOL:
            out.append(str(x))
    return out


def stamp(d, minute, true_utc, sec=0):
    base = datetime.fromisoformat(d) + timedelta(minutes=minute, seconds=sec)
    if true_utc:
        base -= timedelta(minutes=330)
    return base.strftime("%Y-%m-%dT%H:%M:%S")


def vendor_iv(run, offset, stop, mode, cal_days):
    if mode == "fixed":
        T = ((stop - run["t"]) + offset + 1440.0 * cal_days) / 525600.0
    else:
        T = run["tau"] / synth.YEAR_TM
    return run["w"] / math.sqrt(T) * 100.0


def vega_pt(F, K, w, iv):
    T = (w / (iv / 100.0)) ** 2
    d1 = np.log(F / K) / w + 0.5 * w
    return F * es.npdf(d1) * np.sqrt(T) / 100.0


DROP = np.random.default_rng(7)


def keep(n):
    """Strikes present in this run: about 5 % drop out at random, as untraded strikes do in real data."""
    return DROP.random(n) >= 0.05


def write(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)


def snap_day(sym, d, expiry, dte, stop, seed, rng, mid, mode, stale_put, man, src, root, every=5):
    runs = synth.day(seed, dte=dte, spot0=SPOT0[sym], step_k=STEP[sym], stop=stop, run_from=555, run_to=min(stop - 1, 935), every=every)
    cal_days = (date.fromisoformat(expiry) - date.fromisoformat(d)).days
    rows = []
    for i, r in enumerate(runs):
        C = synth.quote(r["C"], rng, 0.5)
        P = synth.quote((runs[i - stale_put] if stale_put and i >= stale_put else r)["P"], rng, 0.5)
        ivv = vendor_iv(r, 330.0, stop, mode, cal_days)
        vg = vega_pt(r["F"], r["K"], r["w"], ivv)
        ts = stamp(d, r["t"], True, sec=7 + (i % 3) * 11)
        kp = keep(len(r["K"]))
        for j, k in enumerate(r["K"]):
            if not kp[j]:
                continue
            for side, px in (("CE", C[j]), ("PE", P[j])):
                bid = ask = ""
                if mid:
                    bid, ask = round(px - TICK2, 2), round(px + TICK2, 2)
                rows.append([ts, expiry, k, side, round(r["S"], 2), px, int(r["oic" if side == "CE" else "oip"][j]),
                             round(ivv[j], 2), "", bid, ask, "", "", round(vg[j], 4)])
    write(os.path.join(root, src, "%s_%s.csv" % (sym, d)),
          ["ts_utc", "expiry_date", "strike", "option_type", "spot", "ltp", "oi", "iv", "gamma", "bid", "ask", "delta", "theta", "vega"], rows)
    man.append([src, sym, d, expiry, len(rows), len(runs), "", "", "1.0", ""])


TICK2 = 0.05


def bars_day(sym, d, expiry, dte, seed, rng, man, root):
    runs = synth.day(seed, dte=dte, spot0=SPOT0[sym], step_k=STEP[sym], stop=930, run_from=555, run_to=929, every=1)
    rows, sp = [], []
    for r in runs:
        lab = stamp(d, r["t"], False, sec=59)
        C, P = synth.quote(r["C"], rng, 0.5), synth.quote(r["P"], rng, 0.5)
        kp = keep(len(r["K"]))
        for j, k in enumerate(r["K"]):
            if not kp[j]:
                continue
            rows.append([lab, expiry, k, "CE", C[j], int(r["oic"][j])]); rows.append([lab, expiry, k, "PE", P[j], int(r["oip"][j])])
        sp.append([lab, round(r["S"], 2)])
    write(os.path.join(root, "bars", "%s_%s.csv" % (sym, d)), ["bar_label", "expiry_date", "strike", "option_type", "close", "oi"], rows)
    write(os.path.join(root, "spotbars", "%s_%s.csv" % (sym, d)), ["bar_label", "close"], sp)
    man.append(["bars", sym, d, expiry, len(rows), len(runs), "", "", "1.0", ""]); man.append(["spotbars", sym, d, "", len(sp), len(sp), "", "", "1.0", ""])
    return runs


def fyers_day(sym, d, expiry, dte, stop, seed, rng, man, root):
    runs = synth.day(seed, dte=dte, spot0=SPOT0[sym], step_k=STEP[sym], stop=stop, run_from=558, run_to=927, every=3)
    rows, sp = [], []
    for r in runs:
        st = stamp(d, r["t"] - 3, True)
        C, P = synth.quote(r["C"], rng, 0.5), synth.quote(r["P"], rng, 0.5)
        kp = keep(len(r["K"]))
        for j, k in enumerate(r["K"]):
            if not kp[j]:
                continue
            rows.append([st, expiry, k, "CE", C[j], int(r["oic"][j]), 10]); rows.append([st, expiry, k, "PE", P[j], int(r["oip"][j]), 10])
        sp.append([stamp(d, r["t"] - 1, True), round(r["S"], 2)])
    write(os.path.join(root, "fyers", "%s_%s.csv" % (sym, d)), ["ts_utc", "expiry_date", "strike", "option_type", "close", "oi", "volume"], rows)
    write(os.path.join(root, "spotbars", "%s_%s.csv" % (sym, d)), ["bar_utc", "close"], sp)
    man.append(["fyers", sym, d, expiry, len(rows), len(runs), "", "", "1.0", ""]); man.append(["spotbars", sym, d, "", len(sp), len(sp), "", "", "1.0", ""])


def build(root, stale=False, mode="fixed"):
    shutil.rmtree(root, ignore_errors=True)
    q, f = os.path.join(root, "q1q2"), os.path.join(root, "q1f")
    rng = np.random.default_rng(20261202)
    man, manf = [], []
    seed = 1000
    for sym in ("NIFTY", "SENSEX"):
        for e in B1[sym] + [GA[sym][0]]:
            for k, d in enumerate([e] + prev_sessions(e, 2)):
                seed += 1
                snap_day(sym, d, e, k, 930, seed, rng, False, mode, 0, man, "hocs", q)
        for e in B3[sym]:
            for k, d in enumerate([e] + prev_sessions(e, 2)):
                seed += 1
                snap_day(sym, d, e, k, 940, seed, rng, True, mode, 6 if (stale and k == 0) else 0, man, "ocs", q)
        e, ctl = GA[sym]
        for k, d in enumerate([e] + ctl):
            seed += 1
            bars_day(sym, d, e, k, seed, rng, man, q)
        for e in FY[sym]:
            for k, d in enumerate([e] + prev_sessions(e, 2)):
                seed += 1
                fyers_day(sym, d, e, k, 930, seed, rng, manf, f)
    hdr = ["source", "symbol", "day", "front_expiry", "rows", "stamps", "first", "last", "seconds", "sha256"]
    write(os.path.join(q, "manifest.tsv"), hdr, [])
    with open(os.path.join(q, "manifest.tsv"), "w") as fh:
        fh.write("\t".join(hdr) + "\n"); [fh.write("\t".join(map(str, r)) + "\n") for r in man]
    with open(os.path.join(f, "manifest.tsv"), "w") as fh:
        fh.write("\t".join(hdr) + "\n"); [fh.write("\t".join(map(str, r)) + "\n") for r in manf]
    return q, f


def run(q, f, out):
    p = subprocess.run([sys.executable, os.path.join(HERE, "run_q.py"), q, f, out], capture_output=True, text=True)
    if p.returncode != 0:
        print(p.stdout[-2000:], p.stderr[-4000:]); sys.exit(1)
    return {k: json.load(open(os.path.join(out, "results_%s.json" % k))) for k in ("q1", "q2", "q1f")}


FAILS = []


def check(name, ok, detail=""):
    print("%-4s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILS.append(name)


def main():
    wd = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/tmp/run_q_test")
    # CLEAN
    q, f = build(os.path.join(wd, "clean"))
    R = run(q, f, os.path.join(wd, "clean_out"))
    for sym in ("NIFTY", "SENSEX"):
        for g, n in (("b1", 5), ("b3", 4)):
            rep = R["q1"][sym][g]
            check("clean %s %s expiry days" % (sym, g), rep["expiry_days"] == n, rep["expiry_days"])
            for b in "ABC":
                v = rep["bands"][b]
                check("clean %s %s band %s verdict" % (sym, g, b), v["verdict"] == "COMPUTABLE",
                      "%s; R1 %s; A1 %s; P3 %s %s" % (v["verdict"], v["P1_expiry"]["median_R"], v["P1_expiry"]["agree_rate"], v["P3"]["verdict"], v["P3"]["expiry"]["median"]))
            # timezone mapping: band A on an expiry day must hold runs from 09:20 to 11:55 at 5-minute steps (32)
            runsA = v["floors"]["runs"] if False else rep["bands"]["A"]["floors"]["runs"]
            check("clean %s %s band A run count (32 a day)" % (sym, g), runsA == 32 * n, runsA)
        fr = R["q1f"][sym]
        check("clean %s Q1-F expiry days" % sym, fr["expiry_days"] == 4, fr["expiry_days"])
        for b in "ABC":
            v = fr["bands"][b]
            check("clean %s Q1-F band %s verdict" % (sym, b), v["verdict"] == "COMPUTABLE", "%s; P3 %s" % (v["verdict"], v["P3"]["verdict"]))
        check("clean %s Q1-F band A run count (A = 09:21..11:57, 53 a day)" % sym, fr["bands"]["A"]["floors"]["runs"] == 53 * 4, fr["bands"]["A"]["floors"]["runs"])
        ga = R["q1"][sym]["a"]
        check("clean %s gate (a) does not block" % sym, ga["blocks_history_route"] is False, ga["bands"].get("A", {}).get("verdict"))
        check("clean %s gate (a) P2 pairs found" % sym, ga["P2_pairs"] > 50, ga["P2_pairs"])
        q2 = R["q2"][sym]
        check("clean %s Q2 stands H-utc" % sym, q2["spec_F"]["verdict"].startswith("stands: H-utc"), q2["spec_F"]["verdict"])
        check("clean %s Q2 NC1" % sym, q2["NC1"]["met"], q2["NC1"]["day_medians"][:3])
        check("clean %s Q2 vega clock" % sym, q2["spec_F"]["one_clock_across_greeks"]["met"], q2["spec_F"]["one_clock_across_greeks"])
        check("clean %s Q2 controls near +330" % sym, all(abs(x - 330) < 3 for x in q2["controls_descriptive"]["dte1"]["day_medians"]), q2["controls_descriptive"]["dte1"]["day_medians"])
        print("     Q2 %s overall: %s" % (sym, q2["verdict"]))
    # STALE: own-snapshot puts 30 minutes stale on expiry days
    q, f = build(os.path.join(wd, "stale"), stale=True)
    R = run(q, f, os.path.join(wd, "stale_out"))
    for sym in ("NIFTY", "SENSEX"):
        vs = {b: R["q1"][sym]["b3"]["bands"][b]["verdict"] for b in "ABCD"}
        r1 = {b: R["q1"][sym]["b3"]["bands"][b]["P1_expiry"]["median_R"] for b in "ABCD"}
        check("stale %s b3 not COMPUTABLE in C and D" % sym, all(not vs[b].startswith("COMPUTABLE") for b in "CD"), "%s R1 %s" % (vs, r1))
        check("stale %s b1 unaffected (band B)" % sym, R["q1"][sym]["b1"]["bands"]["B"]["verdict"] == "COMPUTABLE", R["q1"][sym]["b1"]["bands"]["B"]["verdict"])
    # TRADING: vendor IV on trading minutes, not a fixed time
    q, f = build(os.path.join(wd, "trading"), mode="trading")
    R = run(q, f, os.path.join(wd, "trading_out"))
    for sym in ("NIFTY", "SENSEX"):
        check("trading %s Q2 not a fixed clock" % sym, R["q2"][sym]["spec_F"]["verdict"] == "not a fixed clock", R["q2"][sym]["spec_F"]["verdict"])
    print("\nFAILED: %d %s" % (len(FAILS), FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
