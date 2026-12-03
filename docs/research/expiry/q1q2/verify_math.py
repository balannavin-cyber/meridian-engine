# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/verify_math.py
"""Engineering validation, part 1: the solver's arithmetic against a second, separately written routine.
No market data. Acceptance lines are written here before the run:
  V1 price    solver b76 = independent Black-76 price                         |diff| <= 1e-9 x F
  V2 solve    solve_w recovers the w a price was made from (unrounded price)  rel error <= 1e-6
              and returns nan exactly where price <= intrinsic + 1 tick
  V3 gamma    leg_gamma = second difference of the independent price in spot, the forward moving in
              proportion to spot (Black-Scholes spot gamma)                    rel error <= 1e-4
  V4 delta    leg_delta = first difference of the independent price in the forward   |diff| <= 1e-6
  V5 identity call gamma = put gamma at one w; call delta - put delta = 1; at K = F gamma = pdf(w/2)/(S w)
  V6 a run    solve_run on an exact chain returns F and every leg's gamma     F: <= 1e-6 x F; gamma rel <= 1e-5
              (run 2 measured V6 against the second difference, which is itself good only to about 5e-5 (V3), and
              read 8.1e-5: a line set below its reference's precision. Recorded as mis-specified, not loosened;
              V6 now measures against the closed form written out separately. verify_math_output_run2_2026-12-03.txt)
Reported, no line: how far the gamma moves when a price moves one tick (by moneyness and time left).
  python3 verify_math.py
"""
from __future__ import annotations
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import numpy as np
import expiry_solver as es

FAIL = []


def check(name, ok, detail=""):
    print("%s  %s  %s" % ("PASS" if ok else "FAIL", name, detail), flush=True)
    if not ok:
        FAIL.append(name)


# ---- the second routine: scalar, erfc-based, Newton with a bisection fallback; shares no code with the solver
def N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def price(F, K, w, call):
    d1 = (math.log(F) - math.log(K)) / w + w / 2.0
    d2 = d1 - w
    return F * N(d1) - K * N(d2) if call else K * N(-d2) - F * N(-d1)


def implied_w(p, F, K, call):
    lo, hi = 1e-7, 5.0
    w = 0.02
    for _ in range(200):
        f = price(F, K, w, call) - p
        if f > 0:
            hi = w
        else:
            lo = w
        d1 = (math.log(F) - math.log(K)) / w + w / 2.0
        vega = F * math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
        nw = w - f / vega if vega > 1e-300 else 0.5 * (lo + hi)
        w = nw if lo < nw < hi else 0.5 * (lo + hi)
        if hi - lo < 1e-15:
            break
    return w


def fd_gamma_spot(S, F, K, w, call, discount=True):
    """Second difference in spot of the Black-Scholes price = (S/F) x the Black-76 price, the forward moving in
    proportion to spot. Run 1 of this file used a step of 1e-4 x S (a third of a standard deviation at the
    shortest w) and left out the discount S/F; both were errors of this check, kept in
    verify_math_output_run1_2026-12-03.txt. The step is now 1 % of one standard deviation."""
    h = S * w * 0.01
    r = F / S
    D = (S / F) if discount else 1.0
    return D * (price((S + h) * r, K, w, call) - 2 * price(F, K, w, call) + price((S - h) * r, K, w, call)) / (h * h)


def fd_delta_fwd(F, K, w, call):
    h = F * 1e-6
    return (price(F + h, K, w, call) - price(F - h, K, w, call)) / (2 * h)


