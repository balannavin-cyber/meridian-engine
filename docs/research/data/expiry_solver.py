# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/expiry_solver.py
"""Own solve for the expiry-lane studies Q1 and Q2 (pre-registration text is the authority).

Black-76 on the run's parity forward, discount factor 1. A price fixes w = sigma*sqrt(T);
gamma and delta are functions of w, so nothing here needs a clock except Q2's implied time.
P3 measures the time decay on quiet steps instead of assuming it (p3_two_step); the assumed
decay only sets the scale. Rule v1.2 is imported, not re-implemented.
Pure: reads no environment, opens no client. numpy + stdlib + merdian_compute.gamma_v2.
"""
from __future__ import annotations
import math
from statistics import median
import numpy as np
from merdian_compute.gamma_v2 import strike_gamma_v2

TICK = 0.05
W_LO, W_HI, W_STEPS = 1e-4, 2.0, 60
FWD_BAND = 0.004          # parity forward: strikes within 0.4 % of spot
UNIT_SD = 2.0             # P1/P2/P3 units: |ln(K/F)| <= UNIT_SD * w_atm
MIN_PX = 1.0              # ... and leg price >= 1 rupee (20 ticks)
PIN_BAND = 0.05           # pin: strikes within 5 % of spot (rule v1.2 band)
NEAR_TIE = 0.95           # runner-up gross / top gross at or above this = near-tie
P3_QUIET = 0.5            # P3: a step with |F'-F| under this many realised step sds measures the decay
P3_MOVE = 1.0             # P3: a step with |F'-F| at or over this many realised step sds is scored
P3_SCALE_MIN = 12         # P3: steps a day needs for its realised step sd (median |F'-F| / 0.6745)
P3_MIN_TICKS = 2          # P3: legs need >= 2 ticks of assumed decay (quiet) or predicted convexity (scored)
P3_QUIET_MIN = 3          # P3: quiet steps needed for a measured decay
P3_PASS = (0.80, 1.25)    # P3: pooled median must lie here
P3_CI = (0.67, 1.50)      # P3: and the day-clustered 95 % interval here
P3_MIN_LEGS, P3_MIN_DAYS = 30, 4
BOOT_N, BOOT_SEED = 2000, 20261201
Q2_TOL = 15.0             # Q2: a hypothesis must be within this many minutes of the median of day medians
_erf = np.vectorize(math.erf, otypes=[float])


def ncdf(x):
    return 0.5 * (1.0 + _erf(np.asarray(x, dtype=float) / math.sqrt(2.0)))


def npdf(x):
    x = np.asarray(x, dtype=float)
    return np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def b76(F, K, w, is_call):
    K = np.asarray(K, dtype=float); w = np.asarray(w, dtype=float)
    d1 = np.log(F / K) / w + 0.5 * w
    d2 = d1 - w
    call = F * ncdf(d1) - K * ncdf(d2)
    put = K * ncdf(-d2) - F * ncdf(-d1)
    return np.where(is_call, call, put)


def solve_w(price, F, K, is_call):
    """w per leg by bisection; nan where the price does not pin it
    (price <= intrinsic + one tick, or outside the bracket)."""
    price = np.asarray(price, dtype=float); K = np.asarray(K, dtype=float)
    intrinsic = np.where(is_call, np.maximum(F - K, 0.0), np.maximum(K - F, 0.0))
    ok = np.isfinite(price) & (price > intrinsic + TICK + 1e-9)
    lo = np.full(K.shape, W_LO); hi = np.full(K.shape, W_HI)
    ok &= (b76(F, K, lo, is_call) < price) & (b76(F, K, hi, is_call) > price)
    for _ in range(W_STEPS):
        mid = 0.5 * (lo + hi)
        below = b76(F, K, mid, is_call) < price
        lo = np.where(below, mid, lo); hi = np.where(below, hi, mid)
    return np.where(ok, 0.5 * (lo + hi), np.nan)


def parity_forward(S, K, C, P):
    m = np.isfinite(C) & np.isfinite(P) & (C > 0) & (P > 0) & (np.abs(K / S - 1.0) <= FWD_BAND)
    return float(np.median(K[m] + C[m] - P[m])) if m.any() else None


def leg_gamma(S, F, K, w):
    d1 = np.log(F / K) / w + 0.5 * w
    return npdf(d1) / (S * w)


