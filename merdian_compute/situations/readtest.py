"""READ-1 stage 1: outcomes after an observation, and the comparisons made on them. Pure.

S110_READ1. Standard library only. Frozen text READ-1 v1.1 sections 5 and 7.

Rule 0a, stated so it can be checked: every outcome of an observation starts at the FIRST spot point strictly after
its decision time (the latest stored-at time of its inputs). Nothing at or before the decision time is an outcome,
and the start price is that first point's price. The tests alter the path at and before the decision time and
require every outcome to stay the same.
"""

from __future__ import annotations

import math
from datetime import date, datetime, time, timedelta
from typing import Optional

TAIL_DOWN_UNITS = 1.5                     # READ-1 section 5
TAIL_GAP_UNITS = 1.0
NEAR = timedelta(minutes=5)               # a price "at" a time is the last point at or before it, no older than this
SESSION_CLOSE = time(15, 30)
NEXT_AT, GAP_AT, EXPIRY_AT = time(10, 0), time(9, 20), time(14, 30)
PAIRED_MIN_WEEKS, VALID_MIN = 7, 4
SMALLER = {"size_30m", "size_close", "size_next", "down_close", "down_next", "tail_down", "overnight", "gap_tail", "exp_ratio"}
HIGHER = {"dir_close", "dir_next"}        # the hypothesis is a HIGHER value after the first state


def need(n: int) -> Optional[int]:
    """The smallest count k of n whose one-sided binomial chance under fair signs is 0.05 or less. None under 7 weeks."""
    if n < PAIRED_MIN_WEEKS:
        return None
    for k in range(n + 1):
        if sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n <= 0.05:
            return k
    return None


def at(points: list, t: datetime, not_before: datetime) -> Optional[float]:
    """The last price at or before t, no older than NEAR, and never before `not_before`. points: [(ts, price)] sorted."""
    best = None
    for ts, p in points:
        if ts > t:
            break
        if ts >= not_before and t - ts <= NEAR:
            best = p
    return best


def outcomes(paths: dict, day: date, next_day: Optional[date], expiry: Optional[date], decision_ts: datetime,
             unit: Optional[float], em: Optional[float], tz) -> dict:
    """Every stage-1 outcome of one observation, in units. paths: {day: [(ts, price)] sorted}. None where it cannot be formed."""
    names = sorted(SMALLER | HIGHER)
    out = {k: None for k in names}
    today = [(t, p) for t, p in paths.get(day, []) if t > decision_ts and t.time() <= SESSION_CLOSE]
    if not today or unit is None or unit <= 0:
        return out
    t0, s0 = today[0]
    out["start_ts"], out["start"] = t0, s0
    close = today[-1][1]
    out["dir_close"], out["size_close"] = (close - s0) / unit, abs(close - s0) / unit
    out["down_close"] = (s0 - min(p for _, p in today)) / unit
    if datetime.combine(day, SESSION_CLOSE, tz) - t0 >= timedelta(minutes=30):
        p30 = at(today, t0 + timedelta(minutes=30), t0)
        out["size_30m"] = None if p30 is None else abs(p30 - s0) / unit
    nxt = paths.get(next_day, []) if next_day else []
    if nxt:
        first = nxt[0][0]
        p10 = at(nxt, datetime.combine(next_day, NEXT_AT, tz), first)
        if p10 is not None:
            upto = [p for t, p in nxt if t <= datetime.combine(next_day, NEXT_AT, tz)]
            out["dir_next"], out["size_next"] = (p10 - s0) / unit, abs(p10 - s0) / unit
            out["down_next"] = (s0 - min([p for _, p in today] + upto)) / unit
            out["tail_down"] = 1.0 if out["down_next"] >= TAIL_DOWN_UNITS else 0.0
        pg = at(nxt, datetime.combine(next_day, GAP_AT, tz), first)
        if pg is not None:
            out["overnight"] = abs(pg - close) / unit
            out["gap_tail"] = 1.0 if out["overnight"] >= TAIL_GAP_UNITS else 0.0
    if em and em > 0 and expiry and expiry > day:
        ex = paths.get(expiry, [])
        pe = at(ex, datetime.combine(expiry, EXPIRY_AT, tz), ex[0][0]) if ex else None
        out["exp_ratio"] = None if pe is None else abs(pe - s0) / em
    return out


