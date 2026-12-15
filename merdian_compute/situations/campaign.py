"""Campaign ledger: several defined-risk spreads of one expiry, opened and closed at different times. Pure.

S110_CO1. Standard library only; no clock, no environment, no network. Frozen text: CO-1 v1.1 (operator freeze
2026-12-15 06:44 IST), claude/meridian_trade_CO1_call_overlay_experiment_v1.1_FOR_FREEZE_2026-12-15.md. Rule id
OVERLAY-1. Registered before the first run (experiment register, 2026-12-15, addendum 6).

A campaign starts with one put credit spread. When that spread turns against the holder the campaign may, by
policy, hold (P0), close the puts (P1), keep the puts and sell a call credit spread (P2), or close the puts and
sell a call credit spread (P3). The ledger itself holds ANY number of spreads of either side; the policies of
CO-1 are one use of it.

Every decision at cycle T is made from cycle T alone plus the campaign's own history, so the result for cycles
1..n cannot depend on a later cycle (asserted by the prefix cell of the tests, rule 0a).

Order of work on a cycle, once the put spread is open:
  1. the put spread's own tests: risk exit (cost >= put_risk_at x credit) FIRST, then the planned close, then a
     close the policy asked for on an earlier cycle;
  2. the ACTION, if a trigger formed on an earlier cycle and this cycle has a run: taken only if the put spread
     is still open after step 1 (otherwise the campaign was "stopped first");
  3. the call spread's own tests (never on the cycle it was opened): risk exit, harvest, planned close;
  4. trigger counting for a later action.

Trigger: the condition holds on two consecutive cycles that have a run and usable put quotes; a cycle without
them resets the count. The action is at the NEXT cycle that has a run. There is ONE first action per campaign.
Under P2 a second call spread may follow only if the first ended by harvest, the put spread is still open, the
trigger forms again from zero on cycles AFTER that harvest, and the new spread passes the same tests by itself.

Prices are executable sides (merdian_compute.situations.harvest): a decision is taken on the quoted cost, the
result is booked `slip` worse on every leg each way. Call premium collected is not profit: profit exists only
on a closed spread, or as a mark at the quoted cost to close.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Callable, Optional

from merdian_compute.situations import harvest as H
from merdian_compute.situations import ladder as L
from merdian_compute.situations.premium import D

RULE = "OVERLAY-1"
ZERO = Decimal(0)
POLICIES = ("P0", "P1", "P2", "P3")
MAX_CALLS = {"P0": 0, "P1": 0, "P2": 2, "P3": 1}


# ------------------------------------------------------------------ the call spread, from ONE run
def pick_call_spread(rows: dict, spot, F, T: Optional[float], target: float, width_frac) -> Optional[dict]:
    """short: the listed call above the forward whose own absolute delta is nearest `target` (tie: higher strike).
    long : the listed call nearest short + width_frac x spot and above the short (tie: the higher strike)."""
    if F is None or T is None:
        return None
    deltas = L.call_deltas(rows, F, T, F)
    short = L.select_call_by_delta(deltas, target)
    if short is None:
        return None
    longs = sorted(k for (k, typ) in rows if typ == "CE" and k > short)
    if not longs:
        return None
    want = short + D(width_frac) * D(spot)
    long_ = min(longs, key=lambda k: (abs(k - want), -k))
    return {"short": short, "long": long_, "width": long_ - short, "delta": deltas[short]["delta"], "iv": deltas[short]["iv"]}


def call_legs(expiry: str, pick: dict, lots: int = 1) -> list:
    return [{"expiry": expiry, "strike": pick["short"], "opt_type": "CE", "side": "SHORT", "lots": lots},
            {"expiry": expiry, "strike": pick["long"], "opt_type": "CE", "side": "LONG", "lots": lots}]


def call_adequacy(pick: Optional[dict], rows: dict) -> dict:
    """Executable credit and its share of maximum loss. status: OK, NO_PICK, NO_USABLE_QUOTE, NON_POSITIVE_CREDIT."""
    if pick is None:
        return {"status": "NO_PICK", "credit": None, "max_loss": None, "ratio": None}
    s, l = rows.get((pick["short"], "CE")), rows.get((pick["long"], "CE"))
    if L.mid(s) is None or L.mid(l) is None:
        return {"status": "NO_USABLE_QUOTE", "credit": None, "max_loss": None, "ratio": None}
    credit = D(s["bid"]) - D(l["ask"])
    max_loss = pick["width"] - credit
    ratio = credit / max_loss if max_loss > 0 else None
    return {"status": "OK" if credit > 0 else "NON_POSITIVE_CREDIT", "credit": credit, "max_loss": max_loss, "ratio": ratio}


# ------------------------------------------------------------------ contractual risk, from the explicit payoff
def spread_loss_at(spread: dict, S: Decimal) -> Decimal:
    """Points owed at expiry by a short vertical spread if the index settles at S, before its credit."""
    short, long_ = spread["pick"]["short"], spread["pick"]["long"]
    if spread["kind"] == "PUT":
        return max(short - S, ZERO) - max(long_ - S, ZERO)
    return max(S - short, ZERO) - max(S - long_, ZERO)


def contractual_risk(open_spreads: list) -> Decimal:
    """The worst net result at expiry of the OPEN spreads, as a positive loss in points (zero or below: no loss
    is possible). The payoff is piecewise linear with kinks at the leg strikes and flat beyond them, so the
    worst case is at one of those strikes. No condor formula is assumed; crossed strikes are handled."""
    if not open_spreads:
        return ZERO
    points = sorted({k for s in open_spreads for k in (s["pick"]["short"], s["pick"]["long"])})
    credit = sum(s["credit_quoted"] for s in open_spreads)
    return max(sum(spread_loss_at(s, S) for s in open_spreads) for S in points) - credit


# ------------------------------------------------------------------ the campaign
def _new_spread(kind: str, n: int, legs: list, pick: dict, t: datetime, q: list, slip) -> dict:
    return {"kind": kind, "n": n, "legs": legs, "pick": pick, "status": "OPEN", "entry_ts": t,
            "credit_quoted": H.open_credit(q), "credit": H.open_credit(q, slip), "entry_quotes": q,
            "mark": H.close_cost(q), "exit_ts": None, "exit_reason": None, "cost_quoted": None, "cost": None,
            "pnl": None, "exit_quotes": None}


def _close(spread: dict, t: datetime, q: list, reason: str, slip) -> None:
    booked = H.close_cost(q, slip)
    spread.update({"status": "CLOSED", "exit_ts": t, "exit_reason": reason, "cost_quoted": H.close_cost(q), "cost": booked,
                   "pnl": spread["credit"] - booked, "exit_quotes": q})


def simulate_campaign(put_legs: list, put_pick: dict, cycles: list, cfg: dict, policy: str,
                      call_offer: Optional[Callable] = None, slip=ZERO, delta_of: Optional[Callable] = None) -> dict:
    """One campaign over time-ordered cycles [{"cycle_ts", "run": None | run}].

    cfg: entry_from, entry_until, exit_at, last_exit (datetimes), expiry_day (date), put_risk_at, trigger_at,
         trigger ("COST": put cost to close >= trigger_at x credit; "SPOT": spot at or below the short put strike),
         call_harvest_at, call_risk_at, floor (None, or the least credit / max loss a call spread must offer).
    call_offer(run) -> {"pick", "legs", "adequacy"} for a call spread chosen from THAT run alone.
    delta_of(run, legs) -> net delta of the open legs from that run, or None (recorded, never decided on).
    """
    if policy not in POLICIES:
        raise ValueError(f"unknown policy {policy!r}")
    out = {"rule": RULE, "policy": policy, "trigger": cfg["trigger"], "floor": cfg.get("floor"), "status": "NO_ENTRY",
           "spreads": [], "trigger_ts": None, "action_ts": None, "qualified": False, "stopped_first": False,
           "first_call": None, "second_call": None, "crossed": False, "pnl": None,
           "low_value": None, "low_ts": None, "peak_risk": None, "delta_min": None, "delta_max": None, "events": []}
    put = call = None
    count, armed, stage, pending_put_close, rearm_after, n_calls = 0, False, 0, False, None, 0

    def event(t, name, **kw):
        out["events"].append({"ts": t, "event": name, **kw})

    def try_call(t, run, which: str):
        nonlocal call, n_calls
        key = "first_call" if which == "FIRST" else "second_call"
        if t.date() >= cfg["expiry_day"]:
            out[key] = {"status": "REFUSED", "reason": "EXPIRY_DAY"}
        else:
            offer = call_offer(run) if call_offer is not None else None
            a = (offer or {}).get("adequacy") or {"status": "NO_PICK", "ratio": None, "credit": None}
            floor = cfg.get("floor")
            if a["status"] != "OK":
                out[key] = {"status": "REFUSED", "reason": a["status"], "ratio": a.get("ratio")}
            elif floor is not None and (a["ratio"] is None or a["ratio"] < D(floor)):
                out[key] = {"status": "REFUSED", "reason": "BELOW_FLOOR", "ratio": a["ratio"]}
            else:
                q = H.leg_quotes(offer["legs"], run)
                n_calls += 1
                call = _new_spread("CALL", n_calls, offer["legs"], offer["pick"], t, q, slip)
                out["spreads"].append(call)
                crossed = put is not None and put["status"] == "OPEN" and offer["pick"]["short"] <= put["pick"]["short"]
                out["crossed"] = out["crossed"] or crossed
                out[key] = {"status": "TAKEN", "ratio": a["ratio"], "credit": a["credit"], "short": offer["pick"]["short"],
                            "long": offer["pick"]["long"], "delta": offer["pick"].get("delta"), "crossed": crossed}
        event(t, "CALL_" + out[key]["status"], which=which, **{k: v for k, v in out[key].items() if k != "status"})

    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        t, run = c["cycle_ts"], c.get("run")
        if put is None:
            q = H.leg_quotes(put_legs, run)
            if t < cfg["entry_from"] or t > cfg["entry_until"] or q is None:
                continue
            if H.open_credit(q) <= 0:
                out["status"] = "NO_ENTRY_NO_CREDIT"
                return out
            put = _new_spread("PUT", 1, put_legs, put_pick, t, q, slip)
            out["spreads"].append(put)
            out["status"] = "OPEN"
            event(t, "PUT_OPEN", credit=put["credit_quoted"])
        else:
            if put["status"] != "OPEN" and (call is None or call["status"] != "OPEN"):
                break                                             # nothing open and nothing more can be opened
            if t > cfg["last_exit"]:
                out["status"] = "NOT_CLOSABLE"
                return out
            due = t >= cfg["exit_at"]
            qp = H.leg_quotes(put_legs, run) if put["status"] == "OPEN" else None
            cost_p = None
            # 1. the put spread's own tests; the risk exit comes first
            if qp is not None:
                cost_p = put["mark"] = H.close_cost(qp)
                reason = ("RISK_EXIT" if cost_p >= D(cfg["put_risk_at"]) * put["credit_quoted"] else
                          "PLANNED_EXIT" if due else "POLICY_EXIT" if pending_put_close else None)
                if reason:
                    _close(put, t, qp, reason, slip)
                    event(t, "PUT_CLOSE", reason=reason)
            # 2. the action: a trigger formed on an EARLIER cycle, and this cycle has a run
            if armed and run is not None:
                armed = False
                stage += 1
                if put["status"] == "OPEN":
                    if stage == 1:
                        out["qualified"], out["action_ts"] = True, t
                        event(t, "ACTION", cost_x_credit=(cost_p / put["credit_quoted"]) if cost_p is not None else None)
                        if policy in ("P1", "P3"):
                            if qp is not None:
                                _close(put, t, qp, "POLICY_EXIT", slip)
                                event(t, "PUT_CLOSE", reason="POLICY_EXIT")
                            else:
                                pending_put_close = True
                    if (stage == 1 and policy in ("P2", "P3")) or (stage == 2 and policy == "P2"):
                        try_call(t, run, "FIRST" if stage == 1 else "SECOND")
                elif stage == 1:
                    out["stopped_first"] = True
                    event(t, "STOPPED_FIRST")
            # 3. the call spread's own tests (never on the cycle it was opened)
            if call is not None and call["status"] == "OPEN" and call["entry_ts"] != t:
                qc = H.leg_quotes(call["legs"], run)
                if qc is not None:
                    cost_c = call["mark"] = H.close_cost(qc)
                    reason = ("CALL_RISK_EXIT" if cost_c >= D(cfg["call_risk_at"]) * call["credit_quoted"] else
                              "CALL_HARVEST" if cost_c <= D(cfg["call_harvest_at"]) * call["credit_quoted"] else
                              "PLANNED_EXIT" if due else None)
                    if reason:
                        _close(call, t, qc, reason, slip)
                        event(t, "CALL_CLOSE", reason=reason, n=call["n"])
                        if reason == "CALL_HARVEST" and policy == "P2" and call["n"] == 1 and n_calls < MAX_CALLS[policy]:
                            rearm_after, count = t, 0
            # 4. trigger counting, only while the put spread is open
            counting = (stage == 0) or (stage == 1 and rearm_after is not None and t > rearm_after)
            if put["status"] == "OPEN" and not armed and counting:
                if run is None or qp is None:
                    count = 0
                else:
                    hit = (cost_p >= D(cfg["trigger_at"]) * put["credit_quoted"]) if cfg["trigger"] == "COST" \
                        else (D(run["spot"]) <= put["pick"]["short"])
                    count = count + 1 if hit else 0
                if count >= 2:
                    armed, count = True, 0
                    if stage == 0:
                        out["trigger_ts"] = t
                    event(t, "TRIGGER", n=stage + 1)
        # the campaign's value, risk and delta after this cycle's work
        spreads = out["spreads"]
        value = sum((s["pnl"] if s["status"] == "CLOSED" else s["credit"] - s["mark"]) for s in spreads)
        if out["low_value"] is None or value < out["low_value"]:
            out["low_value"], out["low_ts"] = value, t
        open_now = [s for s in spreads if s["status"] == "OPEN"]
        risk = contractual_risk(open_now)
        if out["peak_risk"] is None or risk > out["peak_risk"]:
            out["peak_risk"] = risk
        delta = delta_of(run, [leg for s in open_now for leg in s["legs"]]) if (delta_of and run is not None and open_now) else None
        if delta is not None:
            out["delta_min"] = delta if out["delta_min"] is None else min(out["delta_min"], delta)
            out["delta_max"] = delta if out["delta_max"] is None else max(out["delta_max"], delta)
        for e in out["events"]:
            if e["ts"] == t and "value" not in e:
                e.update({"value": value, "risk": risk, "net_delta": delta})
    if any(s["status"] == "OPEN" for s in out["spreads"]):
        out["status"] = "NOT_CLOSABLE"
        return out
    if out["spreads"]:
        out["status"] = "CLOSED"
        out["pnl"] = sum(s["pnl"] for s in out["spreads"])
    return out


def campaign_orders(c: dict, slip=ZERO) -> list:
    """Every leg order of a closed campaign at the booked prices, for harvest.charges."""
    orders = []
    for s in c["spreads"]:
        orders += H.position_orders(s["legs"], s["entry_quotes"], s["exit_quotes"], slip)
    return orders


def path_of(s0, em, s1) -> Optional[str]:
    """A: continued down, B: rebound, C: oscillation. From the action cycle (s0, em) to expiry-day 14:30 (s1)."""
    if s0 is None or em is None or s1 is None:
        return None
    half = D(em) / 2
    return "A" if D(s1) <= D(s0) - half else "B" if D(s1) >= D(s0) + half else "C"