def leg_delta(F, K, w, is_call):
    d1 = np.log(F / K) / w + 0.5 * w
    return np.where(is_call, ncdf(d1), ncdf(d1) - 1.0)


def w_atm(F, K, wc, wp):
    """w at K = F: linear in K between the bracketing strikes, each strike's w the mean
    of the legs that have one. None if either bracketing strike has no w."""
    both = np.isfinite(wc) & np.isfinite(wp)
    ws = np.where(both, 0.5 * (wc + wp), np.where(np.isfinite(wc), wc, wp))
    lo = [i for i in range(len(K)) if K[i] <= F and np.isfinite(ws[i])]
    hi = [i for i in range(len(K)) if K[i] >= F and np.isfinite(ws[i])]
    if not lo or not hi:
        return None
    i, j = max(lo, key=lambda a: K[a]), min(hi, key=lambda a: K[a])
    if K[i] == K[j]:
        return float(ws[i])
    return float(ws[i] + (ws[j] - ws[i]) * (F - K[i]) / (K[j] - K[i]))


def solve_run(S, K, C, P):
    """One run, one price source. Returns None if there is no parity forward."""
    K = np.asarray(K, dtype=float); C = np.asarray(C, dtype=float); P = np.asarray(P, dtype=float)
    F = parity_forward(S, K, C, P)
    if F is None:
        return None
    wc = solve_w(C, F, K, True); wp = solve_w(P, F, K, False)
    with np.errstate(all="ignore"):
        gc = leg_gamma(S, F, K, wc); gp = leg_gamma(S, F, K, wp)
        wa = w_atm(F, K, wc, wp)
    return {"S": S, "F": F, "K": K, "C": C, "P": P, "wc": wc, "wp": wp, "gc": gc, "gp": gp, "w_atm": wa}


def _g(x):
    return None if x is None or not np.isfinite(x) or x <= 0 else float(x)


def pin(S, K, gc, gp, oic, oip):
    """Gross pin under rule v1.2 on the given leg gammas. Returns (pin, near_tie)."""
    rows = []
    for k, a, b, oc, op in zip(K, gc, gp, oic, oip):
        if abs(k - S) > PIN_BAND * S or (oc + op) <= 0:
            continue
        gs, _ = strike_gamma_v2(_g(a), _g(b), float(k), float(S))
        if gs is None:
            continue
        gross = gs * (oc + op) * S * S / 1e7
        if gross > 0:
            rows.append((-gross, abs(k - S), float(k)))
    if not rows:
        return None, False
    rows.sort()
    near = len(rows) > 1 and (rows[1][0] / rows[0][0]) >= NEAR_TIE
    return rows[0][2], near


def oi_pin(S, K, oic, oip):
    rows = sorted((-(oc + op), abs(k - S), float(k)) for k, oc, op in zip(K, oic, oip)
                  if abs(k - S) <= PIN_BAND * S and (oc + op) > 0)
    return rows[0][2] if rows else None


def units(r, min_px=MIN_PX):
    """Strikes that count as units: both legs solved, inside UNIT_SD * w_atm of the forward,
    both prices at or above min_px."""
    if r is None or r["w_atm"] is None:
        return np.zeros(0, dtype=bool) if r is None else np.zeros(len(r["K"]), dtype=bool)
    return (np.isfinite(r["wc"]) & np.isfinite(r["wp"]) & (r["C"] >= min_px) & (r["P"] >= min_px)
            & (np.abs(np.log(r["K"] / r["F"])) <= UNIT_SD * r["w_atm"]))


def p1(r, oic, oip):
    """Leg agreement. R1 = median |ln(g_call/g_put)| over units; A1 = call-arm pin equals put-arm pin
    (None on a near-tie in either arm, or when an arm has no pin)."""
    u = units(r)
    e = np.abs(np.log(r["gc"][u] / r["gp"][u])) if u.any() else np.array([])
    nan = np.full(len(r["K"]), np.nan)
    pc, tc = pin(r["S"], r["K"], r["gc"], nan, oic, oip)
    pp, tp = pin(r["S"], r["K"], nan, r["gp"], oic, oip)
    a1 = None if (pc is None or pp is None or tc or tp) else (pc == pp)
    return {"R1": float(np.median(e)) if len(e) >= 3 else None, "n_units": int(u.sum()), "A1": a1,
            "near_tie": bool(tc or tp), "e": e, "unit_K": r["K"][u]}


