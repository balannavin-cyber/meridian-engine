"""CARRY-1: is the premium left worth the risk of holding? Pure functions; no I/O, no clock, no network.

S110_CARRY1. Frozen text: docs/research/s110/meridian_trade_CARRY1_hold_or_close_v1.1_FOR_FREEZE_2026-12-16.md
(frozen by the operator, Wed 16 Dec 2026 15:30 IST). Where this file and that text differ, the text governs.

A position is one one-lot credit spread. Its ledger is a set of MARKS (gross liability from executable quotes at a
stated time); a STEP is the difference of two marks. Gross liability and execution cost are kept apart (section 5).
Every reading at a decision uses data at or before the decision only (rule 0a; asserted in tests/test_carry1.py).

Readings made while building, none of them a new parameter:
  R1  A mark is the first cycle at or after the stated time, within 10 minutes, that has a run. If that run has no
      usable quote on a leg the mark is UNKNOWN; a later cycle is not searched.
  R2  The closing observation is the last cycle from 15:15 to 15:30 (the market's close) with usable quotes on both
      legs; the opening observation the first at or after 09:20.
  R3  Spot at a quarter-hour mark is the last stored spot at or before the mark and not more than 5 minutes old.
  R4  The at-the-money volatility is the mean of the put and call Black-76 volatilities at the strike nearest spot
      (one of them if only one solves).
  R5  IV-UP on the first session of a week has no earlier session in the week's data and is UNKNOWN.
  R6  A policy whose exit mark is UNKNOWN has no result for that position; it is counted, not filled in.
  R7  The upper-third cut of n sorted values is the smallest value of the top third: sorted[n - n // 3].
"""
from __future__ import annotations

import math
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from statistics import mean, median
from typing import Callable, Optional

from . import campaign as C
from . import harvest as H
from . import ladder as L
from .premium import D
from .readtest import need

CARRY_AT, MORNING_AT = time(14, 15), time(10, 0)
PLANNED_EXIT, LATE_EXIT = time(14, 30), time(15, 15)
CLOSE_FROM, CLOSE_UNTIL, OPEN_FROM = time(15, 15), time(15, 30), time(9, 20)
WITHIN = timedelta(minutes=10)
SPOT_MAX_AGE = timedelta(minutes=5)
QUARTERS = 8                     # 15-minute changes in the recent window
SESSION_FIRST, SESSION_LAST = time(9, 30), time(15, 15)   # the quarter-hour grid of both histories
TARGET_DELTA = 0.30
WIDTH = Decimal("0.01")
STRESS_SPOT, STRESS_VOL = 0.025, 0.20
DELTA_FLAG = 0.40
HARVEST_AT, RISK_AT = Decimal("0.5"), Decimal("2")
YEAR_MIN = 525600
DISCRIMINATORS = ("RQ", "MOVE", "IV_UP", "DELTA")
SIDES = ("PUT", "CALL", "POOLED")
POLICIES = ("HOLD", "CLOSE-ON-RQ", "CLOSE-ON-MOVE", "CLOSE-ON-IV_UP", "CLOSE-ON-DELTA", "CHECKPOINT-MECHANICAL")


# ------------------------------------------------------------------ marks
def mark_at(cycles: list, t: datetime) -> Optional[dict]:
    """R1: the first cycle at or after t, within 10 minutes, that has a run."""
    for c in cycles:
        if c["cycle_ts"] < t:
            continue
        if c["cycle_ts"] - t > WITHIN:
            return None
        if c["run"] is not None:
            return c
    return None


def gross(legs: list, cyc: Optional[dict]) -> Optional[dict]:
    """Gross liability from quotes alone: the short leg's ask minus the long leg's bid. None: no usable quote."""
    q = H.leg_quotes(legs, cyc["run"]) if cyc else None
    return None if q is None else {"ts": cyc["cycle_ts"], "L": H.close_cost(q), "q": q}


def closing_obs(cycles: list, legs: list) -> Optional[dict]:
    for c in reversed(cycles):
        if c["cycle_ts"].time() > CLOSE_UNTIL:
            continue
        if c["cycle_ts"].time() < CLOSE_FROM:
            break
        m = gross(legs, c)
        if m:
            return m
    return None


