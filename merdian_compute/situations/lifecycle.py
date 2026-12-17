"""LIFE-1: what happens to a credit spread during its life. Pure functions; no I/O, no clock, no network.

S110_LIFE1. DESCRIPTIVE DISCOVERY on the CARRY-1 positions (same entries, same used weeks). It has no hypothesis, no
result word and no rule. It answers: when does a position earn, when does it give back, when does the bought leg
gain, and in which part of its life is the money made or lost.

A position's life is a list of MARKS. Every mark is taken from executable quotes at a stated time, and its state
(spot, forward, time, volatility) from the same run, so nothing at a mark uses data after it.

  ENTRY                the entry cycle (10:00 on the entry session)
  EOD-k                the last cycle from 15:15 to 15:30 with usable quotes on both legs, k sessions left
  OPEN-k               the first cycle at or after 09:20 with usable quotes, k sessions left (OPEN-0: expiry day)
  EXP hh:mm            expiry day at 10:00, 13:30, 14:15, 14:30 (the planned exit) and 15:15

Money, for the seller, per unit before the lot size:
  cost to close   L(t) = short ask - long bid
  cumulative      credit - L(t)                where credit = short bid - long ask at entry
  short leg       short bid at entry - short ask now          (what selling then buying back made)
  long leg        long bid now - long ask at entry            (what buying then selling made)
  short leg + long leg = cumulative, exactly.

Readings made while building (L1-L6), none of them a threshold on an outcome:
  L1  A timed mark follows CARRY-1 reading R1: first cycle at or after the time, within 10 minutes, that has a run; a
      leg without a usable quote there makes the mark UNKNOWN. A later cycle is not searched.
  L2  A SEGMENT joins two consecutive KNOWN marks of one position. If a mark between them is UNKNOWN the segment is
      UNKNOWN and is counted, not bridged. The entry day's first segment is ENTRY to EOD.
  L3  At ENTRY the cost to close is above the credit by the quote spread of the two legs. That amount is reported as
      its own line (ENTRY SPREAD), so the lines of a life add up to credit minus cost to close.
  L4  Attribution of a segment into spot, time and volatility uses Black-76 with each leg at its own solved
      volatility, in that order (spot first with the volatilities held at each strike, then time, then volatility).
      What the model does not explain is OTHER (quote spread, smile, rounding). It is an explanation, not a ledger.
  L5  Intrinsic value uses the spot of the same run; time value is cost to close less intrinsic value.
  L6  A day's extremes are the lowest and highest cost to close over the 5-minute cycles from that day's first mark
      to its last (expiry day: to 14:30), on cycles where both legs have usable quotes.
"""
from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal
from typing import Callable, Optional

from . import carry as K
from . import harvest as H

EXPIRY_MARKS = (("EXP 10:00", time(10, 0)), ("EXP 13:30", time(13, 30)), ("EXP 14:15", time(14, 15)),
                ("EXP 14:30", time(14, 30)), ("EXP 15:15", time(15, 15)))
PLANNED = "EXP 14:30"
SEGMENT_TYPES = ("ENTRY-DAY", "OVERNIGHT", "SESSION", "EXP open-10:00", "EXP 10:00-13:30", "EXP 13:30-14:15",
                 "EXP 14:15-14:30", "EXP 14:30-15:15")


# ------------------------------------------------------------------ one mark
def state(legs: list, run: dict, ft: Callable) -> dict:
    """Spot, forward, time, volatilities and the short strike's delta, from this run alone."""
    F, T = ft(run)
    vols = [K.leg_vol(run, leg, F, T) for leg in legs] if F is not None and T is not None and T > 0 else [None] * len(legs)
    short = next((v for leg, v in zip(legs, vols) if leg["side"] == "SHORT"), None)
    return {"spot": float(run["spot"]), "F": None if F is None else float(F), "T": T, "vols": vols,
            "short_delta": short["delta"] if short else None, "atm_vol": K.atm_vol(run, F, T)}


def intrinsic(legs: list, spot: float) -> float:
    total = 0.0
    for leg in legs:
        k = float(leg["strike"])
        v = max(0.0, k - spot) if leg["opt_type"] == "PE" else max(0.0, spot - k)
        total += v if leg["side"] == "SHORT" else -v
    return total


