"""MR-DATA: one solve of one expiry at one 5-minute mark, from last trades (plan section 9, condition B; engine, 26 Dec 2026).

Pure: no clock, no network, no database. The mathematics is expiry_solver.py of the expiry lane, an unchanged copy
(sha256 in SOLVER_SHA, over LF line ends, checked at import). Aggregation is the engine's rule v1.2, merdian_compute/gamma_v2.py, imported.
Used by gates G3, G4 and G5 and by the rebuild itself, so that what is proven is what is built.
"""
import hashlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(os.path.dirname(HERE)))]
SOLVER_SHA = "620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08"
with open(os.path.join(HERE, "expiry_solver.py"), "rb") as _f:
    if hashlib.sha256(_f.read().replace(b"\r\n", b"\n")).hexdigest() != SOLVER_SHA:
        raise SystemExit("STOPPED: expiry_solver.py is not the expiry lane's file")
import numpy as np  # noqa: E402
import expiry_solver as ES  # noqa: E402
from merdian_compute import gamma_v2 as V  # noqa: E402

FRESH_MIN, FORWARD_MIN = 15, 5        # minutes before the mark in which the trade must have started
FORWARD_STRIKES = 2                   # strikes the forward needs, within ES.FWD_BAND (0.4 %) of spot
THIN_BAND, THIN_STRIKES = 0.02, 5     # call and put both fresh, within 2 % of the forward
ATM_BAND = 0.01                       # nearest solved strike on each side, within 1 % of the forward
NEAR_TIE = 0.95                       # label only: the row's own runner-up holds this much of its own leader, or more
FILLED_HIGH = 0.20                    # label only: filled strikes' share of gross in the 5 % band


def solve_mark(spot, legs, mark):
    """spot: as text. mark: IST minute. legs: {(strike, 'CE'|'PE'): (price or None, open interest, start minute of the last trade
    or None)}. Returns {'blank': THIN_FWD | THIN | THIN_ATM} or the run's figures."""
    S = float(spot)
    K = np.array(sorted({k for k, _ in legs}), dtype=float)
    px = {o: np.full(len(K), np.nan) for o in ("CE", "PE")}
    age = {o: np.full(len(K), np.inf) for o in ("CE", "PE")}
    oi = {o: np.zeros(len(K)) for o in ("CE", "PE")}
    at = {k: i for i, k in enumerate(K)}
    for (k, o), (p, q, tr) in legs.items():
        i = at[float(k)]
        oi[o][i] = q or 0
        if tr is not None and p is not None and tr < mark:
            age[o][i] = mark - tr
            if age[o][i] <= FRESH_MIN:
                px[o][i] = float(p)
    C, P = px["CE"], px["PE"]
    five = (age["CE"] <= FORWARD_MIN) & (age["PE"] <= FORWARD_MIN) & (np.abs(K / S - 1.0) <= ES.FWD_BAND)
    if five.sum() < FORWARD_STRIKES:
        return {"blank": "THIN_FWD"}
    F = float(np.median(K[five] + C[five] - P[five]))
    if (np.isfinite(C) & np.isfinite(P) & (np.abs(K / F - 1.0) <= THIN_BAND)).sum() < THIN_STRIKES:
        return {"blank": "THIN"}
    wc, wp = ES.solve_w(C, F, K, True), ES.solve_w(P, F, K, False)
    both = np.isfinite(wc) & np.isfinite(wp)
    ws = np.where(both, 0.5 * (wc + wp), np.where(np.isfinite(wc), wc, wp))
    ok = np.isfinite(ws)
    lo, hi = np.flatnonzero(ok & (K <= F)), np.flatnonzero(ok & (K >= F))
    if not len(lo) or not len(hi) or K[lo[-1]] < F * (1 - ATM_BAND) or K[hi[0]] > F * (1 + ATM_BAND):
        return {"blank": "THIN_ATM"}
    atm = float(np.interp(F, [K[lo[-1]], K[hi[0]]], [ws[lo[-1]], ws[hi[0]]])) if lo[-1] != hi[0] else float(ws[lo[-1]])
    fill = np.interp(K, K[ok], ws[ok])          # straight line in strike; beyond the outermost, that one's value
    wc, wp = np.where(ok, wc, fill), np.where(ok, wp, fill)
    with np.errstate(all="ignore"):
        gc, gp = ES.leg_gamma(S, F, K, wc), ES.leg_gamma(S, F, K, wp)
    rows = V.build_v2_strike_rows([{"strike": repr(float(k)), "option_type": o, "oi": q, "spot": spot, "gamma": float(g) if math.isfinite(g) else None}
                                   for o, gs in (("CE", gc), ("PE", gp)) for k, q, g in zip(K, oi[o], gs)], spot)
    fig = V.summarise_v2_run(rows)
    gross, filled = fig["gross_band_cr"], set(K[~ok])
    share = sum(r["gross_cr"] for r in rows if r["in_band"] and r["strike"] in filled) / gross if gross > 0 else 0.0
    top, _, tie = pin(rows)
    return dict(fig, blank=None, pin=top, near_tie=tie >= NEAR_TIE, forward=F, w_atm=atm, n_filled=len(filled), filled_share=share, filled_high=share > FILLED_HIGH,
                K=K, wc=wc, wp=wp, solved=ok)


def pin(rows):
    """(strike with the largest gross in the 5 % band, lower strike on a tie; runner-up strike; runner-up / leader)."""
    top = sorted((-float(r["gross_cr"]), float(r["strike"])) for r in rows if r["in_band"] and float(r["gross_cr"]) > 0)
    if not top:
        return None, None, 0.0
    return top[0][1], top[1][1] if len(top) > 1 else None, top[1][0] / top[0][0] if len(top) > 1 else 0.0