def opening_obs(cycles: list, legs: list) -> Optional[dict]:
    for c in cycles:
        if c["cycle_ts"].time() >= OPEN_FROM:
            m = gross(legs, c)
            if m:
                return m
    return None


def exec_cost(q: list, lot: int, rates: dict, exchange: str, slip) -> Decimal:
    """Rupees to close at this mark beyond the quoted liability: slippage and charges. Kept apart from L."""
    slipped = (H.close_cost(q, slip) - H.close_cost(q)) * lot
    return slipped + H.charges(H.position_orders([], [], q, slip), rates, lot, exchange)["total"]


def campaign_rupees(legs: list, q_open: list, q_close: list, lot: int, rates: dict, exchange: str, slip) -> Decimal:
    """Entry to exit, all in: costs are counted once at entry and once at exit, never per step."""
    points = H.open_credit(q_open, slip) - H.close_cost(q_close, slip)
    return points * lot - H.charges(H.position_orders(legs, q_open, q_close, slip), rates, lot, exchange)["total"]


# ------------------------------------------------------------------ model: volatility, Greeks, stress
def leg_vol(run: dict, leg: dict, F, T) -> Optional[dict]:
    row = run["rows"].get((D(leg["strike"]), leg["opt_type"]))
    return (L.own_delta if leg["opt_type"] == "PE" else L.own_call_delta)(row, F, leg["strike"], T)


def atm_vol(run: dict, F, T) -> Optional[float]:
    """R4: solved from the at-the-money straddle at the strike nearest spot."""
    if F is None or T is None or not T > 0:
        return None
    strikes = {k for (k, _typ) in run["rows"]}
    if not strikes:
        return None
    spot = D(run["spot"])
    k = min(strikes, key=lambda x: (abs(x - spot), x))
    vols = [v["iv"] for v in (L.own_delta(run["rows"].get((k, "PE")), F, k, T),
                              L.own_call_delta(run["rows"].get((k, "CE")), F, k, T)) if v]
    return mean(vols) if vols else None


def em_vol(run: dict, F, T) -> Optional[float]:
    em = L.expected_move(run["rows"], F) if F is not None else None
    return float(em) / (float(F) * math.sqrt(T)) if em and T and T > 0 else None


def model_liability(legs: list, vols: list, F: float, T: float, shift: float = 0.0, vol_mult: float = 1.0,
                    vol_add: float = 0.0, dT: float = 0.0) -> float:
    total = 0.0
    for leg, v in zip(legs, vols):
        f = L.black_put if leg["opt_type"] == "PE" else L.black_call
        p = f(F * (1 + shift), float(leg["strike"]), max(T - dT, 1e-9), v["iv"] * vol_mult + vol_add)
        total += p if leg["side"] == "SHORT" else -p
    return total


def positive(x: Optional[float]) -> Optional[float]:
    """A stress loss is the positive additional loss; zero or less is undefined, never favourable."""
    return x if x is not None and x > 0 else None


def risk(legs: list, run: dict, F, T) -> Optional[dict]:
    """Priced risk at a decision. The stress loss is the POSITIVE ADDITIONAL loss; else it is undefined (None)."""
    if F is None or T is None or not T > 0:
        return None
    vols = [leg_vol(run, leg, F, T) for leg in legs]
    if any(v is None for v in vols):
        return None
    F = float(F)
    against = -1.0 if legs[0]["opt_type"] == "PE" else 1.0
    v0 = model_liability(legs, vols, F, T)
    h = 0.001

    def extra(shift=0.0, mult=1.0):
        return model_liability(legs, vols, F, T, shift=shift, vol_mult=mult) - v0
    sl = extra(against * STRESS_SPOT, 1 + STRESS_VOL)
    short = next(v for leg, v in zip(legs, vols) if leg["side"] == "SHORT")
    return {"short_delta": short["delta"], "model": v0,
            "gamma": (model_liability(legs, vols, F, T, shift=h) + model_liability(legs, vols, F, T, shift=-h) - 2 * v0) / (F * h) ** 2,
            "vega": model_liability(legs, vols, F, T, vol_add=0.01) - v0,
            "theta": (model_liability(legs, vols, F, T, dT=1 / 365) - v0) if T > 1 / 365 else None,
            "stress": positive(sl), "stress_spot_1": extra(against * 0.01), "stress_spot_25": extra(against * STRESS_SPOT),
            "stress_vol": extra(0.0, 1 + STRESS_VOL)}


