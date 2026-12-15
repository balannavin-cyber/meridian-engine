"""Strike ladder for a put credit spread: forward, own delta, expected move, premium adequacy. Pure.

S110_PA1. Standard library only; no clock, no environment, no network. Strategy Architecture v1.4 (frozen
2026-12-14) section 6, "Own delta: the calculation contract":

  model   Black (1976), forward delta, UNDISCOUNTED. No interest rate and no dividend is assumed. The futures
          basis is NOT used as a rate.
  F       the forward for the expiry from the chain itself: the median, over the listed strikes nearest spot
          that have a usable quote on BOTH legs, of  strike + call mid - put mid  (put-call parity on mids).
  T       calendar time from the decision run to the contract's stop time, in years on a 365-day basis.
  sigma   implied from the put's own mid under the same model and the same F.
  delta   absolute put delta = N(-d1),  d1 = (ln(F / K) + sigma^2 T / 2) / (sigma sqrt(T)).

Everything here is computed from ONE run (the decision run). Nothing reads a later cycle (rule 0a); the tests
assert it at the reader. An input that cannot be formed gives None, never a default.
"""

from __future__ import annotations

import math
from datetime import datetime
from decimal import Decimal
from typing import Optional

from merdian_compute.situations.premium import D, usable_quote

MODEL = "BLACK76-FWD-UNDISC-1"
FORWARD_STRIKES = 5          # strikes nearest spot used for the forward
FORWARD_MIN = 3              # fewer usable pairs than this: no forward
EXPECTED_MOVE_DIVISOR = Decimal("0.798")   # sqrt(2 / pi); the H1-B quantity
YEAR_SECONDS = 365 * 86400
SIGMA_LO, SIGMA_HI = 1e-4, 5.0


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def mid(row: Optional[dict]) -> Optional[Decimal]:
    """The mid of a usable quote, else None."""
    if row is None or not usable_quote(row.get("bid"), row.get("ask"))[0]:
        return None
    return (D(row["bid"]) + D(row["ask"])) / 2


def years_to(run_ts: datetime, stop_ts: datetime) -> Optional[float]:
    s = (stop_ts - run_ts).total_seconds()
    return s / YEAR_SECONDS if s > 0 else None


def _median(xs: list) -> Decimal:
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def forward(rows: dict, spot) -> Optional[dict]:
    """rows: {(strike, 'CE' | 'PE'): {'bid', 'ask', ...}} of ONE run and ONE expiry."""
    spot = D(spot)
    pairs = []
    for k in sorted({k for k, _ in rows}):
        c, p = mid(rows.get((k, "CE"))), mid(rows.get((k, "PE")))
        if c is not None and p is not None:
            pairs.append((k, k + c - p))
    near = sorted(pairs, key=lambda x: (abs(x[0] - spot), x[0]))[:FORWARD_STRIKES]
    if len(near) < FORWARD_MIN:
        return None
    return {"forward": _median([v for _, v in near]), "strikes": sorted(k for k, _ in near)}


def _d1(F: float, K: float, T: float, sigma: float) -> float:
    return (math.log(F / K) + 0.5 * sigma * sigma * T) / (sigma * math.sqrt(T))


def black_put(F: float, K: float, T: float, sigma: float) -> float:
    """Undiscounted Black (1976) put."""
    d1 = _d1(F, K, T, sigma)
    d2 = d1 - sigma * math.sqrt(T)
    return K * norm_cdf(-d2) - F * norm_cdf(-d1)


def implied_vol_put(price: float, F: float, K: float, T: float) -> Optional[float]:
    """Bisection on sigma. None when the price is at or below intrinsic, or above what the bracket can reach."""
    if T is None or T <= 0 or F <= 0 or K <= 0:
        return None
    if price <= max(K - F, 0.0) or price >= K:
        return None
    lo, hi = SIGMA_LO, SIGMA_HI
    if black_put(F, K, T, lo) > price or black_put(F, K, T, hi) < price:
        return None
    for _ in range(100):
        m = 0.5 * (lo + hi)
        if black_put(F, K, T, m) < price:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def abs_put_delta(F: float, K: float, T: float, sigma: float) -> float:
    return norm_cdf(-_d1(F, K, T, sigma))


def own_delta(put_row: Optional[dict], F, K, T: Optional[float]) -> Optional[dict]:
    """{'iv', 'delta'} for one put from its own mid, or None (no usable quote, no forward, no time, no solution)."""
    m = mid(put_row)
    if m is None or F is None or T is None:
        return None
    iv = implied_vol_put(float(m), float(F), float(K), T)
    if iv is None:
        return None
    return {"iv": iv, "delta": abs_put_delta(float(F), float(K), T, iv)}


