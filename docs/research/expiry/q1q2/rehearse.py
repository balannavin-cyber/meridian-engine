# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/rehearse.py
"""Rehearsal of the Q1 and Q2 checks on synthetic days with planted answers. Prints one block per test.
T1-T8 as the first rehearsal (unchanged); T8b and T8c the Q2 decision rule; T9 the two-step P3.
Takes about six minutes.
Run from the repo root:  python3 docs/research/expiry/q1q2/rehearse.py"""
from __future__ import annotations
import math, sys, os
from statistics import median
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())
import expiry_solver as es
import synth

BANDS = (("A", 560, 719), ("B", 720, 839), ("C", 840, 899), ("D", 900, 924))
band = lambda t: next(b for b, lo, hi in BANDS if lo <= t <= hi)
med = lambda xs: (round(float(median(xs)), 3) if xs else None)
rate = lambda xs: (f"{sum(1 for x in xs if x)}/{len(xs)}" if xs else "0/0")


def solved(run, C, P):
    return es.solve_run(run["S"], run["K"], C, P)


def by_band(rows, key):
    return {b: [r[key] for r in rows if r["band"] == b and r[key] is not None] for b, _, _ in BANDS}


def run_p1(runs, rng, noise=0.0, stale_put=0, bump=None, legacy_units=False):
    rows = []
    for i, r in enumerate(runs):
        C = synth.quote(r["C"], rng, noise)
        src = runs[i - stale_put] if stale_put and i >= stale_put else r
        P = synth.quote(src["P"], rng, noise)
        if bump is not None:
            j = int(np.argmin(np.abs(r["K"] - r["F"]))); C = C.copy(); C[j] += bump * es.TICK
        s = solved(r, C, P)
        if s is None:
            continue
        if legacy_units:   # the first draft's unit rule: |K/F-1| <= 2 %, both legs solved
            u = np.isfinite(s["wc"]) & np.isfinite(s["wp"]) & (np.abs(s["K"] / s["F"] - 1) <= 0.02)
            e = np.abs(np.log(s["gc"][u] / s["gp"][u]))
            rows.append({"band": band(r["t"]), "R1": float(np.median(e)) if len(e) >= 3 else None, "A1": None, "n": int(u.sum())})
            continue
        q = es.p1(s, r["oic"], r["oip"])
        own, _ = es.pin(s["S"], s["K"], s["gc"], s["gp"], r["oic"], r["oip"])
        rows.append({"band": band(r["t"]), "R1": q["R1"], "A1": q["A1"], "n": q["n_units"], "near": q["near_tie"],
                     "oi_eq": (own == es.oi_pin(s["S"], s["K"], r["oic"], r["oip"])) if own is not None else None,
                     "bump_e": (float(np.max(q["e"])) if len(q["e"]) else None)})
    return rows


def show(title, rows, keys):
    print(f"\n== {title}")
    for k in keys:
        bb = by_band(rows, k)
        if k.startswith("R") or k in ("n", "bump_e", "skill"):
            print(f"   {k:8s} " + "  ".join(f"{b}:{med(v)} (n={len(v)})" for b, v in bb.items()))
        else:
            print(f"   {k:8s} " + "  ".join(f"{b}:{rate(v)}" for b, v in bb.items()))


