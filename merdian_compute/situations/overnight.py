"""S2b: one position walked forward in time, with one decision at each session's close. Pure; no I/O, no clock.

S110_S2B. The baseline is S2a's provisional arm and nothing in it is changed: the existing stop, tested at every
5-minute checkpoint, and the planned close at the first checkpoint at or after 13:30 on expiry day.

  entry        the first checkpoint from the entry time with usable quotes on both legs: sold leg at its bid,
               bought leg at its ask. C = the credit as quoted.
  stop         at a checkpoint with usable quotes on every leg held, when the position's loss as quoted has
               reached (m - 1) x C. For an unchanged spread this is "price to close >= m x C", the existing rule.
               After a roll or an add the loss counts what those trades cost.
  decision     on each session before expiry day, at the 15:25 checkpoint, if every leg held has a usable quote
               there. `decide(facts)` returns HOLD, CLOSE, ROLL or ADD. No usable quote at 15:25: no decision that
               night (nothing is taken from a later checkpoint, and none is borrowed from an earlier one).
  CLOSE        the whole position closed at that checkpoint
  ROLL         the bought leg sold at its bid, the nearer strike bought at its ask
  ADD          the nearer strike bought at its ask, the bought leg kept
  A roll or an add is made at most once in a position's life, and only when the nearer strike has a usable quote.

Every fill is at that checkpoint's own quotes plus one tick of slippage a leg. Charges are counted on every order.
`facts` holds only what was known at the decision checkpoint (rule 0a); tests/test_s2b.py asserts it.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Callable, Optional

from . import harvest as H
from .premium import D, usable_quote

DECIDE_AT = (15, 25)
ACTIONS = ("HOLD", "CLOSE", "ROLL", "ADD")
NEAR_PCT = 0.5          # the same sort as stage 1 for the "near at earlier closes" count; not a threshold of any rule


def _q(bid, ask) -> Optional[tuple]:
    return (D(bid), D(ask)) if usable_quote(bid, ask)[0] else None


def rows_of(path: list, path2: list) -> list:
    """[{ts, short, long, near, spot}] in time order; a quote is (bid, ask) or None. A row with no run is dropped."""
    near = {datetime.fromisoformat(ts): _q(b, a) for ts, b, a in (path2 or [])}
    out = []
    for ts, has, sb, sa, lb, la, spot in path:
        if not has:
            continue
        t = datetime.fromisoformat(ts)
        out.append({"ts": t, "short": _q(sb, sa), "long": _q(lb, la), "near": near.get(t), "spot": None if spot is None else D(spot)})
    return sorted(out, key=lambda r: r["ts"])


def replay(rows: list, side: str, short_k, entry_from: datetime, entry_until: datetime, exit_at: datetime, last_exit: datetime,
           expiry_day: date, session_days: list, decide: Callable, slip, multiple="2", known: Optional[Callable] = None) -> dict:
    """Walk one position. `known(t)` returns extra facts stored by t (readings, vol, deltas) or {}; it is given
    the decision time and must return nothing recorded later."""
    s, m = D(slip), D(multiple)
    sign = 1 if side == "PUT" else -1
    out = {"status": "NO_ENTRY", "entry_ts": None, "exit_ts": None, "exit_reason": None, "credit_quoted": None, "orders": [],
           "actions": [], "decisions": 0, "points": None}
    held, acted, net, credit = [], False, None, None
    near_before, day_first = 0, {}
    for r in rows:
        t = r["ts"]
        if r["spot"] is not None:
            day_first.setdefault(t.date(), r["spot"])
        if out["status"] == "NO_ENTRY":
            if t < entry_from or t > entry_until or r["short"] is None or r["long"] is None:
                continue
            credit = r["short"][0] - r["long"][1]
            if credit <= 0:
                out["status"] = "NO_ENTRY_NO_CREDIT"
                return out
            out.update(status="OPEN", entry_ts=t, credit_quoted=credit)
            out["orders"] += [{"side": "SELL", "price": r["short"][0] - s, "lots": 1}, {"side": "BUY", "price": r["long"][1] + s, "lots": 1}]
            held, net = ["long"], credit
            continue
        if out["status"] != "OPEN":
            break
        if t > last_exit:
            out.update(status="NOT_CLOSABLE", exit_reason="NOT_CLOSABLE")
            return out
        if r["short"] is None or any(r[k] is None for k in held):
            continue
        cost = r["short"][1] - sum(r[k][0] for k in held)
        loss = cost - net
        reason = None
        if loss >= (m - 1) * credit:
            reason = "RISK_EXIT"
        elif t >= exit_at:
            reason = "PLANNED_EXIT"
        elif t.date() < expiry_day and (t.hour, t.minute) == DECIDE_AT:
            dist = None if r["spot"] is None else float(sign * (r["spot"] - D(short_k)) / r["spot"] * 100)
            first = day_first.get(t.date())
            facts = {"ts": t, "side": side, "left": sum(1 for x in session_days if t.date() < x <= expiry_day),
                     "ratio": float((cost + (credit - net)) / credit), "loss": loss, "credit": credit, "to_earn": cost,
                     "dist_short": dist, "day_move": None if r["spot"] is None or not first else float(-sign * (r["spot"] / first - 1) * 100),
                     "near_before": near_before, "acted": acted, "near_quoted": r["near"] is not None,
                     "near_ask": None if r["near"] is None else r["near"][1], "long_bid": r["long"][0] if r["long"] else None,
                     **(known(t) if known else {})}
            act = decide(facts)
            if act not in ACTIONS:
                raise ValueError(f"decide returned {act!r}")
            out["decisions"] += 1
            if dist is not None and dist < NEAR_PCT:
                near_before += 1
            if act == "CLOSE":
                reason = "NIGHT_CLOSE"
            elif act in ("ROLL", "ADD"):
                if acted or r["near"] is None:
                    out["actions"].append((t, act + " NOT POSSIBLE"))
                else:
                    out["orders"].append({"side": "BUY", "price": r["near"][1] + s, "lots": 1})
                    net -= r["near"][1]
                    if act == "ROLL":
                        out["orders"].append({"side": "SELL", "price": r["long"][0] - s, "lots": 1})
                        net += r["long"][0]
                        held = ["near"]
                    else:
                        held = ["long", "near"]
                    acted = True
                    out["actions"].append((t, act))
        if reason is None:
            continue
        out["orders"].append({"side": "BUY", "price": r["short"][1] + s, "lots": 1})
        out["orders"] += [{"side": "SELL", "price": r[k][0] - s, "lots": 1} for k in held]
        out.update(status="CLOSED", exit_ts=t, exit_reason=reason,
                   points=sum((o["price"] if o["side"] == "SELL" else -o["price"]) for o in out["orders"]))
        if reason == "NIGHT_CLOSE":
            out["actions"].append((t, "CLOSE"))
        return out
    if out["status"] == "OPEN":
        out.update(status="NOT_CLOSABLE", exit_reason="NOT_CLOSABLE")
    return out


def rupees(res: dict, lot: int, rates: dict, exchange: str) -> Optional[Decimal]:
    if res["status"] != "CLOSED":
        return None
    return res["points"] * lot - H.charges(res["orders"], rates, lot, exchange)["total"]