def make_mark(label: str, kind: str, d: date, left: int, legs: list, cyc: Optional[dict], ft: Callable,
              missing: str = "NO_RUN") -> dict:
    out = {"label": label, "kind": kind, "day": d, "left": left, "ts": None, "L": None, "q": None, "why": None}
    if cyc is None:
        out["why"] = missing
        return out
    out["ts"] = cyc["cycle_ts"]
    q = H.leg_quotes(legs, cyc["run"])
    if q is None:
        out["why"] = "NO_USABLE_QUOTE"
        return out
    st = state(legs, cyc["run"], ft)
    Lq = H.close_cost(q)
    short = next(x for x in q if x[0]["side"] == "SHORT")
    long_ = next(x for x in q if x[0]["side"] == "LONG")
    k_short, put = float(short[0]["strike"]), short[0]["opt_type"] == "PE"
    intr = intrinsic(legs, st["spot"])
    out.update(st, L=Lq, q=q, short_bid=short[1], short_ask=short[2], long_bid=long_[1], long_ask=long_[2],
               intrinsic=intr, time_value=float(Lq) - intr,
               dist=((st["spot"] - k_short) if put else (k_short - st["spot"])) / st["spot"])
    return out


def last_usable(cycles: list, legs: list, lo: time, hi: time) -> Optional[dict]:
    for c in reversed(cycles):
        t = c["cycle_ts"].time()
        if t > hi:
            continue
        if t < lo:
            break
        if H.leg_quotes(legs, c["run"]) is not None:
            return c
    return None


def first_usable(cycles: list, legs: list, lo: time) -> Optional[dict]:
    for c in cycles:
        if c["cycle_ts"].time() >= lo and H.leg_quotes(legs, c["run"]) is not None:
            return c
    return None


# ------------------------------------------------------------------ one life
def life(side: str, legs: list, pick: dict, entry_cyc: dict, days: list, data: dict, ft: Callable, meta: dict) -> dict:
    """Every mark of one position from entry to 15:15 on expiry day, and each day's extremes. No outcome is summed."""
    pos = dict(meta, side=side, short=pick["short"], long=pick["long"], width=abs(pick["short"] - pick["long"]),
               legs=legs, status="OK", marks=[], days=[])
    entry = make_mark("ENTRY", "ENTRY", entry_cyc["cycle_ts"].date(), 0, legs, entry_cyc, ft)
    if entry["L"] is None:
        return dict(pos, status="NO_ENTRY_QUOTE")
    credit = H.open_credit(entry["q"])
    held = [d for d in days if d >= entry["day"]]
    entry["left"] = len(held) - 1
    pos.update(credit=credit, q_open=entry["q"], cohort=len(held) - 1, entry_short_bid=entry["short_bid"],
               entry_long_ask=entry["long_ask"])
    tz = entry_cyc["cycle_ts"].tzinfo
    marks = [entry]
    for i, d in enumerate(held):
        left, cyc = len(held) - 1 - i, data.get(d) or []
        if i:
            marks.append(make_mark(f"OPEN-{left}", "OPEN", d, left, legs, first_usable(cyc, legs, K.OPEN_FROM), ft,
                                   "NO_USABLE_QUOTE"))
        if left:
            marks.append(make_mark(f"EOD-{left}", "EOD", d, left, legs, last_usable(cyc, legs, K.CLOSE_FROM, K.CLOSE_UNTIL),
                                   ft, "NO_USABLE_QUOTE"))
        else:
            for label, t in EXPIRY_MARKS:
                at = datetime(d.year, d.month, d.day, t.hour, t.minute, tzinfo=tz)
                marks.append(make_mark(label, "EXP", d, 0, legs, K.mark_at(cyc, at), ft))
        pos["days"].append(extremes(d, left, legs, cyc, marks, tz))
    pos["marks"] = marks
    return pos


def extremes(d: date, left: int, legs: list, cycles: list, marks: list, tz) -> dict:
    """L6. Start and end are the day's first and last known marks (expiry day: last at or before 14:30)."""
    mine = [m for m in marks if m["day"] == d and m["L"] is not None and not (left == 0 and m["label"] == "EXP 15:15")]
    out = {"day": d, "left": left, "start": None, "end": None, "best": None, "worst": None, "n": 0}
    if len(mine) < 2:
        return out
    a, b = mine[0], mine[-1]
    best = worst = None
    n = 0
    for c in cycles:
        if not a["ts"] <= c["cycle_ts"] <= b["ts"]:
            continue
        q = H.leg_quotes(legs, c["run"])
        if q is None:
            continue
        n += 1
        Lq = H.close_cost(q)
        if best is None or Lq < best[0]:
            best = (Lq, c["cycle_ts"])
        if worst is None or Lq > worst[0]:
            worst = (Lq, c["cycle_ts"])
    out.update(start=a["L"], end=b["L"], start_label=a["label"], end_label=b["label"], n=n,
               best=best[0] if best else None, best_ts=best[1] if best else None,
               worst=worst[0] if worst else None, worst_ts=worst[1] if worst else None)
    return out


