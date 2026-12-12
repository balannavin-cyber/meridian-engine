"""SC-3 Fixed-Instrument Premium Evolution v1: the pure state machine.

S110_BUILD1_STAGE1. Standard library only; no clock, no environment, no network. The caller supplies every
time as a timezone-aware datetime and every price as it was read; this module never parses a string time
and never reads "now".

One function, `step`, folds one 5-minute cycle into the state of one situation and returns exactly one row.
It sees only the cycle it is given, so the rows for cycles 1..n cannot depend on any later cycle (the
temporal-causality rule of the frozen text; asserted by the prefix cell of the test suite).

Entry timestamp expression (rule 0a): a row for cycle T is built from `cycle["run"]`, the chain run of
cycle T, and from state made of rows with cycle_ts < T. Nothing else is read.

Readings of the frozen text made explicit here (each is one function, so a different ruling is one edit):
  I-1  "The last emitted record that holds a valid price on every leg" is the last EVENT row (DETECTED,
       DEVELOPING, CHANGED, AFTER_GAP). A cycle with a valid price and no resolvable change is stored as
       a MARK row (the "facts stored per cycle") and is not an emission; it never becomes the reference.
       See `_is_reference_kind`.
  I-2  A situation is one instrument in one session. A new session opens a new situation with its own
       price anchor.
  I-3  All legs of an instrument share one expiry, because each expiry is one chain run in this system and
       the contract prices every leg from the same run. `validate_instrument` refuses anything else.
  I-4  For a multi-leg instrument the net mid is the sum over legs of sign x lots x mid (LONG +1, SHORT -1)
       and the spread is the sum over legs of lots x (ask - bid).
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from merdian_compute.situations import readout

CONTRACT = "SC-3 v1"
USABLE_QUOTE_RULE = "UQ-1"            # bid > 0; ask >= bid; spread <= 0.20 or <= 5 % of mid
MOVEMENT_RULE = "MV-1"                # |net mid - reference net mid| > max(reference spread, spread now)
SPREAD_ABS_MAX = Decimal("0.20")      # 4 ticks of 0.05
SPREAD_REL_MAX = Decimal("0.05")      # 5 % of mid

EVENT_KINDS = ("DETECTED", "DEVELOPING", "CHANGED", "AFTER_GAP")
SIDE_SIGN = {"LONG": Decimal(1), "SHORT": Decimal(-1)}


def D(x) -> Optional[Decimal]:
    """Exact decimal of a stored figure. Floats go through their shortest repr, so 100.2 is 100.2."""
    if x is None:
        return None
    return x if isinstance(x, Decimal) else Decimal(str(x))


def usable_quote(bid, ask) -> tuple[bool, str]:
    """The frozen usable-quote rule. Reasons are tested in this order and are mutually exclusive."""
    b, a = D(bid), D(ask)
    if b is None or b <= 0:
        return False, "NO_BID"
    if a is None:
        return False, "NO_ASK"
    if a < b:
        return False, "CROSSED"
    spread, mid = a - b, (a + b) / 2
    if not (spread <= SPREAD_ABS_MAX or spread <= SPREAD_REL_MAX * mid):
        return False, "SPREAD_TOO_WIDE"
    return True, "OK"


def validate_instrument(inst: dict) -> list[str]:
    bad = []
    legs = inst.get("legs") or []
    if not legs:
        bad.append("no legs")
    if len({leg.get("expiry") for leg in legs}) > 1:
        bad.append("legs of more than one expiry: not supported in SC-3 v1 (one chain run per expiry)")
    seen = set()
    for leg in legs:
        if leg.get("side") not in SIDE_SIGN:
            bad.append(f"side {leg.get('side')!r}")
        if leg.get("opt_type") not in ("CE", "PE"):
            bad.append(f"option type {leg.get('opt_type')!r}")
        if not isinstance(leg.get("lots"), int) or leg["lots"] <= 0:
            bad.append(f"lots {leg.get('lots')!r}")
        key = (leg.get("expiry"), D(leg.get("strike")), leg.get("opt_type"))
        if key in seen:
            bad.append(f"leg repeated: {key}")
        seen.add(key)
    return bad


def assemble_mark(inst: dict, run: Optional[dict]) -> dict:
    """Price every leg from ONE run. Any leg without a usable quote means the instrument has no price."""
    if run is None:
        return {"priced": False, "reason": "RUN_MISSING", "legs": []}
    legs, ok = [], True
    for leg in inst["legs"]:
        row = None
        if leg["expiry"] == run["expiry"]:           # a row of another run is never used (same-run rule)
            row = run["rows"].get((D(leg["strike"]), leg["opt_type"]))
        if row is None:
            legs.append({**leg, "usable": False, "why": "LEG_ROW_MISSING", "bid": None, "ask": None})
            ok = False
            continue
        good, why = usable_quote(row.get("bid"), row.get("ask"))
        legs.append({**leg, "usable": good, "why": why, "bid": D(row.get("bid")), "ask": D(row.get("ask")),
                     "mid": (D(row["bid"]) + D(row["ask"])) / 2 if good else None,
                     "ltp": D(row.get("ltp")), "oi": row.get("oi"), "iv": D(row.get("iv"))})
        ok = ok and good
    out = {"priced": ok, "reason": "OK" if ok else "QUOTE_UNUSABLE", "legs": legs,
           "run_id": run["run_id"], "run_ts": run["run_ts"], "run_written_at": run.get("written_at"),
           "spot": D(run.get("spot"))}
    if ok:
        out["net_mid"] = sum(SIDE_SIGN[x["side"]] * x["lots"] * x["mid"] for x in legs)
        out["spread"] = sum(x["lots"] * (x["ask"] - x["bid"]) for x in legs)
    return out


def new_state(inst: dict, session_day) -> dict:
    return {"situation_id": f"{inst['instrument_id']}:{session_day.isoformat()}", "phase": "PENDING", "seq": 0,
            "last_cycle_ts": None, "anchor": None, "ref": None, "direction": None, "gap": [],
            "pending_no_price": 0, "last_event_seq": None, "resumed": False}


def _is_reference_kind(kind: str) -> bool:
    return kind in EVENT_KINDS                       # reading I-1


def _row(state, inst, cycle, kind, facts, gap=(), after_gap=False) -> dict:
    state["seq"] += 1
    row = {"contract": CONTRACT, "situation_id": state["situation_id"], "instrument_id": inst["instrument_id"],
           "seq": state["seq"], "prev_seq": state["seq"] - 1 or None, "kind": kind, "cycle_ts": cycle["cycle_ts"],
           "reference_seq": state["ref"]["seq"] if state["ref"] else None, "after_gap": after_gap,
           "gap": [dict(g) for g in gap], "facts": facts,
           "rule_versions": {"usable_quote": USABLE_QUOTE_RULE, "movement": MOVEMENT_RULE,
                             "readout": readout.TEMPLATE_VERSION}}
    row["readout"] = readout.render(row, inst.get("name") or inst["instrument_id"])
    return row


def _price_facts(mark: dict, cycle: dict, stop_ts: datetime) -> dict:
    return {"net_mid": mark["net_mid"], "spread": mark["spread"], "spot": mark["spot"],
            "price_evidence": "INDICATIVE_QUOTE", "execution_status": "HYPOTHETICAL", "costs": "not provided",
            "run_id": mark["run_id"], "run_ts": mark["run_ts"], "run_written_at": mark["run_written_at"],
            "minutes_to_stop": int((stop_ts - cycle["cycle_ts"]).total_seconds() // 60),
            "legs": [{k: x.get(k) for k in ("expiry", "strike", "opt_type", "side", "lots", "bid", "ask", "mid",
                                            "ltp", "oi", "iv")} for x in mark["legs"]]}


def step(state: dict, inst: dict, cycle: dict) -> Optional[dict]:
    """Fold one cycle. Returns the one row for this cycle, or None when the cycle writes nothing
    (already processed, before selection, or after the situation resolved). Mutates `state`.

    cycle: {"cycle_ts", "run": None | {...}, "stop_ts", "session_end_ts"}; stop_ts is the contract's stop
    on this day when the instrument's expiry is today, otherwise None.
    """
    t: datetime = cycle["cycle_ts"]
    if state["phase"] == "RESOLVED" or t < inst["selected_at"]:
        return None
    if state["last_cycle_ts"] is not None and t <= state["last_cycle_ts"]:
        return None                                  # idempotence: a cycle is folded once
    state["last_cycle_ts"] = t
    end = cycle["stop_ts"] or cycle["session_end_ts"]

    # Resolution comes first and never by hindsight: stop, session end, withdrawal.
    why = None
    if inst.get("withdrawn_at") is not None and t >= inst["withdrawn_at"]:
        why = "WITHDRAWN"
    elif cycle["stop_ts"] is not None and t >= cycle["stop_ts"]:
        why = "CONTRACT_STOPPED"
    elif t >= cycle["session_end_ts"]:
        why = "SESSION_ENDED"
    if why:
        state["phase"] = "RESOLVED"
        return _row(state, inst, cycle, "RESOLVED", {"reason": why})

    mark = assemble_mark(inst, cycle.get("run"))
    if not mark["priced"]:
        pending = state["anchor"] is None
        state["gap"].append({"cycle_ts": t, "reason": mark["reason"]})
        state["pending_no_price"] += 1 if pending else 0
        state["resumed"] = False
        if not pending:
            state["phase"] = "SUSPENDED"
        return _row(state, inst, cycle, "SUSPENDED_NO_QUOTE",
                    {"reason": mark["reason"], "anchor_pending": pending,
                     "legs": [{"strike": x["strike"], "opt_type": x["opt_type"], "why": x["why"]}
                              for x in mark["legs"] if not x["usable"]]})

    facts = _price_facts(mark, cycle, end)
    if state["anchor"] is None:                      # the price anchor: first usable quote at or after selection
        facts.update({"selected_at": inst["selected_at"],
                      "anchor_later_than_selection": state["pending_no_price"] > 0,
                      "cycles_without_price_before_anchor": state["pending_no_price"]})
        row = _row(state, inst, cycle, "DETECTED", facts)
        state.update({"phase": "ACTIVE", "gap": [], "direction": None,
                      "anchor": {"seq": row["seq"], "cycle_ts": t, "net_mid": mark["net_mid"], "spot": mark["spot"]},
                      "ref": {"seq": row["seq"], "cycle_ts": t, "net_mid": mark["net_mid"], "spread": mark["spread"]}})
        return row

    ref, gap = state["ref"], list(state["gap"])
    move = mark["net_mid"] - ref["net_mid"]
    threshold = max(ref["spread"], mark["spread"])   # the wider of the two spreads
    counts = abs(move) > threshold
    facts.update({"reference_net_mid": ref["net_mid"], "reference_cycle_ts": ref["cycle_ts"], "move": move,
                  "threshold": threshold,
                  "anchor": {"cycle_ts": state["anchor"]["cycle_ts"], "net_mid": state["anchor"]["net_mid"]},
                  "change_since_anchor": {"net_mid": mark["net_mid"] - state["anchor"]["net_mid"],
                                          "spot": (mark["spot"] - state["anchor"]["spot"])
                                          if mark["spot"] is not None and state["anchor"]["spot"] is not None else None}})
    first_after_suspension = state["phase"] == "SUSPENDED"
    state["phase"] = "ACTIVE"
    if not counts:
        return _row(state, inst, cycle, "MARK", facts, gap=gap, after_gap=bool(gap) and first_after_suspension)

    direction = "UP" if move > 0 else "DOWN"
    facts["direction"] = direction
    if gap:
        kind = "AFTER_GAP"                           # never extends a run of Developing
    elif state["direction"] is None or direction == state["direction"]:
        kind = "DEVELOPING"
    else:
        kind = "CHANGED"
    row = _row(state, inst, cycle, kind, facts, gap=gap, after_gap=bool(gap))
    assert _is_reference_kind(kind)
    state.update({"direction": direction, "gap": [],
                  "ref": {"seq": row["seq"], "cycle_ts": t, "net_mid": mark["net_mid"], "spread": mark["spread"]}})
    return row


def run_session(inst: dict, session_day, cycles: list) -> list:
    """Fold a list of cycles in time order. The replay and the tests use this; live emission calls `step`."""
    state, rows = new_state(inst, session_day), []
    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        r = step(state, inst, c)
        if r is not None:
            rows.append(r)
    return rows


def to_stored(x):
    """A row as it is stored and compared: decimals as exact strings, times as ISO strings. Nothing is rounded."""
    if isinstance(x, Decimal):
        return str(x)
    if isinstance(x, datetime):
        return x.isoformat()
    if isinstance(x, dict):
        return {k: to_stored(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [to_stored(v) for v in x]
    return x


def _dt(x) -> datetime:
    return x if isinstance(x, datetime) else datetime.fromisoformat(x)


def state_from_rows(inst: dict, session_day, stored_rows: list) -> dict:
    """The state `step` would hold after writing `stored_rows` (rows of ONE situation, in stored form).

    The live emitter is a new process every cycle, so it resumes from the stored rows and never from memory.
    Resuming must be invisible: for every n, step(state_from_rows(rows[:n]), cycle n+1) equals row n+1 of an
    unbroken fold (asserted by cell C18). Only rows are read; no chain data, no clock.
    """
    state = new_state(inst, session_day)
    rows = sorted(stored_rows, key=lambda r: r["seq"])
    if not rows:
        return state
    if [r["seq"] for r in rows] != list(range(1, len(rows) + 1)) or any(r["situation_id"] != state["situation_id"] for r in rows):
        raise ValueError("stored rows are not one unbroken situation")
    last = rows[-1]
    state["seq"], state["last_cycle_ts"] = last["seq"], _dt(last["cycle_ts"])
    suspended = [r for r in rows if r["kind"] == "SUSPENDED_NO_QUOTE"]
    state["pending_no_price"] = sum(1 for r in suspended if r["facts"]["anchor_pending"])
    events = [r for r in rows if _is_reference_kind(r["kind"])]
    if events:
        a, e = events[0], events[-1]
        state["anchor"] = {"seq": a["seq"], "cycle_ts": _dt(a["cycle_ts"]), "net_mid": D(a["facts"]["net_mid"]),
                           "spot": D(a["facts"]["spot"])}
        state["ref"] = {"seq": e["seq"], "cycle_ts": _dt(e["cycle_ts"]), "net_mid": D(e["facts"]["net_mid"]),
                        "spread": D(e["facts"]["spread"])}
        state["direction"] = e["facts"].get("direction")
    after = events[-1]["seq"] if events else 0
    state["gap"] = [{"cycle_ts": _dt(r["cycle_ts"]), "reason": r["facts"]["reason"]} for r in suspended if r["seq"] > after]
    if last["kind"] == "RESOLVED":
        state["phase"] = "RESOLVED"
    elif not events:
        state["phase"] = "PENDING"
    else:
        state["phase"] = "SUSPENDED" if last["kind"] == "SUSPENDED_NO_QUOTE" else "ACTIVE"
    return state


def coverage_disclosure(symbol: str, expiry_rank: int, max_leg_distance: Decimal, cells: list) -> Optional[dict]:
    """The disclosure at selection (a description made after measurement; it never blocks).

    cells: rows of the versioned coverage table, each {"symbol","expiry_rank","cell","period","denominator",
    "numerator","share","unit"}. A cell that was not measured has no row; the disclosure then says so and
    gives no figure. Figures from a neighbouring cell are never offered.
    """
    far = max_leg_distance > (Decimal("0.03") if symbol == "SENSEX" else Decimal("0.05"))
    if not (far or expiry_rank >= 3 or (symbol == "SENSEX" and expiry_rank == 2)):
        return None
    measured = [c for c in cells if c["symbol"] == symbol and c["expiry_rank"] == expiry_rank] if expiry_rank <= 2 else []
    out = {"shown": True, "reasons": [w for w, on in (("leg far from spot", far),
                                                      ("SENSEX second expiry", symbol == "SENSEX" and expiry_rank == 2),
                                                      ("expiry later than the second", expiry_rank >= 3)) if on],
           "stop_note": "Figures were measured under the 15:40 stop."}
    if not measured:
        out.update({"measured": False, "text": "coverage unmeasured"})
    else:
        out.update({"measured": True, "cells": [dict(c) for c in measured]})
    return out