def p2(ra, rb, oic, oip):
    """Source agreement on legs solved under both sources (units of source A)."""
    u = units(ra)
    e = []
    for g1, g2 in ((ra["gc"], rb["gc"]), (ra["gp"], rb["gp"])):
        m = u & np.isfinite(g1) & np.isfinite(g2) & (g1 > 0) & (g2 > 0)
        e.extend(np.abs(np.log(g1[m] / g2[m])).tolist())
    pa, ta = pin(ra["S"], ra["K"], ra["gc"], ra["gp"], oic, oip)
    pb, tb = pin(rb["S"], rb["K"], rb["gc"], rb["gp"], oic, oip)
    a2 = None if (pa is None or pb is None or ta or tb) else (pa == pb)
    return {"R2": median(e) if len(e) >= 3 else None, "A2": a2, "near_tie": bool(ta or tb)}


def p3(r0, r1, tau0, step):
    """Repricing between two runs `step` minutes apart, tau0 = minutes from the first run to the
    contract's stop time. Per unit leg, from this run's w alone and the next run's parity forward F'
    (the index spot is not used: it is frozen in the closing auction):
      y = next price - price - delta*(F'-F)            what is left after delta (decay + convexity)
      x = B76(F',K,w') - B76(F,K,w') - delta*(F'-F)    predicted convexity, w' = w*sqrt((tau0-step)/tau0)
      d = B76(F,K,w') - B76(F,K,w)                     assumed decay (variance uniform in time), negative
    Also: full/delta/naive absolute errors, conv_pred = x, conv_real = y - d (the first statistic,
    which takes the assumed decay as true), dF = F'-F, and move_sd = |F'-F| in the solver's own
    step sigmas (used by the first statistic only)."""
    if r0 is None or r1 is None or r0["w_atm"] is None or tau0 <= step:
        return None
    u = units(r0)
    if not u.any():
        return None
    F0 = r0["F"]; F1 = r1["F"]; shrink = math.sqrt((tau0 - step) / tau0)
    out = {"full": [], "delta": [], "naive": [], "conv_pred": [], "conv_real": [], "y": [], "x": [], "d": []}
    for is_call, w, p0, pn in ((True, r0["wc"], r0["C"], r1["C"]), (False, r0["wp"], r0["P"], r1["P"])):
        m = u & np.isfinite(pn) & (pn > 0)
        K = r0["K"][m]; w0 = w[m]; w1 = w0 * shrink
        full = p0[m] + b76(F1, K, w1, is_call) - b76(F0, K, w0, is_call)
        dlt = p0[m] + leg_delta(F0, K, w0, is_call) * (F1 - F0) + (b76(F0, K, w1, is_call) - b76(F0, K, w0, is_call))
        out["full"].extend(np.abs(pn[m] - full)); out["delta"].extend(np.abs(pn[m] - dlt))
        out["conv_pred"].extend(full - dlt); out["conv_real"].extend(pn[m] - dlt)
        out["naive"].extend(np.abs(pn[m] - p0[m]))
        dl = leg_delta(F0, K, w0, is_call) * (F1 - F0)
        out["y"].extend(pn[m] - p0[m] - dl); out["x"].extend(b76(F1, K, w1, is_call) - b76(F0, K, w1, is_call) - dl)
        out["d"].extend(b76(F0, K, w1, is_call) - b76(F0, K, w0, is_call))
    sig5 = F0 * r0["w_atm"] * math.sqrt(step / tau0)
    out["move_sd"] = abs(F1 - F0) / sig5 if sig5 > 0 else 0.0
    out["dF"] = F1 - F0
    return out


