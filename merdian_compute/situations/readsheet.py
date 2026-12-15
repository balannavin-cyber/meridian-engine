"""READ-1 read sheet: one pure function per reading, and the stage-0 tallies. Pure.

S110_READ1. Standard library only; no clock, no environment, no network. Frozen text:
claude/meridian_trade_READ1_information_value_study_v1.1_FOR_FREEZE_2026-12-15.md (operator's freeze 2026-12-15
21:26 IST). The directions are those of Strategy Architecture v1.4 section 3.1, frozen 2026-12-14.

Every function takes the facts as arguments and returns a state name. A fact that is missing gives UNKNOWN; nothing
is filled in and nothing is defaulted (rule 0a: the caller passes only what was stored by the decision time, and
`known()` below is the one place that decides it).
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Optional

RULE = "READ-1"
UNKNOWN = "UNKNOWN"
NEAR_ZERO_R = 0.05                       # v1.4 A1.2
WALL_STABLE_POINTS = 6                   # v1.4 3.5: six consecutive scheduled 5-minute observations
PULLBACK_UNITS = 0.5                     # READ-1 section 5
RUN_WITHIN = timedelta(minutes=10)       # READ-1 section 2: the run at or after the grid time, within 10 minutes
LATE_AFTER = timedelta(minutes=15)       # build reading: an input stored later than this after the grid time was not known
PAIRED_MIN_WEEKS = 7                     # READ-1 section 7
VALID_MIN = 4                            # READ-1 section 6, check 1

# reading -> (the two states it is tested on, in the order: hypothesised-favourable, the other)
STATES = {
    "H1": ("POS", "NEG"), "H2": ("UPPER", "LOWER"), "H3": ("POS", "NEG"), "H4": ("FOR", "AGAINST"),
    "H5": ("FOR", "AGAINST"), "H6": ("RISING", "FALLING"), "H7": ("FOR", "AGAINST"), "H8": ("HIGHER", "LOWER"),
    "H9": ("INSIDE", "OUTSIDE"), "H10": ("ABOVE", "BELOW"), "H11": ("LOWER", "HIGHER"), "H12": ("POS", "NEG"),
    "B_RET5": ("UP", "DOWN"), "B_PREV": ("UP", "DOWN"), "B_VOL": ("LOW", "HIGH"),
}


def _f(x) -> Optional[float]:
    return None if x is None else float(x)


def known(stored_at: Optional[datetime], grid_ts: datetime) -> bool:
    """True when the input was stored no later than LATE_AFTER after the grid time. No stored-at time: not known."""
    return stored_at is not None and stored_at <= grid_ts + LATE_AFTER


def decision_time(stored: list) -> Optional[datetime]:
    """The latest stored-at time among the inputs an observation used. None when it used none."""
    xs = [t for t in stored if t is not None]
    return max(xs) if xs else None


def gamma_r(net, absnet) -> Optional[float]:
    net, absnet = _f(net), _f(absnet)
    return None if net is None or not absnet else abs(net) / absnet


def gamma_sign(net, absnet) -> str:
    """H1, H3, H12. V2 net gamma sign with the near-zero rule (A1.2)."""
    r = gamma_r(net, absnet)
    if r is None or r < NEAR_ZERO_R:
        return UNKNOWN
    return "POS" if float(net) > 0 else "NEG"


def gamma_half(net, absnet, cut: Optional[float]) -> str:
    """H2. Among positive readings only: R at or above the cut is UPPER."""
    if cut is None or gamma_sign(net, absnet) != "POS":
        return UNKNOWN
    return "UPPER" if gamma_r(net, absnet) >= cut else "LOWER"


def put_oi_iv(oi_now, oi_prev, iv_now, iv_prev) -> str:
    """H4 (v1.4 3.5). FOR: put OI up with put IV down. AGAINST: put OI up with put IV up."""
    if None in (oi_now, oi_prev, iv_now, iv_prev) or not float(oi_now) > float(oi_prev):
        return UNKNOWN
    if float(iv_now) < float(iv_prev):
        return "FOR"
    return "AGAINST" if float(iv_now) > float(iv_prev) else UNKNOWN


def futures_build(px_now, px_prev, oi_now, oi_prev) -> str:
    """H5. Last completed session against the one before, same contract. FOR: price up, OI up. AGAINST: price down, OI up."""
    if None in (px_now, px_prev, oi_now, oi_prev) or not float(oi_now) > float(oi_prev):
        return UNKNOWN
    if float(px_now) > float(px_prev):
        return "FOR"
    return "AGAINST" if float(px_now) < float(px_prev) else UNKNOWN


def annualised_basis(basis_pct, days_to_expiry) -> Optional[float]:
    if basis_pct is None or days_to_expiry is None or days_to_expiry <= 0:
        return None
    return float(basis_pct) * 365.0 / days_to_expiry


def basis_change(now: Optional[float], prev: Optional[float]) -> str:
    """H6. Annualised basis of the same contract against the previous completed session's close."""
    if now is None or prev is None or now == prev:
        return UNKNOWN
    return "RISING" if now > prev else "FALLING"