def main():
    rng = np.random.default_rng(20261201)
    exp_days = [synth.day(100 + i, dte=0) for i in range(6)]
    ctl_days = [synth.day(200 + i, dte=1) for i in range(6)]
    flat = lambda days, **kw: [x for d in days for x in run_p1(d, rng, **kw)]

    # T1 clean: tick rounding only. P1 must pass on expiry and control days.
    show("T1 P1 clean, expiry days (tick rounding only)", flat(exp_days), ("R1", "n", "A1", "near"))
    show("T1 P1 clean, control dte 1", flat(ctl_days), ("R1", "n", "A1"))
    show("T1b same, first draft's unit rule (|K/F-1| <= 2 %): why the unit rule changed", flat(exp_days, legacy_units=True), ("R1", "n"))
    show("T1c P1 with +/-1 tick noise on every leg, expiry days", flat(exp_days, noise=1.0), ("R1", "A1"))
    show("T1d first draft's unit rule with +/-1 tick noise, expiry days", flat(exp_days, noise=1.0, legacy_units=True), ("R1", "n"))
    # T2 one leg moved five ticks: that strike's e must be large; the run median barely moves.
    show("T2 ATM call moved +5 ticks: max unit e per run, and the run median", flat(exp_days, bump=5), ("bump_e", "R1"))
    # T3 / NC1 stale put (t - 15 min): R1 must exceed 0.10 in bands C and D on expiry days.
    for lag in (3, 6, 9, 12):
        show(f"T3 NC1 stale put series ({lag * 5} min), expiry days", flat(exp_days, stale_put=lag), ("R1", "A1"))
    show("T3 NC1 stale put series (30 min), control dte 1", flat(ctl_days, stale_put=6), ("R1", "A1"))
    # T4 / NC2 OI concentrated at one strike: own pin equals the OI-only pin almost always.
    conc = [synth.day(300 + i, dte=0, oi_peak=24000.0) for i in range(3)]
    show("T4 NC2 OI concentrated at 24,000: own pin == OI-only pin", flat(conc), ("oi_eq",))
    show("T4 NC2 ordinary OI: own pin == OI-only pin", flat(exp_days), ("oi_eq",))

    # T5 P2 source agreement: two independent quotes of the same prices; then source B lagging 10 min.
    def run_p2(days, lag=0, noise=0.5):
        rows = []
        for d in days:
            for i, r in enumerate(d):
                a = solved(r, synth.quote(r["C"], rng, noise), synth.quote(r["P"], rng, noise))
                src = d[i - lag] if lag and i >= lag else r
                b = solved(r, synth.quote(src["C"], rng, noise), synth.quote(src["P"], rng, noise))
                if a is None or b is None:
                    continue
                q = es.p2(a, b, r["oic"], r["oip"])
                rows.append({"band": band(r["t"]), "R2": q["R2"], "A2": q["A2"]})
        return rows
    show("T5 P2 two independent quotes (+/-0.5 tick), expiry days", run_p2(exp_days), ("R2", "A2"))
    show("T5 P2 source B lagging 10 min, expiry days (must fail late)", run_p2(exp_days, lag=2), ("R2", "A2"))

    # T6 P3 repricing: clean; then w doubled (gamma halved) must lose the gamma test.
    def run_p3(days, wmult=1.0, noise=0.5):
        rows = []
        for d in days:
            qs = [solved(r, synth.quote(r["C"], rng, noise), synth.quote(r["P"], rng, noise)) for r in d]
            for i in range(len(d) - 1):
                s0 = qs[i]
                if s0 is None or qs[i + 1] is None:
                    continue
                if wmult != 1.0:
                    s0 = dict(s0, wc=s0["wc"] * wmult, wp=s0["wp"] * wmult, w_atm=s0["w_atm"] * wmult if s0["w_atm"] else None)
                o = es.p3(s0, qs[i + 1], d[i]["tau"], 5)
                if o is None or not o["full"]:
                    continue
                skill = 1 - median(o["full"]) / median(o["naive"]) if o["move_sd"] >= 0.25 and median(o["naive"]) > 0 else None
                conv = [cr / cp for cr, cp in zip(o["conv_real"], o["conv_pred"]) if cp >= 2 * es.TICK] if o["move_sd"] >= 1.0 else []
                rows.append({"band": band(d[i]["t"]), "skill": skill, "conv": conv})
        return rows
    def show_p3(title, rows):
        print(f"\n== {title}")
        sk = by_band(rows, "skill"); print("   skill    " + "  ".join(f"{b}:{med(v)} (n={len(v)})" for b, v in sk.items()))
        cv = {b: [x for r in rows if r["band"] == b for x in r["conv"]] for b, _, _ in BANDS}
        print("   convexity realised/predicted " + "  ".join(f"{b}:{med(v)} (n={len(v)})" for b, v in cv.items()))
    show_p3("T6 P3 repricing, clean, expiry days", run_p3(exp_days))
    show_p3("T6 P3 repricing, clean, control dte 1", run_p3(ctl_days))
    show_p3("T6 P3 with w doubled (gamma halved), expiry days: must fail", run_p3(exp_days, wmult=2.0))
    show_p3("T6 P3 with w halved (gamma doubled), expiry days: must fail", run_p3(exp_days, wmult=0.5))
    show_p3("T6 P3 with w x 1.25, expiry days (a 20-25 % gamma error)", run_p3(exp_days, wmult=1.25))
    show_p3("T6 P3 clean but +/-2 tick noise, expiry days", run_p3(exp_days, noise=2.0))
    show_p3("T6 P3 clean but +/-2 tick noise, control dte 1", run_p3(ctl_days, noise=2.0))

    # T7 sigma to the stop: F*w_atm against the planted value; nearest-strike straddle / 0.798 beside it.
    print("\n== T7 sigma to the stop: recovered / planted, and (nearest-strike straddle / 0.798) / planted")
    rec = {b: [] for b, _, _ in BANDS}; strd = {b: [] for b, _, _ in BANDS}
    for d in exp_days:
        for r in d:
            s = solved(r, synth.quote(r["C"], rng, 0.5), synth.quote(r["P"], rng, 0.5))
            if s is None or s["w_atm"] is None:
                continue
            true = r["F"] * r["w_at"]
            rec[band(r["t"])].append(es.sigma_to_stop(s) / true)
            j = int(np.argmin(np.abs(r["K"] - r["S"])))
            strd[band(r["t"])].append((s["C"][j] + s["P"][j]) / 0.798 / true)
    print("   F*w_atm   " + "  ".join(f"{b}:{med(v)}" for b, v in rec.items()))
    print("   straddle  " + "  ".join(f"{b}:{med(v)}" for b, v in strd.items()))

    # T8 Q2: planted vendor clocks recovered; a trading-minute clock is not a fixed offset.
    print("\n== T8 Q2 implied vendor expiry, minutes after the stop (median of day medians; band medians; day IQR)")
    def q2(days, offset, mode="fixed", stop=930, own=False):
        dm, bands, iqrs = [], {b: [] for b, _, _ in BANDS}, []
        for d in days:
            offs = []
            for r in d:
                if band(r["t"]) == "D":
                    continue
                s = solved(r, synth.quote(r["C"], rng, 0.5), synth.quote(r["P"], rng, 0.5))
                if s is None:
                    continue
                if own:   # NC1: an own IV on the stop-time clock must give offset 0
                    T = (stop - r["t"]) / 525600.0
                    ivc, ivp = s["wc"] / math.sqrt(T) * 100, s["wp"] / math.sqrt(T) * 100
                else:
                    iv = synth.vendor_iv(r, offset, stop, mode); ivc = ivp = iv
                o = es.implied_expiry_offset(s, ivc, ivp, stop - r["t"])
                offs.extend(o); bands[band(r["t"])].extend(o)
            if offs:
                dm.append(median(offs)); q = np.percentile(offs, [25, 75]); iqrs.append(q[1] - q[0])
        return dm, {b: med(v) for b, v in bands.items() if v}, med(iqrs)
    for label, off, mode, own in (("planted 0", 0, "fixed", False), ("planted +330", 330, "fixed", False),
                                  ("planted +340", 340, "fixed", False), ("planted +510", 510, "fixed", False),
                                  ("planted trading-minute clock", 0, "trading", False), ("NC1 own IV on the stop clock", 0, "fixed", True)):
        dm, bm, iq = q2(exp_days, off, mode, own=own)
        print(f"   {label:30s} median {med(dm)}  day range {round(min(dm),1)}..{round(max(dm),1)}  bands {bm}  IQR {iq}")
    # separation of +330 from +340 on 5 days: bootstrap interval of the median of day medians
    for off in (330, 340):
        dm, _, _ = q2([synth.day(900 + i, dte=0) for i in range(5)], off)
        bs = sorted(median(rng.choice(dm, size=len(dm), replace=True)) for _ in range(2000))
        print(f"   5 days, planted +{off}: median {med(dm)}, 95 % interval {round(bs[49],1)}..{round(bs[1949],1)}")

    # T8b Q2 decision rule with the calls-and-puts guard (es.q2_decide). Hypotheses as period R1.
    print("\n== T8b Q2 decision rule (hypotheses: H-stop 0, H-utc +330, H-2110 +340, H-midnight +510)")
    hyps = {"H-stop": 0.0, "H-utc": 330.0, "H-2110": 340.0, "H-midnight": 510.0}
    def q2_legs(days, off_c, off_p, stop=930, jitter=0.0):
        out = {"C": [], "P": [], "all": []}
        for d in days:
            day_off = rng.normal(0.0, jitter) if jitter else 0.0
            acc = {"C": [], "P": []}
            for r in d:
                if band(r["t"]) == "D":
                    continue
                s = solved(r, synth.quote(r["C"], rng, 0.5), synth.quote(r["P"], rng, 0.5))
                if s is None:
                    continue
                o = es.implied_expiry_offset(s, synth.vendor_iv(r, off_c + day_off, stop), synth.vendor_iv(r, off_p + day_off, stop),
                                             stop - r["t"], by_leg=True)
                acc["C"].extend(o["C"]); acc["P"].extend(o["P"])
            if acc["C"] and acc["P"]:
                out["C"].append(median(acc["C"])); out["P"].append(median(acc["P"])); out["all"].append(median(acc["C"] + acc["P"]))
        return out
    five = [synth.day(900 + i, dte=0) for i in range(5)]
    for label, oc, op, jit in (("calls and puts both +330", 330, 330, 0.0), ("calls and puts both +340", 340, 340, 0.0),
                               ("both +333", 333, 333, 0.0), ("both +334", 334, 334, 0.0), ("both +335 (midway)", 335, 335, 0.0), ("both +330, day-to-day sd 6 min", 330, 330, 6.0),
                               ("calls +330, puts +338", 330, 338, 0.0), ("calls +326, puts +336", 326, 336, 0.0),
                               ("both +400 (matches nothing)", 400, 400, 0.0)):
        o = q2_legs(five, oc, op, jitter=jit)
        r = es.q2_decide(o["all"], hyps, calls=o["C"], puts=o["P"])
        print(f"   {label:34s} median {round(r['median'],1)}  interval {round(r['lo'],1)}..{round(r['hi'],1)}  -> {r['verdict']}")
    r2 = es.q2_decide(q2_legs(five, 340, 340)["all"], {"H-stop": 0.0, "H-2110": 330.0, "H-utc": 330.0, "H-midnight": 500.0})
    print(f"   period R2 (H-2110 and H-utc share a time), planted on it: -> {r2['verdict']}")

    # T8c How often the Q2 rule names the wrong hypothesis when the vendor's clock wobbles from day to day.
    print("\n== T8c Q2 rule, 300 trials each: true clock +330 (H-utc); day medians drawn with a day-to-day sd; no calls/puts guard")
    g8 = np.random.default_rng(11)
    for nd in (5, 8, 11):
        for sd in (2.0, 4.0, 6.0, 10.0):
            res = [es.q2_decide(g8.normal(330.0, sd, nd), hyps, n=400)["verdict"] for _ in range(300)]
            right = sum(1 for v in res if v == "stands: H-utc"); wrong = sum(1 for v in res if v.startswith("stands") and v != "stands: H-utc")
            print(f"   {nd:2d} days, sd {sd:4.1f} min: stands H-utc {right}/300, stands a wrong one {wrong}/300, not separated or no match {300 - right - wrong}/300")

    # T9 P3 two-step: decay measured on quiet steps, gamma scored on big steps; step size judged against the
    # day's own realised moves. Even and uneven variance clocks.
    print("\n== T9 P3 two-step against the first statistic; 12 expiry days per clock; +/-0.5 tick noise")
    print("   columns: first statistic (T6's, pooled median) | two-step pooled median, 95 % interval, legs, verdict | the same per band | measured decay / assumed, by band | repricing error with and without convexity | step counts")
    def p3_pairs(days, wmult=1.0, noise=0.5, seed=7):
        g = np.random.default_rng(seed); pairs = []
        for di, d in enumerate(days):
            qs = [solved(r, synth.quote(r["C"], g, noise), synth.quote(r["P"], g, noise)) for r in d]
            for i in range(len(d) - 1):
                s0 = qs[i]
                if s0 is None or qs[i + 1] is None:
                    continue
                if wmult != 1.0:
                    s0 = dict(s0, wc=s0["wc"] * wmult, wp=s0["wp"] * wmult, w_atm=s0["w_atm"] * wmult if s0["w_atm"] else None)
                o = es.p3(s0, qs[i + 1], d[i]["tau"], 5)
                if o is not None and o["full"]:
                    pairs.append({"day": di, "band": band(d[i]["t"]), "o": o})
        return pairs
    def line(label, pairs):
        rows = es.p3_two_step(pairs)
        byday = {}; bb = {b: [] for b, _, _ in BANDS}; kk = {b: [] for b, _, _ in BANDS}
        first = [cr / cp for p in pairs if p["o"]["move_sd"] >= 1.0
                 for cr, cp in zip(p["o"]["conv_real"], p["o"]["conv_pred"]) if cp >= 2 * es.TICK]
        for r in rows:
            byday.setdefault(r["day"], []).extend(r["ratio"]); bb[r["band"]].extend(r["ratio"])
            if r["k"] is not None:
                kk[r["band"]].append(r["k"])
        v, c = es.p3_verdict(byday)
        pb = {}
        for b, _, _ in BANDS:
            bd = {}
            for r in rows:
                if r["band"] == b:
                    bd.setdefault(r["day"], []).extend(r["ratio"])
            vb, cb = es.p3_verdict(bd)
            pb[b] = "none" if cb is None else f"{cb[0]:.2f} [{cb[1]:.2f}, {cb[2]:.2f}] n={cb[3]} {vb}"
        unscored = sum(1 for r in rows if r["k"] is None); fb = sum(1 for r in rows if r["src"] == "band")
        ci = "none" if c is None else f"{c[0]:.2f} [{c[1]:.2f}, {c[2]:.2f}] n={c[3]} legs, {c[4]} days"
        print(f"   {label:34s} first {med(first)} | two-step {ci} {v} | " + "; ".join(f"{b}: {x}" for b, x in pb.items())
              + " | decay " + " ".join(f"{b}:{med(x)}" for b, x in kk.items())
              + f" | median abs error, rupees: with convexity {med([e for r in rows for e in r['err_gamma']])}, without {med([e for r in rows for e in r['err_no_gamma']])}"
              + f" | steps scored {len(rows) - unscored}, band fallback {fb}, not scored {unscored}")
    for clock in (None, "late_heavy", "late_light", "u_shape"):
        days = [synth.day(100 + i, dte=0, clock=clock) for i in range(12)]
        for wm, lab in ((1.0, "gamma right"), (2.0, "gamma halved"), (0.5, "gamma doubled"), (1.25, "w x 1.25"), (0.8, "w x 0.8")):
            line(f"{clock or 'even':10s} {lab}", p3_pairs(days, wmult=wm))
    line("even       gamma right, +/-2 ticks", p3_pairs([synth.day(100 + i, dte=0) for i in range(12)], noise=2.0))
    ctl = [synth.day(200 + i, dte=1) for i in range(12)]
    line("control dte 1, gamma right", p3_pairs(ctl))
    line("control dte 1, gamma halved", p3_pairs(ctl, wmult=2.0))
    line("control dte 1, gamma doubled", p3_pairs(ctl, wmult=0.5))
    line("4 days only, even, gamma right", p3_pairs([synth.day(100 + i, dte=0) for i in range(4)]))
    line("3 days only (under the floor)", p3_pairs([synth.day(100 + i, dte=0) for i in range(3)]))


if __name__ == "__main__":
    main()