# ------------------------------------------------------------------ money
def cumulative(pos: dict, m: dict) -> Optional[Decimal]:
    return None if m["L"] is None else pos["credit"] - m["L"]


def leg_pnl(pos: dict, m: dict) -> Optional[dict]:
    """The two legs apart. They add to the cumulative figure exactly."""
    if m["L"] is None:
        return None
    return {"short": pos["entry_short_bid"] - m["short_ask"], "long": m["long_bid"] - pos["entry_long_ask"]}


def net_if_closed(pos: dict, m: dict, slip) -> Optional[Decimal]:
    """Rupees after slippage and charges if the position were closed at this mark. Costs once in, once out."""
    if m["L"] is None:
        return None
    return K.campaign_rupees(pos["legs"], pos["q_open"], m["q"], pos["lot"], pos["rates"], pos["exchange"], slip)


def segment_type(a: dict, b: dict) -> str:
    if a["kind"] == "ENTRY":
        return "ENTRY-DAY"
    if a["kind"] == "EOD" and b["kind"] == "OPEN":
        return "OVERNIGHT"
    if a["kind"] == "OPEN" and b["kind"] == "EOD":
        return "SESSION"
    if a["kind"] == "OPEN" and b["label"] == "EXP 10:00":
        return "EXP open-10:00"
    return f"EXP {a['label'][4:]}-{b['label'][4:]}"


def attribute(legs: list, a: dict, b: dict) -> Optional[dict]:
    """L4. Seller's gain over a segment split into spot, time, volatility and other. None when a volatility is missing."""
    if any(v is None for v in a.get("vols") or [None]) or any(v is None for v in b.get("vols") or [None]):
        return None
    if a["F"] is None or b["F"] is None or not a["T"] or not b["T"] or b["T"] <= 0:
        return None
    m0 = K.model_liability(legs, a["vols"], a["F"], a["T"])
    m1 = K.model_liability(legs, a["vols"], b["F"], a["T"])
    m2 = K.model_liability(legs, a["vols"], b["F"], b["T"])
    m3 = K.model_liability(legs, b["vols"], b["F"], b["T"])
    gain = float(a["L"] - b["L"])
    spot, tm, vol = m0 - m1, m1 - m2, m2 - m3
    return {"spot": spot, "time": tm, "vol": vol, "other": gain - (spot + tm + vol)}


def segments(pos: dict) -> list:
    """L2. One row per pair of consecutive marks; gain is None when either end is UNKNOWN."""
    out = []
    for a, b in zip(pos["marks"], pos["marks"][1:]):
        row = {"type": segment_type(a, b), "from": a["label"], "to": b["label"], "left": a["left"], "day": b["day"],
               "gain": None, "attr": None}
        if a["L"] is not None and b["L"] is not None:
            row["gain"] = a["L"] - b["L"]
            row["attr"] = attribute(pos["legs"], a, b)
        out.append(row)
    return out


def entry_spread(pos: dict) -> Decimal:
    """L3: credit minus the cost to close at the entry cycle. Never positive."""
    return pos["credit"] - pos["marks"][0]["L"]


def by_label(pos: dict, label: str) -> Optional[dict]:
    return next((m for m in pos["marks"] if m["label"] == label), None)


def reconcile(pos: dict, upto: str = PLANNED) -> Optional[dict]:
    """ENTRY SPREAD plus every segment up to the mark must equal credit minus cost to close there. None: a gap."""
    end = by_label(pos, upto)
    if end is None or end["L"] is None:
        return None
    total = entry_spread(pos)
    for s in segments(pos):
        if s["gain"] is None:
            return None
        total += s["gain"]
        if s["to"] == upto:
            return {"lines": total, "credit_minus_cost": pos["credit"] - end["L"]}
    return None


def peaks(pos: dict, slip) -> dict:
    """The best close-of-day result that was available before expiry day, and what the planned exit delivered."""
    eods = [(net_if_closed(pos, m, slip), m["label"]) for m in pos["marks"] if m["kind"] == "EOD" and m["L"] is not None]
    end = by_label(pos, PLANNED)
    final = net_if_closed(pos, end, slip) if end and end["L"] is not None else None
    best = max(eods, key=lambda x: x[0]) if eods else None
    return {"final": final, "peak_eod": best[0] if best else None, "peak_label": best[1] if best else None,
            "giveback": (best[0] - final) if best and final is not None else None,
            "ever_ahead": any(v > 0 for v, _ in eods) if eods else None}