def stable_wall(points: list, last_grid: datetime):
    """The put-wall strike held on the six consecutive 5-minute grid points ending at `last_grid`, else None.

    points: [(grid_ts, strike)] of valid, known rows, one per grid point. A missing grid point breaks the run.
    """
    by = dict(points)
    need = [last_grid - timedelta(minutes=5 * i) for i in range(WALL_STABLE_POINTS)]
    if any(t not in by or by[t] is None for t in need):
        return None
    vals = {by[t] for t in need}
    return by[last_grid] if len(vals) == 1 else None


def wall_state(spot, latest_wall, stable) -> str:
    """H7. AGAINST: spot below the latest known put wall. FOR: a stable put wall below spot. Otherwise UNKNOWN."""
    spot = _f(spot)
    if spot is None:
        return UNKNOWN
    if latest_wall is not None and spot < float(latest_wall):
        return "AGAINST"
    if stable is not None and spot > float(stable):
        return "FOR"
    return UNKNOWN


def wall_oi(now, prev) -> str:
    """H8. OI at the put-wall strike against the same strike and expiry at the same time one session earlier."""
    if now is None or prev is None or float(now) == float(prev):
        return UNKNOWN
    return "HIGHER" if float(now) > float(prev) else "LOWER"


def corridor(spot, put_wall, call_wall) -> str:
    """H9. INSIDE: put wall < spot < call wall."""
    if None in (spot, put_wall, call_wall) or not float(put_wall) < float(call_wall):
        return UNKNOWN
    return "INSIDE" if float(put_wall) < float(spot) < float(call_wall) else "OUTSIDE"


def implied_vol(expected_move, forward, years) -> Optional[float]:
    """Annualised front ATM volatility from the expected move: EM = sigma * sqrt(T) * F."""
    if None in (expected_move, forward, years) or float(forward) <= 0 or years <= 0:
        return None
    return float(expected_move) / (float(forward) * math.sqrt(years))


def realised_vol(sessions: list) -> Optional[float]:
    """Annualised, from 5-minute log returns over the given completed sessions, including each close-to-open gap
    BETWEEN them (v1.4 3.5). sessions: [[price, ...], ...] oldest first; five are expected by the caller."""
    xs = [float(p) for s in sessions for p in s]
    if len(sessions) < 2 or any(len(s) < 2 for s in sessions) or any(p <= 0 for p in xs):
        return None
    ss = sum(math.log(b / a) ** 2 for a, b in zip(xs, xs[1:]))
    return math.sqrt(ss / len(sessions) * 252.0)


def iv_against_rv(iv: Optional[float], rv: Optional[float]) -> str:
    """H10."""
    if iv is None or rv is None or iv == rv:
        return UNKNOWN
    return "ABOVE" if iv > rv else "BELOW"


def vix_change(now, prev_close) -> str:
    """H11. Current VIX against the previous official close."""
    if now is None or prev_close is None or float(now) == float(prev_close):
        return UNKNOWN
    return "LOWER" if float(now) < float(prev_close) else "HIGHER"


def unit(spot, vix_prev_close) -> Optional[float]:
    """The one-day implied move: spot x (previous official VIX close / 100) / sqrt(252)."""
    if spot is None or vix_prev_close is None or float(vix_prev_close) <= 0:
        return None
    return float(spot) * float(vix_prev_close) / 100.0 / math.sqrt(252.0)


def is_pullback(spot, prev_close, u: Optional[float]) -> Optional[bool]:
    """Spot at least PULLBACK_UNITS units below the previous session's close. None when it cannot be told."""
    if None in (spot, prev_close, u) or u <= 0:
        return None
    return float(prev_close) - float(spot) >= PULLBACK_UNITS * u


def up_down(now, ref) -> str:
    if now is None or ref is None or float(now) == float(ref):
        return UNKNOWN
    return "UP" if float(now) > float(ref) else "DOWN"


def high_low(x: Optional[float], cut: Optional[float]) -> str:
    if x is None or cut is None:
        return UNKNOWN
    return "HIGH" if x >= cut else "LOW"


def median(xs: list) -> Optional[float]:
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def tally(obs: list, reading: str) -> dict:
    """Stage-0 counts for one reading. obs: [{"week", "states": {reading: state | "MISSING" | absent}}].

    An observation where the reading is absent is not in this reading's population (H3: not a pullback; H12: not 14:30).
    """
    a, b = STATES[reading]
    rows = [(o["week"], o["states"][reading]) for o in obs if reading in o["states"]]
    weeks = {}
    for w, s in rows:
        weeks.setdefault(w, []).append(s)
    valid = {w: sum(1 for s in ss if s in (a, b)) for w, ss in weeks.items()}
    both = sorted(w for w, ss in weeks.items() if a in ss and b in ss and valid[w] >= VALID_MIN)
    out = {"reading": reading, "states": (a, b), "observations": len(rows),
           "n": {s: sum(1 for _, x in rows if x == s) for s in (a, b, UNKNOWN, "MISSING")},
           "weeks": len(weeks), "weeks_with": {s: sum(1 for ss in weeks.values() if s in ss) for s in (a, b)},
           "weeks_both": len(both), "weeks_neither_or_thin": sum(1 for w in weeks if valid[w] < VALID_MIN)}
    out["comparison"] = ("PAIRED" if out["weeks_both"] >= PAIRED_MIN_WEEKS else
                         "ACROSS-WEEK ONLY" if out["weeks_with"][a] and out["weeks_with"][b] else "NONE")
    return out