# ------------------------------------------------------------------ recent movement (the same in both histories)
def quarter_marks(t: datetime, prev_session: Optional[date]) -> Optional[list]:
    """The nine quarter-hour times ending at t, stepping back over the overnight break to the session before."""
    out, cur = [t], t
    for _ in range(QUARTERS):
        if cur.time() > SESSION_FIRST:
            cur = cur - timedelta(minutes=15)
        elif prev_session is None:
            return None
        else:
            cur = cur.replace(year=prev_session.year, month=prev_session.month, day=prev_session.day,
                              hour=SESSION_LAST.hour, minute=SESSION_LAST.minute)
            prev_session = None
        out.append(cur)
    return out[::-1]


def spot_at(points: list, t: datetime) -> Optional[float]:
    """R3: the last stored spot at or before t, not more than 5 minutes old. points: sorted [(ts, spot)]."""
    lo, hi = 0, len(points)
    while lo < hi:
        mid_ = (lo + hi) // 2
        if points[mid_][0] <= t:
            lo = mid_ + 1
        else:
            hi = mid_
    if lo == 0 or t - points[lo - 1][0] > SPOT_MAX_AGE:
        return None
    return float(points[lo - 1][1])


def recent(spots: list, times: list, sigma: Optional[float]) -> dict:
    """RQ and MOVE from nine spot readings. RQ needs the volatility; MOVE does not."""
    if spots is None or any(s is None for s in spots) or len(spots) != QUARTERS + 1:
        return {"rq": None, "move": None}
    move = abs(spots[-1] - spots[0]) / spots[-1]
    if not sigma:
        return {"rq": None, "move": move}
    mins = (times[-1] - times[0]).total_seconds() / 60
    real = sum((b - a) ** 2 for a, b in zip(spots, spots[1:]))
    return {"rq": real / (spots[-1] ** 2 * sigma ** 2 * mins / YEAR_MIN), "move": move}


