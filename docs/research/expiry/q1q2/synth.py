# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/synth.py
"""Synthetic index-option days with planted answers, for rehearsing the Q1/Q2 checks.
True model: Black-76, variance on trading minutes (252 x 375 a year), mild smile, prices rounded
to the 0.05 tick. With `clock`, the expiry session's variance is spread unevenly over its minutes
(the true decay then differs from a uniform one). Nothing here is market data."""
from __future__ import annotations
import math
import numpy as np
from expiry_solver import b76, TICK

YEAR_TM = 252 * 375.0
# variance per minute of the session, relative to an even clock (minute of the IST day -> weight)
CLOCKS = {
    "late_heavy": lambda t: 2.0 if t >= 870 else 1.0,      # the last hour carries double
    "late_light": lambda t: 0.5 if t >= 870 else 1.0,      # the last hour carries half
    "u_shape": lambda t: 1.8 if (t < 600 or t >= 885) else 0.7,
}


def day(seed, dte=0, spot0=24000.0, step_k=50.0, sig=0.12, stop=930, run_from=560, run_to=920, every=5,
        pin_k=None, oi_peak=None, fwd_basis=2.0, clock=None):
    """Runs every `every` minutes from run_from to run_to (minutes of the IST day).
    Returns a list of dicts: t, tau (trading minutes to the stop, incl. later sessions), S, F, K, w (true),
    C, P (unrounded true prices), oic, oip. `clock`: a key of CLOCKS; tau stays the even-clock minutes
    (what an observer would assume), while prices and the path follow the uneven clock."""
    rng = np.random.default_rng(seed)
    K = np.arange(round(spot0 * 0.93 / step_k) * step_k, spot0 * 1.07 + step_k, step_k)
    runs = []
    S = spot0
    base_oi = 2e6 * np.exp(-0.5 * ((K - spot0) / (0.015 * spot0)) ** 2) + 2e4
    oic = base_oi * np.where(K >= spot0, 1.0, 0.25) * rng.uniform(0.7, 1.3, len(K))
    oip = base_oi * np.where(K <= spot0, 1.0, 0.25) * rng.uniform(0.7, 1.3, len(K))
    if oi_peak is not None:
        i = int(np.argmin(np.abs(K - oi_peak))); oic[i] *= 40; oip[i] *= 40
    prev_t = None
    lam = CLOCKS[clock] if clock else None
    var_left = (lambda t: sum(lam(m) for m in range(t, stop)) + 375.0 * dte) if lam else (lambda t: (stop - t) + 375.0 * dte)
    for t in range(run_from, run_to + 1, every):
        tau = (stop - t) + 375.0 * dte
        if prev_t is not None:
            dv = (var_left(prev_t) - var_left(t)) if lam else (t - prev_t)
            S *= math.exp(sig * math.sqrt(dv / YEAR_TM) * rng.standard_normal())
        prev_t = t
        F = S + fwd_basis * (dte + 0.1)
        w_at = sig * math.sqrt((var_left(t) if lam else tau) / YEAR_TM)
        m = np.log(K / F) / w_at
        w = w_at * (1.0 - 0.03 * m + 0.02 * m * m).clip(0.6, 3.0)
        C = b76(F, K, w, True); P = b76(F, K, w, False)
        runs.append({"t": t, "tau": tau, "S": S, "F": F, "K": K, "w": w, "w_at": w_at, "C": C, "P": P,
                     "oic": oic.copy(), "oip": oip.copy()})
    return runs


def quote(x, rng=None, noise_ticks=0.0):
    """Round a true price to the tick (floor one tick); optional +/- noise in ticks."""
    x = np.asarray(x, dtype=float)
    if rng is not None and noise_ticks > 0:
        x = x + TICK * noise_ticks * rng.standard_normal(x.shape)
    return np.maximum(np.round(x / TICK) * TICK, TICK)


def vendor_iv(run, offset_min, stop, mode="fixed"):
    """Vendor IV in vol points on the vendor's own clock.
    fixed: calendar minutes to (stop + offset_min), 365-day year.
    trading: trading minutes to the stop, 252 x 375 year (not a fixed calendar offset)."""
    if mode == "fixed":
        cal = (stop - run["t"]) + offset_min + 1440.0 * round((run["tau"] - (stop - run["t"])) / 375.0)
        T = cal / 525600.0
    else:
        T = run["tau"] / YEAR_TM
    return np.round(run["w"] / math.sqrt(T) * 100.0, 2)
