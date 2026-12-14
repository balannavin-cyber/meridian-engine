"""Defined-risk position ledger for premium-harvest experiments (X1 and its successors). Pure.

S110_X1. Standard library only; no clock, no environment, no network. A position is a fixed list of legs of
one expiry, held over one or more sessions. Every decision at cycle T is made from cycle T alone plus the
position's own history, so results for cycles 1..n cannot depend on a later cycle (asserted by the prefix
cell of the tests, rule 0a).

Prices are executable sides, never the mid:
  open : sell the short at its bid, buy the long at its ask         -> `credit` (points received, per unit)
  close: buy the short back at its ask, sell the long at its bid    -> `cost`   (points paid, per unit)
A decision is taken on the quoted cost (what could be seen); the result is booked `slip` worse on every leg
each way (what a cautious fill would be). Points are premium points per unit of the index; rupees are
points x lot size and are computed by the caller, which knows the lot for the expiry.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from merdian_compute.situations.premium import D, usable_quote

LEDGER_RULE = "HL-1"
ZERO = Decimal(0)


def pick_put_spread(listed: list, spot, short_below, width_frac, strict: bool) -> Optional[dict]:
    """A put credit spread from the strikes listed in ONE run.

    short: the highest listed strike below `short_below` (strictly below when `strict`, else at or below).
    long : the listed strike nearest to short - width_frac x spot, and below the short (tie: the lower strike).
    Returns None when either leg cannot be chosen.
    """
    ks = sorted({D(k) for k in listed})
    lim = D(short_below)
    shorts = [k for k in ks if (k < lim if strict else k <= lim)]
    if not shorts:
        return None
    short = shorts[-1]
    target = short - D(width_frac) * D(spot)
    longs = [k for k in ks if k < short]
    if not longs:
        return None
    long_ = min(longs, key=lambda k: (abs(k - target), k))
    return {"short": short, "long": long_, "width": short - long_}


def spread_legs(expiry: str, pick: dict, lots: int = 1) -> list:
    return [{"expiry": expiry, "strike": pick["short"], "opt_type": "PE", "side": "SHORT", "lots": lots},
            {"expiry": expiry, "strike": pick["long"], "opt_type": "PE", "side": "LONG", "lots": lots}]


def leg_quotes(legs: list, run: Optional[dict]) -> Optional[list]:
    """[(leg, bid, ask)] from one run, or None if the run is missing or any leg has no usable quote."""
    if run is None:
        return None
    out = []
    for leg in legs:
        row = run["rows"].get((D(leg["strike"]), leg["opt_type"])) if leg["expiry"] == run["expiry"] else None
        if row is None or not usable_quote(row.get("bid"), row.get("ask"))[0]:
            return None
        out.append((leg, D(row["bid"]), D(row["ask"])))
    return out


def open_credit(q: list, slip=ZERO) -> Decimal:
    s = D(slip)
    return sum((b - s) * leg["lots"] if leg["side"] == "SHORT" else -(a + s) * leg["lots"] for leg, b, a in q)


def close_cost(q: list, slip=ZERO) -> Decimal:
    s = D(slip)
    return sum((a + s) * leg["lots"] if leg["side"] == "SHORT" else -(b - s) * leg["lots"] for leg, b, a in q)


def simulate(legs: list, cycles: list, policy: dict, slip=ZERO) -> dict:
    """Open, manage and close one position over time-ordered cycles.

    cycles: [{"cycle_ts", "run": None | run}]  (any number of sessions)
    policy: {"entry_from", "entry_until", "harvest_at": None | fraction of credit, "risk_at": multiple of credit,
             "exit_at", "last_exit"}   (all times are datetimes; exit_at is the planned close on expiry day)
    Order of tests on a cycle with usable quotes, once open: risk exit, harvest, signal exit, planned exit.

    Signal exit (X3): a cycle may carry "exit_signal": True, set by the caller from information known at that
    cycle. With policy["signal_exit"] true, the position is closed at the NEXT cycle that has usable quotes,
    never on the cycle that raised the signal: a signal is seen, then acted on. Without the policy flag the
    field is ignored, so one list of cycles serves both arms of a comparison.

    Gated harvest (PA-1b): with policy["harvest_gate"] true, a harvest is taken only on a cycle that carries
    "harvest_ok": True, set by the caller from information known at that cycle. Without the policy flag the
    field is ignored.
    """
    out = {"rule": LEDGER_RULE, "status": "NO_ENTRY", "entry_ts": None, "exit_ts": None, "exit_reason": None,
           "credit_quoted": None, "credit": None, "cost_quoted": None, "cost": None, "pnl": None,
           "worst_cost": None, "worst_ts": None, "best_cost": None, "best_ts": None,
           "entry_quotes": None, "exit_quotes": None,
           "signal_ts": None,
           "cycles_held": 0, "cycles_no_run": 0, "cycles_no_quote": 0, "exit_delayed_cycles": 0}
    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        t: datetime = c["cycle_ts"]
        q = leg_quotes(legs, c.get("run"))
        if out["status"] == "NO_ENTRY":
            if t < policy["entry_from"] or t > policy["entry_until"] or q is None:
                continue
            out.update({"status": "OPEN", "entry_ts": t, "credit_quoted": open_credit(q), "credit": open_credit(q, slip),
                        "entry_quotes": q})
            if out["credit_quoted"] <= 0:
                out.update({"status": "NO_ENTRY_NO_CREDIT", "entry_ts": None})
                return out
            continue
        if out["status"] != "OPEN":
            break
        if t > policy["last_exit"]:
            out.update({"status": "NOT_CLOSABLE", "exit_reason": "NOT_CLOSABLE"})
            return out
        out["cycles_held"] += 1
        due = t >= policy["exit_at"]
        armed = policy.get("signal_exit") and out["signal_ts"] is not None      # raised on an EARLIER cycle
        if policy.get("signal_exit") and out["signal_ts"] is None and c.get("exit_signal"):
            out["signal_ts"] = t
        if q is None:
            out["cycles_no_run" if c.get("run") is None else "cycles_no_quote"] += 1
            out["exit_delayed_cycles"] += 1 if due else 0
            continue
        cost = close_cost(q)
        if out["worst_cost"] is None or cost > out["worst_cost"]:
            out["worst_cost"], out["worst_ts"] = cost, t
        if out["best_cost"] is None or cost < out["best_cost"]:
            out["best_cost"], out["best_ts"] = cost, t
        credit = out["credit_quoted"]
        gate_open = not policy.get("harvest_gate") or bool(c.get("harvest_ok"))     # PA-1b: harvest only when the caller allows it
        if cost >= D(policy["risk_at"]) * credit:
            reason = "RISK_EXIT"
        elif policy.get("harvest_at") is not None and gate_open and cost <= D(policy["harvest_at"]) * credit:
            reason = "HARVEST"
        elif armed:
            reason = "SIGNAL_EXIT"
        elif due:
            reason = "PLANNED_EXIT"
        else:
            continue
        booked = close_cost(q, slip)
        out.update({"status": "CLOSED", "exit_ts": t, "exit_reason": reason, "cost_quoted": cost, "cost": booked,
                    "pnl": out["credit"] - booked, "exit_quotes": q})
        return out
    if out["status"] == "OPEN":
        out.update({"status": "NOT_CLOSABLE", "exit_reason": "NOT_CLOSABLE"})
    return out


def max_loss(pick: dict, credit: Decimal, lots: int = 1) -> Decimal:
    """Worst case of a credit spread at expiry, in points: strike width less the credit received."""
    return pick["width"] * lots - credit


def charges(orders: list, rates: dict, lot_size: int, exchange: str) -> dict:
    """Rupee charges for a list of leg orders [{"side": "BUY"|"SELL", "price": points, "lots": n}].

    rates: {(item, exchange or "ALL"): rate} from the versioned table, already chosen for the date. Nothing is
    hard-coded here. GST is charged on brokerage, SEBI, exchange and IPFT charges. Not rounded.
    """
    def rate(item):
        r = rates.get((item, exchange), rates.get((item, "ALL")))
        return D(r) if r is not None else ZERO
    out = {k: ZERO for k in ("brokerage", "stt", "exchange", "sebi", "stamp", "ipft", "gst")}
    for o in orders:
        value = D(o["price"]) * o["lots"] * lot_size
        out["brokerage"] += rate("BROKERAGE_PER_ORDER")
        out["exchange"] += value * rate("EXCHANGE_TXN")
        out["sebi"] += value * rate("SEBI")
        out["ipft"] += value * rate("IPFT")
        if o["side"] == "SELL":
            out["stt"] += value * rate("STT_SELL")
        else:
            out["stamp"] += value * rate("STAMP_BUY")
    out["gst"] = (out["brokerage"] + out["exchange"] + out["sebi"] + out["ipft"]) * rate("GST")
    out["total"] = sum(out.values())
    return out


def position_orders(legs: list, q_open: list, q_close: Optional[list], slip=ZERO) -> list:
    """The leg orders of one position at the booked (slipped) prices, for `charges`."""
    s, orders = D(slip), []
    for leg, b, a in q_open:
        orders.append({"side": "SELL", "price": b - s, "lots": leg["lots"]} if leg["side"] == "SHORT"
                      else {"side": "BUY", "price": a + s, "lots": leg["lots"]})
    for leg, b, a in (q_close or []):
        orders.append({"side": "BUY", "price": a + s, "lots": leg["lots"]} if leg["side"] == "SHORT"
                      else {"side": "SELL", "price": b - s, "lots": leg["lots"]})
    return orders