def p3_two_step(pairs):
    """P3's statistic. `pairs`: dicts with day, band and o (a p3() result), all from ONE arm
    (one index, one gate, expiry days or control days; never mixed).
    Step size is judged against the day's own moves, not the solver's w (which is the thing under
    test): a day's realised step sd = median |F'-F| over its steps / 0.6745; a day with fewer than
    P3_SCALE_MIN steps is not used.
    Step 1, decay measured: on quiet steps (under P3_QUIET realised sds), over legs with at least
      P3_MIN_TICKS of assumed decay, k = sum(y - x) / sum(d): realised decay as a multiple of the
      assumed decay. A day-band uses the median k of its own quiet steps when it has P3_QUIET_MIN of
      them; otherwise the median over the band's quiet steps on all the arm's days; otherwise the
      step is not scored.
    Step 2, gamma scored: on big steps (at or over P3_MOVE realised sds), over legs with at least
      P3_MIN_TICKS of predicted convexity, ratio = (y - k*d) / x: realised over predicted convexity.
    No step is used in both. Returns one row per big step: day, band, ratio (list), first (the first
    statistic's formula on the same legs, (y - d) / x), k and where k came from, and the absolute
    repricing error on the same legs with convexity (err_gamma) and without it (err_no_gamma),
    both after delta and the measured decay, in rupees."""
    tk = P3_MIN_TICKS * TICK
    moves = {}
    for p in pairs:
        moves.setdefault(p["day"], []).append(abs(p["o"]["dF"]))
    scale = {d: median(v) / 0.6745 for d, v in moves.items() if len(v) >= P3_SCALE_MIN and median(v) > 0}
    z = lambda p: abs(p["o"]["dF"]) / scale[p["day"]]
    pairs = [p for p in pairs if p["day"] in scale]
    by_db, by_b = {}, {}
    for p in pairs:
        o = p["o"]
        if z(p) >= P3_QUIET:
            continue
        y, x, d = (np.asarray(o[k], dtype=float) for k in ("y", "x", "d"))
        m = d <= -tk
        if not m.any():
            continue
        k = float(np.sum((y - x)[m]) / np.sum(d[m]))
        by_db.setdefault((p["day"], p["band"]), []).append(k); by_b.setdefault(p["band"], []).append(k)
    rows = []
    for p in pairs:
        o = p["o"]
        if z(p) < P3_MOVE:
            continue
        v, src = by_db.get((p["day"], p["band"]), []), "day-band"
        if len(v) < P3_QUIET_MIN:
            v, src = by_b.get(p["band"], []), "band"
        if len(v) < P3_QUIET_MIN:
            rows.append({"day": p["day"], "band": p["band"], "ratio": [], "first": [], "k": None, "src": None,
                         "err_gamma": [], "err_no_gamma": []})
            continue
        k = median(v)
        y, x, d = (np.asarray(o[q], dtype=float) for q in ("y", "x", "d"))
        m = x >= tk
        rows.append({"day": p["day"], "band": p["band"], "ratio": ((y - k * d) / x)[m].tolist(),
                     "first": ((y - d) / x)[m].tolist(), "k": k, "src": src,
                     "err_gamma": np.abs(y - k * d - x)[m].tolist(), "err_no_gamma": np.abs(y - k * d)[m].tolist()})
    return rows


def clustered_median_ci(by_day, n=BOOT_N, seed=BOOT_SEED):
    """Pooled median of the values in by_day (day -> list) and a 95 % interval from resampling whole
    days with replacement. Returns (median, lo, hi, n_values, n_days) or None."""
    days = [np.asarray(v, dtype=float) for v in by_day.values() if len(v)]
    if not days:
        return None
    rng = np.random.default_rng(seed)
    meds = np.empty(n)
    for i in range(n):
        meds[i] = np.median(np.concatenate([days[j] for j in rng.integers(0, len(days), len(days))]))
    lo, hi = np.percentile(meds, [2.5, 97.5])
    allv = np.concatenate(days)
    return float(np.median(allv)), float(lo), float(hi), int(len(allv)), len(days)


def p3_verdict(by_day):
    """PASS / FAIL / NO VERDICT for one arm and band, by the pre-registered lines."""
    c = clustered_median_ci(by_day)
    if c is None or c[3] < P3_MIN_LEGS or c[4] < P3_MIN_DAYS:
        return "NO VERDICT (floor)", c
    med, lo, hi = c[0], c[1], c[2]
    if P3_PASS[0] <= med <= P3_PASS[1] and lo >= P3_CI[0] and hi <= P3_CI[1]:
        return "PASS", c
    if hi < P3_PASS[0] or lo > P3_PASS[1]:
        return "FAIL", c
    return "NO VERDICT", c


