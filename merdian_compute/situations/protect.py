"""Warning signs, trigger and hedge overlay for a short put spread (PA-1b). Pure.

S110_PA1B. Standard library only; no clock, no environment, no network. Registered in
claude/meridian_trade_experiment_register (2026-12-14, addendum 4) BEFORE any timeline was read; accepted by the
operator 2026-12-14 08:34 IST.

Four warning signs, each from the cycle's own run and the PREVIOUS session only (rule 0a: nothing later than the
cycle is an input; the tests assert the prefix property):
  W1  spot at or below the wall strike the position was entered against
  W2  put OI at that same strike lower than at the same grid time one session earlier
  W3  V2 net gamma negative with R = |net| / sum |strike net| >= 0.05   (Strategy Architecture v1.4, A1.2)
  W4  put OI up AND put IV up against the previous session's last cycle: OI summed over the put strikes below
      the current spot that are listed in both runs; IV = own implied volatility of the strike nearest 2 % below
      the current forward, at that same strike in both runs
A sign that cannot be evaluated is False and is counted in `unknown`; it never raises the count.

Trigger(k): the count is at least k on two consecutive cycles that have a run; the SECOND of them carries the
signal. The ledger then acts at the next cycle (merdian_compute.situations.harvest, signal exit).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Optional

from merdian_compute.situations import ladder as L
from merdian_compute.situations.premium import D

RULE = "PROTECT-1"
NEAR_ZERO_R = 0.05
IV_STRIKE_BELOW_FORWARD = Decimal("0.98")
SIGNS = ("W1", "W2", "W3", "W4")


def _oi(run: Optional[dict], strike, typ="PE"):
    if run is None:
        return None
    row = run["rows"].get((D(strike), typ))
    return None if row is None or row.get("oi") is None else D(row["oi"])


def w1(run: dict, wall) -> Optional[bool]:
    return None if wall is None else D(run["spot"]) <= D(wall)


def w2(run: dict, prev_same: Optional[dict], wall) -> Optional[bool]:
    if wall is None:
        return None
    now, before = _oi(run, wall), _oi(prev_same, wall)
    return None if now is None or before is None else now < before


def w3(v2: Optional[dict]) -> Optional[bool]:
    """v2: {'net': sum of strike net, 'absnet': sum of |strike net|} of the run, or None."""
    if v2 is None or v2.get("net") is None or not v2.get("absnet"):
        return None
    net, absnet = float(v2["net"]), float(v2["absnet"])
    if abs(net) / absnet < NEAR_ZERO_R:
        return None                                   # near zero: the sign is not read
    return net < 0


def iv_at(run: dict, strike, stop_ts) -> Optional[float]:
    f = L.forward(run["rows"], run["spot"])
    if f is None:
        return None
    d = L.own_delta(run["rows"].get((D(strike), "PE")), f["forward"], D(strike), L.years_to(run["run_ts"], stop_ts))
    return None if d is None else d["iv"]


def w4(run: dict, prev_last: Optional[dict], stop_ts) -> tuple:
    """(sign or None, facts). The basket and the IV strike are fixed from the CURRENT run."""
    facts = {"basket": 0, "oi_now": None, "oi_prev": None, "iv_strike": None, "iv_now": None, "iv_prev": None}
    if prev_last is None:
        return None, facts
    spot = D(run["spot"])
    basket = [k for (k, typ) in run["rows"] if typ == "PE" and k < spot and (k, "PE") in prev_last["rows"]
              and _oi(run, k) is not None and _oi(prev_last, k) is not None]
    f = L.forward(run["rows"], run["spot"])
    if not basket or f is None:
        return None, facts
    puts = sorted(k for (k, typ) in run["rows"] if typ == "PE")
    target = f["forward"] * IV_STRIKE_BELOW_FORWARD
    k2 = min(puts, key=lambda k: (abs(k - target), k))
    facts.update({"basket": len(basket), "oi_now": sum(_oi(run, k) for k in basket), "oi_prev": sum(_oi(prev_last, k) for k in basket),
                  "iv_strike": k2, "iv_now": iv_at(run, k2, stop_ts), "iv_prev": iv_at(prev_last, k2, stop_ts)})
    if facts["iv_now"] is None or facts["iv_prev"] is None:
        return None, facts
    return facts["oi_now"] > facts["oi_prev"] and facts["iv_now"] > facts["iv_prev"], facts


def signs(run: Optional[dict], prev_same: Optional[dict], prev_last: Optional[dict], v2: Optional[dict], wall, stop_ts) -> Optional[dict]:
    """All four signs at one cycle, or None when the cycle has no run."""
    if run is None:
        return None
    s4, facts = w4(run, prev_last, stop_ts)
    s = {"W1": w1(run, wall), "W2": w2(run, prev_same, wall), "W3": w3(v2), "W4": s4}
    return {**s, "count": sum(1 for k in SIGNS if s[k] is True), "unknown": [k for k in SIGNS if s[k] is None], "w4": facts}


def flag_cycles(cycles: list, sign_rows: list, entry_ts, k: int) -> list:
    """Copies of `cycles` with "exit_signal" (trigger k) and "harvest_ok" (any sign on), from the cycle's own signs.

    sign_rows[i] belongs to cycles[i]. Cycles before the entry and cycles with no run carry no flag and do not break
    or extend a run of two: only cycles with a run are counted as consecutive.
    """
    out, prev_hit = [], False
    for c, s in zip(cycles, sign_rows):
        c = dict(c)
        if s is not None and c["cycle_ts"] >= entry_ts:
            hit = s["count"] >= k
            c["exit_signal"] = hit and prev_hit
            c["harvest_ok"] = s["count"] >= 1
            prev_hit = hit
        out.append(c)
    return out


def hedge_overlay(cycles: list, base: dict, long_leg: dict, slip) -> dict:
    """One extra lot of the long put, bought after the trigger and sold when the spread closes.

    cycles: flagged (trigger k). base: the ledger result of the spread these cycles were run under (not changed here).
    Buy at the ask + slip of the first cycle AFTER the first signalled cycle that has a usable quote on the long put and
    lies strictly before the spread's exit; sell at the bid - slip of the long put in the spread's own exit quotes.
    No signal, or no such cycle: no hedge.
    """
    out = {"status": "NO_HEDGE", "signal_ts": None, "buy_ts": None, "buy": None, "sell": None, "pnl": Decimal(0)}
    if base.get("status") != "CLOSED":
        return out
    s = D(slip)
    key = (D(long_leg["strike"]), long_leg["opt_type"])
    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        t = c["cycle_ts"]
        if t <= base["entry_ts"] or t >= base["exit_ts"]:
            continue
        if out["signal_ts"] is None:
            if c.get("exit_signal"):
                out["signal_ts"] = t
            continue
        row = c["run"]["rows"].get(key) if c.get("run") else None
        if L.mid(row) is None:
            continue
        sell = next(b for leg, b, a in base["exit_quotes"] if leg["side"] == "LONG")
        out.update({"status": "HEDGED", "buy_ts": t, "buy": D(row["ask"]) + s, "sell": sell - s})
        out["pnl"] = out["sell"] - out["buy"]
        return out
    return out


def compare(rows: list) -> dict:
    """rows: [{'base': rupees, 'policy': rupees, 'fired': bool}] for closed positions.

    fired_on_winners : the trigger fired on a position the baseline closed in profit (a false alarm by outcome)
    loss_avoided     : sum of (policy - base) over baseline losers
    profit_given_up  : sum of (base - policy) over baseline winners
    """
    win = [r for r in rows if r["base"] > 0]
    lose = [r for r in rows if r["base"] <= 0]
    return {"n": len(rows), "fired": sum(1 for r in rows if r["fired"]),
            "fired_on_winners": sum(1 for r in win if r["fired"]), "fired_on_losers": sum(1 for r in lose if r["fired"]),
            "winners": len(win), "losers": len(lose),
            "loss_avoided": sum((r["policy"] - r["base"] for r in lose), Decimal(0)),
            "profit_given_up": sum((r["base"] - r["policy"] for r in win), Decimal(0)),
            "base_total": sum((r["base"] for r in rows), Decimal(0)), "policy_total": sum((r["policy"] for r in rows), Decimal(0))}