def upper_third(values: list) -> Optional[float]:
    v = sorted(values)
    return v[len(v) - len(v) // 3] if len(v) >= 3 else None


def describe(values: list) -> dict:
    v = sorted(x for x in values if x is not None)
    if len(v) < 3:
        return {"n": len(v), "median": None, "lower_cut": None, "upper_cut": None}
    return {"n": len(v), "median": median(v), "lower_cut": v[len(v) // 3], "upper_cut": upper_third(v)}


def cuts_from_runs(rows: list) -> dict:
    """The fixed cuts, from the pin study's 12-month run file. Reads readings only; there is no outcome in it."""
    by: dict = {}
    for r in rows:
        if str(r.get("valid", "")).strip() != "1":
            continue
        try:
            rec = {"S": float(r["S"]), "sigma": float(r["sigma_atm"]), "left": int(float(r["dte_sess"]))}
        except (TypeError, ValueError):
            continue
        by.setdefault(r["symbol"], {})[(date.fromisoformat(r["day"]), r["tname"])] = rec
    out = {}
    for symbol, runs in sorted(by.items()):
        days = sorted({d for d, _ in runs})
        vals = {"carry": {"rq": [], "move": []}, "morning": {"rq": [], "move": []}}
        for i, d in enumerate(days):
            for kind, t in (("carry", CARRY_AT), ("morning", MORNING_AT)):
                r0 = runs.get((d, t.strftime("%H:%M")))
                if r0 is None or (kind == "carry") != (r0["left"] >= 1):
                    continue
                times = quarter_marks(datetime(d.year, d.month, d.day, t.hour, t.minute), days[i - 1] if i else None)
                if times is None:
                    continue
                pts = [runs.get((x.date(), x.strftime("%H:%M"))) for x in times]
                x = recent(None if any(p is None for p in pts) else [p["S"] for p in pts], times, r0["sigma"])
                for k in ("rq", "move"):
                    if x[k] is not None:
                        vals[kind][k].append(x[k])
        out[symbol] = {kind: {k: describe(v) for k, v in d.items()} for kind, d in vals.items()}
    return out


# ------------------------------------------------------------------ one position
def atm_table(days: list, data: dict, ft: Callable) -> dict:
    """{(day, time): at-the-money volatility at that mark}, for the IV-UP reading."""
    out = {}
    for d in days:
        if not data.get(d):
            continue
        tz = data[d][0]["cycle_ts"].tzinfo
        for t in (CARRY_AT, MORNING_AT):
            c = mark_at(data[d], datetime(d.year, d.month, d.day, t.hour, t.minute, tzinfo=tz))
            out[(d, t)] = atm_vol(c["run"], *ft(c["run"])) if c else None
    return out


def decision(kind: str, cyc: Optional[dict], legs: list, ft: Callable, spot_pts: list, prev_session: Optional[date],
             prev_atm: Optional[float], cut: dict, credit: Decimal, width: Decimal) -> dict:
    """Everything recorded at a decision point, from data at or before it."""
    out = {"kind": kind, "ts": None, "L": None, "q": None, "flags": {k: None for k in DISCRIMINATORS}, "why": None}
    if cyc is None:
        out["why"] = "NO_RUN_AT_DECISION"
        return out
    run = cyc["run"]
    out["ts"] = cyc["cycle_ts"]
    m = gross(legs, cyc)
    F, T = ft(run)
    sigma = atm_vol(run, F, T)
    times = quarter_marks(cyc["cycle_ts"].replace(minute=cyc["cycle_ts"].minute - cyc["cycle_ts"].minute % 15), prev_session)
    x = recent(None if times is None else [spot_at(spot_pts, t) for t in times], times, sigma)
    rk = risk(legs, run, F, T)
    out.update({"atm_vol": sigma, "em_vol": em_vol(run, F, T), "rq": x["rq"], "move": x["move"], "risk": rk,
                "years": T, "prev_atm": prev_atm})
    out["flags"] = {"RQ": None if x["rq"] is None or cut.get("rq") is None else x["rq"] >= cut["rq"],
                    "MOVE": None if x["move"] is None or cut.get("move") is None else x["move"] >= cut["move"],
                    "IV_UP": None if sigma is None or prev_atm is None else sigma > prev_atm,
                    "DELTA": None if rk is None else rk["short_delta"] >= DELTA_FLAG}
    if m is None:
        out["why"] = "NO_USABLE_QUOTE"
        return out
    out.update({"L": m["L"], "q": m["q"], "L_over_W": float(m["L"] / width),
                "ratio": (float(m["L"]) / rk["stress"]) if rk and rk["stress"] else None,
                "decayed": float(1 - m["L"] / credit) if credit else None})
    return out


def build_position(side: str, legs: list, pick: dict, entry_cyc: dict, days: list, data: dict, ft: Callable,
                   spot_pts: list, atm_by: dict, cuts: dict, meta: dict) -> dict:
    """The mark ledger of one position: entry, every decision, the parts of every step, the exits. No differences."""
    q0 = H.leg_quotes(legs, entry_cyc["run"])
    pos = dict(meta, side=side, short=pick["short"], long=pick["long"], width=abs(pick["short"] - pick["long"]),
               entry_ts=entry_cyc["cycle_ts"], status="OK", steps=[], legs=legs)
    if q0 is None:
        return dict(pos, status="NO_ENTRY_QUOTE")
    credit = H.open_credit(q0)
    pos.update(q_open=q0, credit=credit)
    d0, dx = entry_cyc["cycle_ts"].date(), days[-1]
    held = [d for d in days if d >= d0]
    tz = entry_cyc["cycle_ts"].tzinfo

    def at(d, t):
        return datetime(d.year, d.month, d.day, t.hour, t.minute, tzinfo=tz)

    def dec(kind, d, t):
        i = days.index(d)
        prev = days[i - 1] if i else None
        return decision(kind, mark_at(data[d], at(d, t)), legs, ft, spot_pts, prev,
                        atm_by.get((prev, t)) if prev else None, cuts["carry" if kind == "CARRY" else "morning"],
                        credit, pos["width"])
    for d in held[:-1]:
        nxt = held[held.index(d) + 1]
        a = dec("CARRY", d, CARRY_AT)
        end = gross(legs, mark_at(data[nxt], at(nxt, CARRY_AT)))
        pos["steps"].append(dict(a, day=d, sessions_left=len(held) - 1 - held.index(d), close=closing_obs(data[d], legs),
                                 open=opening_obs(data[nxt], legs), end=end))
    a = dec("MORNING", dx, MORNING_AT)
    pos["morning"] = dict(a, day=dx, sessions_left=0, end=gross(legs, mark_at(data[dx], at(dx, CARRY_AT))))
    pos["exits"] = {name: gross(legs, mark_at(data[dx], at(dx, t)))
                    for name, t in (("14:15", CARRY_AT), ("14:30", PLANNED_EXIT), ("15:15", LATE_EXIT))}
    return pos


# ------------------------------------------------------------------ outcomes (stage 1 only)
def step_outcome(pos: dict, s: dict, lot: int, rates: dict, exchange: str, slip) -> dict:
    """dL, its three parts, the all-in dP, and the adverse flag, for one step. UNKNOWN where a mark is missing."""
    out = {"dL": None, "dL_w": None, "dP": None, "adverse": None, "parts": {"rest": None, "gap": None, "next": None}}
    if s["L"] is None or s["end"] is None:
        return out
    L0, L1, W = s["L"], s["end"]["L"], pos["width"]
    k0, k1 = exec_cost(s["q"], lot, rates, exchange, slip), exec_cost(s["end"]["q"], lot, rates, exchange, slip)
    out.update({"dL": L0 - L1, "dL_w": float((L0 - L1) / W), "dP": (L0 * lot + k0) - (L1 * lot + k1),
                "K0": k0, "K1": k1, "adverse": (L0 - L1) < -L0, "dL_risk": float((L0 - L1) / (W - L0)) if W > L0 else None,
                "rupees": (L0 - L1) * lot})
    if s.get("close") and s.get("open"):
        out["parts"] = {"rest": float((L0 - s["close"]["L"]) / W), "gap": float((s["close"]["L"] - s["open"]["L"]) / W),
                        "next": float((s["open"]["L"] - L1) / W)}
    return out


def reconcile(pos: dict, outcomes: list, exit_name: str = "14:30") -> Optional[dict]:
    """Entry to first decision, the chained steps, and the final segment must sum to credit minus exit liability."""
    ex, last = pos["exits"].get(exit_name), pos["exits"].get("14:15")
    if ex is None or last is None or not pos["steps"] or pos["steps"][0]["L"] is None or any(o["dL"] is None for o in outcomes):
        return None
    parts = (pos["credit"] - pos["steps"][0]["L"]) + sum(o["dL"] for o in outcomes) + (last["L"] - ex["L"])
    return {"sum_of_segments": parts, "credit_minus_exit": pos["credit"] - ex["L"]}


def policy_exit(pos: dict, policy: str) -> tuple:
    """(exit mark or None, index of the step at which the position was closed or None for the planned exit)."""
    if policy != "HOLD":
        key = policy.replace("CLOSE-ON-", "")
        for i, s in enumerate(pos["steps"]):
            if policy == "CHECKPOINT-MECHANICAL":
                hit = s["L"] is not None and (s["L"] <= HARVEST_AT * pos["credit"] or s["L"] >= RISK_AT * pos["credit"])
            else:
                hit = s["flags"].get(key) is True
            if hit:
                return (None if s["L"] is None else {"L": s["L"], "q": s["q"], "ts": s["ts"]}), i
        if policy == "CHECKPOINT-MECHANICAL":
            m = pos["morning"]
            if m["L"] is not None and (m["L"] <= HARVEST_AT * pos["credit"] or m["L"] >= RISK_AT * pos["credit"]):
                return {"L": m["L"], "q": m["q"], "ts": m["ts"]}, len(pos["steps"])
    return pos["exits"]["14:30"], None


def policy_result(pos: dict, policy: str, outcomes: list, lot: int, rates: dict, exchange: str, slip) -> dict:
    ex, i = policy_exit(pos, policy)
    if ex is None:
        return {"rupees": None, "closed_at_step": i}
    skipped = [] if i is None else [o for o in outcomes[i:] if o["dL"] is not None]
    return {"rupees": campaign_rupees(pos["legs"], pos["q_open"], ex["q"], lot, rates, exchange, slip), "closed_at_step": i,
            "adverse_avoided": sum(1 for o in skipped if o["adverse"]),
            "loss_avoided": sum(-o["rupees"] for o in skipped if o["rupees"] < 0),
            "gain_given_up": sum(o["rupees"] for o in skipped if o["rupees"] > 0),
            "days_released": 0 if i is None else len(pos["steps"]) - i}


# ------------------------------------------------------------------ comparisons (week first, then count)
def select(rows: list, side: str) -> list:
    """PUT and CALL are read apart; POOLED is both."""
    return list(rows) if side == "POOLED" else [r for r in rows if r["side"] == side]


def separation(rows: list, flag: str, value: str = "dL_w") -> dict:
    """rows: steps with week, flags, the value and adverse. Section 8.1."""
    use = [r for r in rows if r[value] is not None and r["flags"].get(flag) is not None]
    weeks = {}
    for r in use:
        weeks.setdefault(r["week"], {True: [], False: []})[r["flags"][flag]].append(r[value])
    diffs = {w: mean(g[False]) - mean(g[True]) for w, g in sorted(weeks.items()) if g[True] and g[False]}
    fl, un = [r for r in use if r["flags"][flag]], [r for r in use if not r["flags"][flag]]

    def adverse(g):
        g = [r for r in g if r.get("adverse") is not None]
        return (sum(1 for r in g if r["adverse"]) / len(g)) if g else None
    n, pos = len(diffs), sum(1 for d in diffs.values() if d > 0)
    k = need(n)
    a_f, a_u = adverse(fl), adverse(un)
    if k is None:
        word = "INADEQUATE"
    elif pos >= k and a_f is not None and a_u is not None and a_f > a_u:
        word = "SEPARATES"
    else:
        word = "NOT SHOWN"
    return {"word": word, "weeks": n, "positive": pos, "need": k, "steps_flagged": len(fl), "steps_unflagged": len(un),
            "mean_flagged": mean(r[value] for r in fl) if fl else None, "mean_unflagged": mean(r[value] for r in un) if un else None,
            "mean_diff": mean(diffs.values()) if diffs else None, "min_diff": min(diffs.values()) if diffs else None,
            "max_diff": max(diffs.values()) if diffs else None, "adverse_flagged": a_f, "adverse_unflagged": a_u,
            "by_week": diffs}


def thirds(rows: list, key: str) -> list:
    v = sorted((r for r in rows if r.get(key) is not None), key=lambda r: r[key])
    n = len(v)
    return [v[: n // 3], v[n // 3: n - n // 3], v[n - n // 3:]] if n >= 9 else []


def crossed(rows: list, key: str, flag: str = "RQ", value: str = "dL_w") -> list:
    """Section 8.2: the value by thirds of a priced-risk reading (fixed by the reading alone), crossed with a flag."""
    out = []
    for name, g in zip(("low", "mid", "high"), thirds([r for r in rows if r[value] is not None], key)):
        for state in (False, True):
            c = [r for r in g if r["flags"].get(flag) is state]
            adv = [r for r in c if r.get("adverse") is not None]
            out.append({"third": name, "flag": state, "steps": len(c), "weeks": len({r["week"] for r in c}),
                        "mean": mean(r[value] for r in c) if c else None,
                        "adverse": (sum(1 for r in adv if r["adverse"]) / len(adv)) if adv else None})
    return out