def main():
    S = 24000.0
    W = [3e-4, 6e-4, 1e-3, 2e-3, 4e-3, 7.5e-3, 1.5e-2, 3e-2, 6e-2]   # sigma x sqrt(T): minutes to weeks
    M = [-2.5, -2, -1.5, -1, -0.5, -0.1, 0, 0.1, 0.5, 1, 1.5, 2, 2.5]
    e1 = e2 = e3 = e4 = 0.0; n = nan_ok = nan_n = 0; idc = idd = 0.0
    for b in (0.0, 5.0, 60.0):
        F = S + b
        for w in W:
            for m in M:
                K = F * math.exp(m * w)
                for call in (True, False):
                    p = price(F, K, w, call)
                    e1 = max(e1, abs(float(es.b76(F, np.array([K]), np.array([w]), call)[0]) - p) / F)
                    ws = float(es.solve_w(np.array([p]), F, np.array([K]), call)[0])
                    intr = max(F - K, 0.0) if call else max(K - F, 0.0)
                    if p <= intr + es.TICK + 1e-9:
                        nan_n += 1; nan_ok += math.isnan(ws)
                    else:
                        e2 = max(e2, abs(ws / w - 1)); n += 1
                        e2 = max(e2, abs(implied_w(p, F, K, call) / w - 1))   # the second routine recovers it too
                    g = float(es.leg_gamma(S, F, np.array([K]), np.array([w]))[0])
                    fd = fd_gamma_spot(S, F, K, w, call)
                    if fd > 1e-12:
                        e3 = max(e3, abs(g / fd - 1))
                    e4 = max(e4, abs(float(es.leg_delta(F, np.array([K]), np.array([w]), call)[0]) - fd_delta_fwd(F, K, w, call)))
                idd = max(idd, abs(float(es.leg_delta(F, np.array([K]), np.array([w]), True)[0]) - float(es.leg_delta(F, np.array([K]), np.array([w]), False)[0]) - 1))
            idc = max(idc, abs(float(es.leg_gamma(S, F, np.array([F]), np.array([w]))[0]) * S * w / (math.exp(-w * w / 8) / math.sqrt(2 * math.pi)) - 1))
    check("V1 price", e1 <= 1e-9, "max |diff|/F %.2e" % e1)
    check("V2 solve", e2 <= 1e-6 and nan_ok == nan_n, "max rel error %.2e on %d legs; nan on %d of %d legs at or under intrinsic + 1 tick" % (e2, n, nan_ok, nan_n))
    check("V3 gamma against a second difference in spot", e3 <= 1e-4, "max rel error %.2e" % e3)
    print("      reported: against the second difference of the UNDISCOUNTED price the gamma differs by F/S - 1 (%.3f %% at a 5-point basis, %.3f %% at 60 points)" % (5 / S * 100, 60 / S * 100))
    check("V4 delta against a first difference in the forward", e4 <= 1e-6, "max |diff| %.2e" % e4)
    check("V5 identities", idd <= 1e-12 and idc <= 1e-12, "delta %.1e, at-the-forward gamma %.1e (one gamma function serves both legs)" % (idd, idc))
    # V6: a whole run, exact prices
    eF = eg = 0.0; legs = 0
    for w_at, b in ((1e-3, 4.0), (4e-3, 9.0), (1.5e-2, 30.0)):
        F = S + b
        K = np.arange(22500.0, 25500.0 + 1, 50.0)
        wk = np.array([w_at * (1 - 0.03 * (math.log(k / F) / w_at) + 0.02 * (math.log(k / F) / w_at) ** 2) for k in K]).clip(0.6 * w_at, 3 * w_at)
        C = np.array([price(F, k, x, True) for k, x in zip(K, wk)]); P = np.array([price(F, k, x, False) for k, x in zip(K, wk)])
        s = es.solve_run(S, K, C, P)
        eF = max(eF, abs(s["F"] - F) / F)
        for i, k in enumerate(K):
            d1 = (math.log(F) - math.log(k)) / wk[i] + wk[i] / 2.0   # closed form, written out again here
            ref = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (S * wk[i])
            for g in (s["gc"][i], s["gp"][i]):
                if np.isfinite(g) and ref > 1e-12:
                    eg = max(eg, abs(g / ref - 1)); legs += 1
    check("V6 a run on exact prices", eF <= 1e-6 and eg <= 1e-5, "forward rel error %.1e; gamma max rel error %.1e on %d legs" % (eF, eg, legs))
    # reported: one tick of price error, as a change in gamma
    print("\nReported (no line): change in solved gamma for a price one tick higher, spot 24000, strike step 50")
    print("minutes to stop (sigma 12 %%) | at the forward | 1 sd out-of-the-money | 2 sd OTM | 1 sd in-the-money | 2 sd ITM")
    for mins in (5, 15, 30, 90, 180, 375, 375 * 3):
        w = 0.12 * math.sqrt(mins / (252 * 375.0)); F = S + 2.0
        row = []
        for m, call in ((0, True), (1, True), (2, True), (-1, True), (-2, True)):
            K = F * math.exp(m * w); p = price(F, K, w, call)
            w2 = float(es.solve_w(np.array([p + es.TICK]), F, np.array([K]), call)[0]); w1 = float(es.solve_w(np.array([p]), F, np.array([K]), call)[0])
            if math.isnan(w1) or math.isnan(w2):
                row.append("no solve (price %.2f)" % p)
            else:
                g1 = float(es.leg_gamma(S, F, np.array([K]), np.array([w1]))[0]); g2 = float(es.leg_gamma(S, F, np.array([K]), np.array([w2]))[0])
                row.append("%+.2f %% (price %.2f)" % ((g2 / g1 - 1) * 100, p))
        print("%5d | %s" % (mins, " | ".join(row)))
    print("\n%d FAILED %s" % (len(FAIL), FAIL) if FAIL else "\nALL PASS")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