def mean(xs: list) -> Optional[float]:
    return sum(xs) / len(xs) if xs else None


def effect(first: list, second: list, outcome: str) -> Optional[float]:
    """Positive = the hypothesised direction. SMALLER outcomes: second minus first. HIGHER outcomes: first minus second."""
    a, b = mean(first), mean(second)
    if a is None or b is None:
        return None
    return (b - a) if outcome in SMALLER else (a - b)


def rows_of(obs: list, reading: str, outcome: str, states: tuple, only=None) -> list:
    """[(week, state, value)] for observations in one of the two states with the outcome formed."""
    out = []
    for o in obs:
        s, v = o["states"].get(reading), o["out"].get(outcome)
        if s in states and v is not None and (only is None or only(o)):
            out.append((o["week"], s, v))
    return out


def compare(obs: list, reading: str, outcome: str, states: tuple, benchmarks: dict, only=None) -> dict:
    """The paired and the across-week comparison of one reading on one outcome, and the benchmark cells."""
    a, b = states
    rows = rows_of(obs, reading, outcome, states, only)
    weeks = {}
    for w, s, v in rows:
        weeks.setdefault(w, {a: [], b: []})[s].append(v)
    paired = {w: effect(d[a], d[b], outcome) for w, d in weeks.items() if d[a] and d[b] and len(d[a]) + len(d[b]) >= VALID_MIN}
    n, pos = len(paired), sum(1 for e in paired.values() if e > 0)
    cells = {}
    for bname, (b1, b2) in benchmarks.items():
        for bs in (b1, b2):
            sub = [(s, v) for o in obs for s, v in [(o["states"].get(reading), o["out"].get(outcome))]
                   if s in states and v is not None and o["states"].get(bname) == bs and (only is None or only(o))]
            cells[f"{bname}={bs}"] = {"effect": effect([v for s, v in sub if s == a], [v for s, v in sub if s == b], outcome),
                                      "n": (sum(1 for s, _ in sub if s == a), sum(1 for s, _ in sub if s == b))}
    k = need(n)
    holds = all(c["effect"] is not None and c["effect"] > 0 for c in cells.values())
    if n < PAIRED_MIN_WEEKS:
        verdict = "DESCRIPTIVE (fewer than 7 paired weeks)"
    elif pos >= k and holds:
        verdict = "NOMINATED"
    elif pos >= k:
        verdict = "COUNT MET, BENCHMARKS NOT"
    elif abs(pos - n / 2) <= 1:
        verdict = "ADDS NOTHING"
    else:
        verdict = "UNDECIDED"
    return {"reading": reading, "outcome": outcome, "states": states,
            "n_obs": (sum(1 for _, s, _ in rows if s == a), sum(1 for _, s, _ in rows if s == b)),
            "mean": (mean([v for _, s, v in rows if s == a]), mean([v for _, s, v in rows if s == b])),
            "pooled_effect": effect([v for _, s, v in rows if s == a], [v for _, s, v in rows if s == b], outcome),
            "paired_weeks": n, "weeks_hypothesised_sign": pos, "need": k, "mean_weekly_effect": mean(list(paired.values())),
            "across_weeks": effect([mean(d[a]) for d in weeks.values() if d[a]], [mean(d[b]) for d in weeks.values() if d[b]], outcome),
            "weeks_with": (sum(1 for d in weeks.values() if d[a]), sum(1 for d in weeks.values() if d[b])),
            "benchmark_cells": cells, "verdict": verdict}
