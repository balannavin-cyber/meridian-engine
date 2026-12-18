"""S1: a loss stop whose size depends on the stage of a position's life. Pure functions; no I/O, no clock.

S110_S1. The convention is the existing one (harvest.simulate, in use since X1) and is restated here because the
operator's brief of 18 Dec 2026 asks for it to be verified, not assumed:

  credit        C = short bid - long ask at the entry cycle, as quoted, before slippage and charges
  close debit   L = short ask - long bid at a 5-minute cycle, as quoted
  trigger       the first cycle with usable quotes on both legs where L >= m x C
  fill          that same cycle's quotes, with slippage; never the threshold itself
  so            "2 x credit" means the price to close is twice the credit: a loss of about 1 x C before costs.
                A loss limit of 25 % (50 %) of the credit is m = 1.25 (1.50).

A cycle with no run or an unusable quote is not a checkpoint: nothing is tested and nothing is filled there. A stop
is therefore a rule about when to close, not a ceiling on the loss: a gap can pass through it, and the overrun is
reported.

staged_stop() repeats simulate()'s order of tests (stop first, then the planned exit) with m allowed to change from
cycle to cycle. With a constant m it must give simulate()'s result exactly; that parity is asserted in
tests/test_s1.py and again at run time on every real position.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Callable, Optional

from . import harvest as H
from .premium import D

NO_STOP = Decimal("1e9")


def early_then(m_early, m_late) -> Callable:
    """S1's stage rule: m_early at every checkpoint on the entry date, m_late from the next session on."""
    def m(t: datetime, entry_ts: datetime) -> Decimal:
        return D(m_early) if t.date() == entry_ts.date() else D(m_late)
    return m


def constant(m_all) -> Callable:
    return lambda t, entry_ts: D(m_all)


def staged_stop(legs: list, cycles: list, entry_from: datetime, entry_until: datetime, exit_at: datetime,
                last_exit: datetime, multiple: Callable, slip) -> dict:
    out = {"status": "NO_ENTRY", "entry_ts": None, "exit_ts": None, "exit_reason": None, "credit_quoted": None,
           "credit": None, "cost_quoted": None, "cost": None, "pnl": None, "entry_quotes": None, "exit_quotes": None,
           "multiple": None, "stage": None}
    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        t = c["cycle_ts"]
        q = H.leg_quotes(legs, c.get("run"))
        if out["status"] == "NO_ENTRY":
            if t < entry_from or t > entry_until or q is None:
                continue
            out.update(status="OPEN", entry_ts=t, credit_quoted=H.open_credit(q), credit=H.open_credit(q, slip), entry_quotes=q)
            if out["credit_quoted"] <= 0:
                out.update(status="NO_ENTRY_NO_CREDIT", entry_ts=None)
                return out
            continue
        if t > last_exit:
            out.update(status="NOT_CLOSABLE", exit_reason="NOT_CLOSABLE")
            return out
        if q is None:
            continue
        cost = H.close_cost(q)
        m = multiple(t, out["entry_ts"])
        if cost >= m * out["credit_quoted"]:
            reason = "RISK_EXIT"
        elif t >= exit_at:
            reason = "PLANNED_EXIT"
        else:
            continue
        booked = H.close_cost(q, slip)
        out.update(status="CLOSED", exit_ts=t, exit_reason=reason, cost_quoted=cost, cost=booked, pnl=out["credit"] - booked,
                   exit_quotes=q, multiple=m if reason == "RISK_EXIT" else None,
                   stage=None if reason != "RISK_EXIT" else ("EARLY" if t.date() == out["entry_ts"].date() else "LATER"))
        return out
    if out["status"] == "OPEN":
        out.update(status="NOT_CLOSABLE", exit_reason="NOT_CLOSABLE")
    return out


# ------------------------------------------------------------------ what a stop looked like
def stop_facts(legs: list, cycles: list, r: dict, lot: int, look: int = 3) -> Optional[dict]:
    """For a RISK_EXIT: the line, what was paid, the overrun, whether it came at the session's first checkpoint,
    whether the cost was back under the line within `look` checkpoints of the same session, and the two legs."""
    if r["exit_reason"] != "RISK_EXIT":
        return None
    line = r["multiple"] * r["credit_quoted"]
    same = [c for c in sorted(cycles, key=lambda c: c["cycle_ts"]) if c["cycle_ts"].date() == r["exit_ts"].date()
            and H.leg_quotes(legs, c.get("run")) is not None and c["cycle_ts"] > r["entry_ts"]]
    after = [H.close_cost(H.leg_quotes(legs, c["run"])) for c in same if c["cycle_ts"] > r["exit_ts"]][:look]
    short_in = next(b for leg, b, a in r["entry_quotes"] if leg["side"] == "SHORT")
    long_in = next(a for leg, b, a in r["entry_quotes"] if leg["side"] == "LONG")
    short_out = next(a for leg, b, a in r["exit_quotes"] if leg["side"] == "SHORT")
    long_out = next(b for leg, b, a in r["exit_quotes"] if leg["side"] == "LONG")
    sold, bought = (short_in - short_out) * lot, (long_out - long_in) * lot
    return {"line": line, "paid": r["cost_quoted"], "overrun": float(r["cost_quoted"] / line - 1),
            "intended_loss": (line - r["credit_quoted"]) * lot, "gross_loss": (r["cost_quoted"] - r["credit_quoted"]) * lot,
            "at_open": bool(same) and same[0]["cycle_ts"] == r["exit_ts"],
            "brief": any(x < line for x in after), "checked_after": len(after),
            "sold_leg": sold, "bought_leg": bought, "cover": float(bought / -sold) if sold < 0 else None}


def drawdown(values: list) -> Decimal:
    """Largest fall from a running peak of the cumulative sum (the peak starts at zero). Never positive."""
    peak = run = worst = Decimal(0)
    for v in values:
        run += v
        peak = max(peak, run)
        worst = min(worst, run - peak)
    return worst


# ------------------------------------------------------------------ a position's quotes, stored and read back
def path_of(legs: list, cycles: list, entry_ts: datetime) -> list:
    """[[time, has_run, short_bid, short_ask, long_bid, long_ask, spot]] from the entry cycle on. Raw values."""
    short = next(leg for leg in legs if leg["side"] == "SHORT")
    long_ = next(leg for leg in legs if leg["side"] == "LONG")
    out = []
    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        if c["cycle_ts"] < entry_ts:
            continue
        run = c.get("run")
        if run is None:
            out.append([c["cycle_ts"].isoformat(), 0, None, None, None, None, None])
            continue
        s = run["rows"].get((D(short["strike"]), short["opt_type"])) or {}
        g = run["rows"].get((D(long_["strike"]), long_["opt_type"])) or {}
        out.append([c["cycle_ts"].isoformat(), 1, s.get("bid"), s.get("ask"), g.get("bid"), g.get("ask"), run.get("spot")])
    return out


def cycles_from(legs: list, path: list) -> list:
    """The inverse of path_of, good for leg_quotes(): one run per row holding only the two legs."""
    short = next(leg for leg in legs if leg["side"] == "SHORT")
    long_ = next(leg for leg in legs if leg["side"] == "LONG")
    out = []
    for ts, has, sb, sa, lb, la, spot in path:
        run = None
        if has:
            run = {"expiry": short["expiry"], "spot": spot,
                   "rows": {(D(short["strike"]), short["opt_type"]): {"bid": sb, "ask": sa},
                            (D(long_["strike"]), long_["opt_type"]): {"bid": lb, "ask": la}}}
        out.append({"cycle_ts": datetime.fromisoformat(ts), "run": run})
    return out