def put_deltas(rows: dict, F, T: Optional[float], below) -> dict:
    """{strike: {'iv', 'delta'}} for every listed put strictly below `below` that has an own delta."""
    out = {}
    for (k, typ), row in rows.items():
        if typ == "PE" and k < D(below):
            d = own_delta(row, F, k, T)
            if d is not None:
                out[k] = d
    return out


def select_by_delta(deltas: dict, target: float) -> Optional[Decimal]:
    """The strike whose absolute own delta is nearest the target. A tie goes to the lower strike."""
    if not deltas:
        return None
    return min(deltas, key=lambda k: (abs(deltas[k]["delta"] - target), k))


# ---- call side (S110_CO1, CO-1 v1.1 section 5): the same model, forward and time; sigma from the call's own mid.
def black_call(F: float, K: float, T: float, sigma: float) -> float:
    """Undiscounted Black (1976) call."""
    d1 = _d1(F, K, T, sigma)
    d2 = d1 - sigma * math.sqrt(T)
    return F * norm_cdf(d1) - K * norm_cdf(d2)


def implied_vol_call(price: float, F: float, K: float, T: float) -> Optional[float]:
    """Bisection on sigma. None when the price is at or below intrinsic, or above what the bracket can reach."""
    if T is None or T <= 0 or F <= 0 or K <= 0:
        return None
    if price <= max(F - K, 0.0) or price >= F:
        return None
    lo, hi = SIGMA_LO, SIGMA_HI
    if black_call(F, K, T, lo) > price or black_call(F, K, T, hi) < price:
        return None
    for _ in range(100):
        m = 0.5 * (lo + hi)
        if black_call(F, K, T, m) < price:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def abs_call_delta(F: float, K: float, T: float, sigma: float) -> float:
    return norm_cdf(_d1(F, K, T, sigma))


def own_call_delta(call_row: Optional[dict], F, K, T: Optional[float]) -> Optional[dict]:
    """{'iv', 'delta'} for one call from its own mid, or None."""
    m = mid(call_row)
    if m is None or F is None or T is None:
        return None
    iv = implied_vol_call(float(m), float(F), float(K), T)
    if iv is None:
        return None
    return {"iv": iv, "delta": abs_call_delta(float(F), float(K), T, iv)}


def call_deltas(rows: dict, F, T: Optional[float], above) -> dict:
    """{strike: {'iv', 'delta'}} for every listed call strictly above `above` that has an own delta."""
    out = {}
    for (k, typ), row in rows.items():
        if typ == "CE" and k > D(above):
            d = own_call_delta(row, F, k, T)
            if d is not None:
                out[k] = d
    return out


def select_call_by_delta(deltas: dict, target: float) -> Optional[Decimal]:
    """The strike whose absolute own call delta is nearest the target. A tie goes to the HIGHER strike."""
    if not deltas:
        return None
    return min(deltas, key=lambda k: (abs(deltas[k]["delta"] - target), -k))


def expected_move(rows: dict, F) -> Optional[Decimal]:
    """(call mid + put mid) / 0.798 at the listed strike nearest the forward with a usable quote on both legs."""
    if F is None:
        return None
    best = None
    for k in sorted({k for k, _ in rows}):
        c, p = mid(rows.get((k, "CE"))), mid(rows.get((k, "PE")))
        if c is not None and p is not None and (best is None or (abs(k - F), k) < (abs(best[0] - F), best[0])):
            best = (k, c + p)
    return None if best is None else best[1] / EXPECTED_MOVE_DIVISOR


def adequacy(pick: dict, rows: dict) -> dict:
    """Executable credit of the spread and its share of maximum loss, from one run.

    credit   = short bid - long ask   (what could be taken at the quoted prices)
    max loss = width - credit
    status: OK, NO_USABLE_QUOTE (a leg has none), NON_POSITIVE_CREDIT (credit <= 0; ratio still reported).
    """
    s, l = rows.get((pick["short"], "PE")), rows.get((pick["long"], "PE"))
    if mid(s) is None or mid(l) is None:
        return {"status": "NO_USABLE_QUOTE", "credit": None, "max_loss": None, "ratio": None}
    credit = D(s["bid"]) - D(l["ask"])
    max_loss = pick["width"] - credit
    ratio = credit / max_loss if max_loss > 0 else None
    return {"status": "OK" if credit > 0 else "NON_POSITIVE_CREDIT", "credit": credit, "max_loss": max_loss, "ratio": ratio}