def sigma_to_stop(r):
    """Clock-free one-sd move to the contract's stop, in index points: F * w_atm."""
    return None if r is None or r["w_atm"] is None else r["F"] * r["w_atm"]


# ---------------------------------------------------------------- Q2: the vendor's implied clock
def implied_expiry_offset(r, iv_c, iv_p, tau_stop_min, rel=0.01, by_leg=False):
    """Per near-money leg (|K/F-1| <= rel, vendor IV 1..100 vol points, w solved): the vendor's implied
    time T_v = (w / sigma_v)^2 in calendar minutes (365-day year), minus the minutes to the contract's
    stop. Returns the list of offsets in minutes (vendor expiry instant minus stop time); with
    by_leg, a dict {"C": [...], "P": [...]}."""
    out = {"C": [], "P": []}
    for leg, w, iv in (("C", r["wc"], iv_c), ("P", r["wp"], iv_p)):
        iv = np.asarray(iv, dtype=float)
        m = np.isfinite(w) & np.isfinite(iv) & (iv >= 1.0) & (iv <= 100.0) & (np.abs(r["K"] / r["F"] - 1.0) <= rel)
        tv = (w[m] / (iv[m] / 100.0)) ** 2 * 525600.0
        out[leg].extend((tv - tau_stop_min).tolist())
    return out if by_leg else out["C"] + out["P"]


def q2_decide(day_medians, hyps, calls=None, puts=None, tol=Q2_TOL, n=BOOT_N, seed=BOOT_SEED):
    """Which hypothesis, for one index and period. day_medians: one implied instant per expiry day
    (minutes after the stop); hyps: name -> minutes after the stop (names sharing a time are one
    candidate). The nearest candidate to the median of day medians STANDS only if (1) it is within
    tol, (2) the bootstrap 95 % interval of that median (days resampled) holds no other candidate's
    time, (3) the median is at least twice as close to it as to the next nearest candidate, and
    (4) where calls and puts day medians are given, each of them alone has the same nearest
    candidate. Returns a dict; `verdict` is the sentence to report."""
    groups = {}
    for name, t in hyps.items():
        groups.setdefault(float(t), []).append(name)
    cand = {"/".join(v): t for t, v in groups.items()}
    near = lambda x: min(cand, key=lambda k: abs(cand[k] - x))
    dm = np.asarray(day_medians, dtype=float); med = float(np.median(dm))
    rng = np.random.default_rng(seed)
    bs = np.array([np.median(dm[rng.integers(0, len(dm), len(dm))]) for _ in range(n)])
    lo, hi = (float(v) for v in np.percentile(bs, [2.5, 97.5]))
    pick = near(med); inside = [k for k, t in cand.items() if lo <= t <= hi and k != pick]
    rest = [k for k in cand if k != pick]
    second = min(rest, key=lambda k: abs(cand[k] - med)) if rest else None
    legs = {lab: near(float(np.median(v))) for lab, v in (("calls", calls), ("puts", puts)) if v is not None and len(v)}
    out = {"median": med, "lo": lo, "hi": hi, "nearest": pick, "others_in_interval": inside, "legs": legs}
    if abs(cand[pick] - med) > tol:
        out["verdict"] = "fixed clock, matching no hypothesis"
    elif inside:
        out["verdict"] = "not separated: " + ", ".join([pick] + inside)
    elif second is not None and abs(cand[pick] - med) > 0.5 * abs(cand[second] - med):
        out["verdict"] = f"not separated: {pick}, {second} (the median is not twice as close to one)"
    elif any(v != pick for v in legs.values()):
        out["verdict"] = "not separated: calls and puts differ (" + ", ".join(f"{k} {v}" for k, v in legs.items()) + ")"
    else:
        out["verdict"] = "stands: " + pick
    return out


def stop_minute(d, exchange="NSE"):
    """Minute of the IST day at which an index option expiring on date d stops trading.
    To 2026-07-31: 15:30. 2026-08-03 to 2026-12-04: 15:40 (ADR-022). From 2026-12-07: 15:30 on NSE
    (expiring index contracts); BSE not confirmed, so it raises."""
    s = str(d)
    if s <= "2026-07-31":
        return 930
    if s <= "2026-12-04":
        return 940
    if exchange == "NSE":
        return 930
    raise ValueError("BSE stop time from 2026-12-07 not confirmed")
