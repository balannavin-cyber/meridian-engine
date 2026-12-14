#!/usr/bin/env python3
"""Cells and mutants for merdian_compute/situations/harvest.py (S110 X1). Pure: no database, no clock.

    python3 tests/test_situations_harvest.py
"""

from __future__ import annotations

import copy
import sys
import types
from datetime import datetime, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
SRC = (REPO / "merdian_compute" / "situations" / "harvest.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))
EXP = "2026-11-17"


def load(src=SRC):
    m = types.ModuleType("harvest_under_test")
    m.__file__ = str(REPO / "merdian_compute" / "situations" / "harvest.py")
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def at(day, h, m):
    return datetime(2026, 11, day, h, m, tzinfo=IST)


LEGS = [{"expiry": EXP, "strike": Dec(24000), "opt_type": "PE", "side": "SHORT", "lots": 1},
        {"expiry": EXP, "strike": Dec(23750), "opt_type": "PE", "side": "LONG", "lots": 1}]


def cyc(t, short=None, long_=None, run=True, expiry=EXP):
    """One cycle. short / long_ are (bid, ask); None for a leg means that leg's row is absent."""
    if not run:
        return {"cycle_ts": t, "run": None}
    rows = {}
    if short:
        rows[(Dec(24000), "PE")] = {"bid": short[0], "ask": short[1]}
    if long_:
        rows[(Dec(23750), "PE")] = {"bid": long_[0], "ask": long_[1]}
    return {"cycle_ts": t, "run": {"expiry": expiry, "rows": rows}}


def path(costs, day=11, start=(10, 0)):
    """Cycles 5 minutes apart whose quoted close cost is costs[i] (long leg fixed at 20.0 / 20.4; short ask = cost + 20.0)."""
    t0 = at(day, *start)
    return [cyc(t0 + timedelta(minutes=5 * i), (c + 19.5, c + 20.0), (20.0, 20.4)) if c is not None
            else cyc(t0 + timedelta(minutes=5 * i), run=False) for i, c in enumerate(costs)]


POL = {"entry_from": at(11, 10, 0), "entry_until": at(11, 10, 30), "harvest_at": None, "risk_at": 2,
       "exit_at": at(17, 14, 30), "last_exit": at(17, 15, 25)}


def cells(M) -> dict:
    c = {}
    listed = [23500 + 50 * i for i in range(21)]                      # 23500 .. 24500
    # H1 strikes. Wall 24000 (a listed strike), spot 24210: strictly below the wall -> 23950; long target 23950 - 242.1 = 23707.9 -> 23700
    w = M.pick_put_spread(listed, 24210, 24000, Dec("0.01"), strict=True)
    # control, spot 24260: at or below 24017.4 -> 24000; long target 24000 - 242.6 = 23757.4 -> 23750
    k = M.pick_put_spread(listed, 24260, Dec(24260) * Dec("0.99"), Dec("0.01"), strict=False)
    tie = M.pick_put_spread(listed, 22500, 24000, Dec("0.01"), strict=True)      # target 23950 - 225 = 23725: 23700 and 23750 tie -> lower
    c["H1"] = (w == {"short": Dec(23950), "long": Dec(23700), "width": Dec(250)} and k == {"short": Dec(24000), "long": Dec(23750), "width": Dec(250)}
               and tie["long"] == Dec(23700) and M.pick_put_spread(listed, 24210, 24000, Dec("0.01"), strict=False)["short"] == Dec(24000)
               and M.pick_put_spread(listed, 24210, 23500, Dec("0.01"), strict=True) is None
               and M.pick_put_spread([23500], 24210, 24000, Dec("0.01"), strict=True) is None
               and M.pick_put_spread(listed, 24210, 24000, Dec("0.20"), strict=True)["long"] == Dec(23500))
    # H2 sides: short 50.0 / 50.5, long 20.0 / 20.4 -> credit 50.0 - 20.4 = 29.6; cost 50.5 - 20.0 = 30.5; one tick: 29.5 and 30.6
    q = M.leg_quotes(LEGS, cyc(at(11, 10, 0), (50.0, 50.5), (20.0, 20.4))["run"])
    two = [dict(x, lots=2) for x in LEGS]
    q2 = M.leg_quotes(two, cyc(at(11, 10, 0), (50.0, 50.5), (20.0, 20.4))["run"])
    c["H2"] = (M.open_credit(q) == Dec("29.6") and M.close_cost(q) == Dec("30.5") and M.open_credit(q, Dec("0.05")) == Dec("29.5")
               and M.close_cost(q, Dec("0.05")) == Dec("30.6") and M.open_credit(q2) == Dec("59.2") and M.close_cost(q2) == Dec("61.0")
               and M.leg_quotes(LEGS, None) is None and M.leg_quotes(LEGS, cyc(at(11, 10, 0), (50.0, 50.5))["run"]) is None
               and M.leg_quotes(LEGS, cyc(at(11, 10, 0), (0, 50.5), (20.0, 20.4))["run"]) is None
               and M.leg_quotes(LEGS, cyc(at(11, 10, 0), (50.0, 50.5), (20.0, 20.4), expiry="2026-11-24")["run"]) is None)
    # H3 hold: open at the first usable cycle in the window (credit 30.5 - 0.5 - 0.4 = 29.6 from a 30.5 cost path), close at the planned exit
    hold = path([30.5, 28.0, 31.0, 20.0, 12.0]) + path([40.0, 9.0], day=17, start=(14, 25)) + path([7.0], day=17, start=(14, 35))
    r = M.simulate(LEGS, copy.deepcopy(hold), POL)
    c["H3"] = (r["status"] == "CLOSED" and r["entry_ts"] == at(11, 10, 0) and r["credit"] == Dec("29.6") and r["exit_reason"] == "PLANNED_EXIT"
               and r["exit_ts"] == at(17, 14, 30) and r["cost"] == Dec("9.0") and r["pnl"] == Dec("20.6")
               and r["worst_cost"] == Dec("40.0") and r["worst_ts"] == at(17, 14, 25) and r["best_cost"] == Dec("9.0") and r["cycles_held"] == 6)
    # H4 harvest at half the credit: 14.8 or less. 14.85 does not; 14.8 does
    hv = dict(POL, harvest_at=Dec("0.5"))
    a = M.simulate(LEGS, path([30.5, 20.0, 14.85, 14.8, 5.0]), hv)
    c["H4"] = a["exit_reason"] == "HARVEST" and a["exit_ts"] == at(11, 10, 15) and a["pnl"] == Dec("14.8") \
        and M.simulate(LEGS, path([30.5, 20.0, 14.85, 14.8, 5.0]) + path([9.0], day=17, start=(14, 30)), POL)["exit_reason"] == "PLANNED_EXIT"
    # H5 risk exit at twice the credit: 59.2 or more, in hold and in harvest, and it is tested before the harvest
    b = M.simulate(LEGS, path([30.5, 59.15, 59.2, 5.0]), POL)
    b2 = M.simulate(LEGS, path([30.5, 59.15, 59.2, 5.0]), hv)
    c["H5"] = (b["exit_reason"] == "RISK_EXIT" and b["exit_ts"] == at(11, 10, 10) and b["pnl"] == Dec("-29.6") and b2["exit_ts"] == b["exit_ts"]
               and M.simulate(LEGS, path([30.5, 59.15, 5.0]), hv)["exit_reason"] == "HARVEST")
    # H6 no price, no action: a missing run and an unusable leg are counted apart; a due exit waits for the next usable cycle
    gap = path([30.5, None, 20.0]) + [cyc(at(11, 10, 15), (0, 9.0), (20.0, 20.4))] + path([None, 9.0], day=17, start=(14, 30))
    g = M.simulate(LEGS, gap, POL)
    late = M.simulate(LEGS, path([30.5, 20.0]) + path([None, None], day=17, start=(14, 30)) + path([9.0], day=17, start=(15, 30)), POL)
    never = M.simulate(LEGS, path([30.5, 20.0]), POL)
    c["H6"] = (g["exit_ts"] == at(17, 14, 35) and g["cycles_no_run"] == 2 and g["cycles_no_quote"] == 1 and g["exit_delayed_cycles"] == 1
               and g["exit_reason"] == "PLANNED_EXIT" and late["status"] == "NOT_CLOSABLE" and late["pnl"] is None and late["cost"] is None
               and never["status"] == "NOT_CLOSABLE" and never["credit"] == Dec("29.6"))
    # H7 entry only inside the window, at the first usable cycle, and only for a credit
    early = M.simulate(LEGS, path([30.5], start=(9, 55)) + path([None, 28.0]) + path([5.0], day=17, start=(14, 30)), POL)
    toolate = M.simulate(LEGS, path([30.5], start=(10, 35)), POL)
    debit = M.simulate(LEGS, [cyc(at(11, 10, 0), (20.0, 20.4), (20.0, 20.4))], POL)
    c["H7"] = (early["entry_ts"] == at(11, 10, 5) and early["credit"] == Dec("27.1") and toolate["status"] == "NO_ENTRY"
               and debit["status"] == "NO_ENTRY_NO_CREDIT" and debit["pnl"] is None)
    # H8 no hindsight: the result is the same when the cycles after the exit are removed, or replaced by a far better or worse price
    base = path([30.5, 22.0, 16.0, 14.0, 25.0, 3.0])
    full = M.simulate(LEGS, copy.deepcopy(base), hv)
    cut = M.simulate(LEGS, copy.deepcopy(base[:4]), hv)
    better = M.simulate(LEGS, copy.deepcopy(base[:4]) + path([0.5, 0.5], start=(10, 20)), hv)
    worse = M.simulate(LEGS, copy.deepcopy(base[:4]) + path([80.0], start=(10, 20)), hv)
    c["H8"] = full["exit_ts"] == at(11, 10, 15) and full == cut == better == worse
    # H9 slippage changes the booked result, never the decision: 2 legs x 2 sides x 0.05 = 0.2 points less per tick
    s0, s1, s2 = (M.simulate(LEGS, copy.deepcopy(base), hv, Dec(x)) for x in ("0", "0.05", "0.10"))
    near = path([30.5, 14.8])                                         # at the harvest line on quoted prices; 14.9 after one tick
    c["H9"] = ((s0["exit_ts"], s0["exit_reason"]) == (s1["exit_ts"], s1["exit_reason"]) == (s2["exit_ts"], s2["exit_reason"])
               and s0["pnl"] - s1["pnl"] == Dec("0.2") and s0["pnl"] - s2["pnl"] == Dec("0.4") and s1["credit_quoted"] == Dec("29.6")
               and M.simulate(LEGS, near, hv, Dec("0.05"))["exit_reason"] == "HARVEST")
    # H10 charges, by hand: SELL 100.00 and BUY 40.00, lot 65, NSE. Values 6500 and 2600 (9100).
    #     brokerage 40; exchange 9100 x 0.0003553 = 3.23323; SEBI 0.0091; IPFT 0.0455; STT 6500 x 0.0015 = 9.75; stamp 2600 x 0.00003 = 0.078;
    #     GST 0.18 x (40 + 3.23323 + 0.0091 + 0.0455) = 7.7918094; total 60.9076394
    rates = {("BROKERAGE_PER_ORDER", "ALL"): "20", ("STT_SELL", "ALL"): "0.0015", ("EXCHANGE_TXN", "NSE"): "0.0003553",
             ("EXCHANGE_TXN", "BSE"): "0.000325", ("SEBI", "ALL"): "0.000001", ("STAMP_BUY", "ALL"): "0.00003", ("IPFT", "NSE"): "0.000005",
             ("GST", "ALL"): "0.18"}
    orders = [{"side": "SELL", "price": Dec("100.00"), "lots": 1}, {"side": "BUY", "price": Dec("40.00"), "lots": 1}]
    n = M.charges(orders, rates, 65, "NSE")
    bse = M.charges(orders, rates, 20, "BSE")                         # values 2000 and 800 (2800); no IPFT row for BSE
    c["H10"] = (n["total"] == Dec("60.9076394") and n["stt"] == Dec("9.75") and n["stamp"] == Dec("0.078") and n["gst"] == Dec("7.7918094")
                and bse["ipft"] == 0 and bse["exchange"] == Dec("0.91") and bse["stt"] == Dec("3") and M.charges([], rates, 65, "NSE")["total"] == 0)
    po = M.position_orders(LEGS, q, q, Dec("0.05"))
    c["H10"] = c["H10"] and po == [{"side": "SELL", "price": Dec("49.95"), "lots": 1}, {"side": "BUY", "price": Dec("20.45"), "lots": 1},
                                   {"side": "BUY", "price": Dec("50.55"), "lots": 1}, {"side": "SELL", "price": Dec("19.95"), "lots": 1}]
    # H11 worst case of the spread: width less credit
    c["H11"] = M.max_loss({"width": Dec(250)}, Dec("29.6")) == Dec("220.4") and M.max_loss({"width": Dec(250)}, Dec("59.2"), 2) == Dec("440.8")
    # H12 signal exit (X3): seen on one cycle, acted on at the NEXT cycle with usable quotes; never on its own cycle; the risk exit
    #     still comes first; without the policy flag the signal is ignored
    def flagged(costs, at_index, **kw):
        cy = path(costs, **kw)
        cy[at_index]["exit_signal"] = True
        return cy
    sg = dict(POL, signal_exit=True)
    n1 = M.simulate(LEGS, flagged([30.5, 28.0, 27.0, 26.0, 25.0], 2), sg)
    skip = M.simulate(LEGS, flagged([30.5, 28.0, 27.0, None, 25.0], 2), sg)             # the next cycle has no run: act on the one after
    risk_first = M.simulate(LEGS, flagged([30.5, 28.0, 27.0, 60.0, 25.0], 2), sg)
    ignored = M.simulate(LEGS, flagged([30.5, 28.0, 27.0, 26.0, 25.0], 2) + path([9.0], day=17, start=(14, 30)), POL)
    on_entry = M.simulate(LEGS, flagged([30.5, 28.0, 27.0], 0) + path([9.0], day=17, start=(14, 30)), sg)   # raised on the entry cycle: not held
    c["H12"] = (n1["exit_reason"] == "SIGNAL_EXIT" and n1["exit_ts"] == at(11, 10, 15) and n1["signal_ts"] == at(11, 10, 10)
                and n1["pnl"] == Dec("3.6") and skip["exit_ts"] == at(11, 10, 20) and skip["pnl"] == Dec("4.6")
                and risk_first["exit_reason"] == "RISK_EXIT" and risk_first["exit_ts"] == at(11, 10, 15)
                and ignored["exit_reason"] == "PLANNED_EXIT" and ignored["signal_ts"] is None
                and on_entry["exit_reason"] == "PLANNED_EXIT" and on_entry["signal_ts"] is None)
    # H13 gated harvest (PA-1b). Credit 29.6, half is 14.8. Costs 30.5, 20.0, 14.0, 14.0, 5.0; only the 10:15 cycle carries
    #     harvest_ok. With the gate: harvest at 10:15 (not 10:10), pnl 29.6 - 14.0 = 15.6. Without the policy flag: 10:10 as before.
    #     Gate on and no cycle allowed: no harvest at all; the planned exit closes it.
    def allowed(costs, ok_index, **kw):
        cy = path(costs, **kw)
        for i in ok_index:
            cy[i]["harvest_ok"] = True
        return cy
    gp = dict(POL, harvest_at=Dec("0.5"), harvest_gate=True)
    g1 = M.simulate(LEGS, allowed([30.5, 20.0, 14.0, 14.0, 5.0], [3]), gp)
    g0 = M.simulate(LEGS, allowed([30.5, 20.0, 14.0, 14.0, 5.0], [3]), dict(POL, harvest_at=Dec("0.5")))
    gn = M.simulate(LEGS, allowed([30.5, 20.0, 14.0, 14.0], []) + path([9.0], day=17, start=(14, 30)), gp)
    c["H13"] = (g1["exit_reason"] == "HARVEST" and g1["exit_ts"] == at(11, 10, 15) and g1["pnl"] == Dec("15.6")
                and g0["exit_ts"] == at(11, 10, 10) and gn["exit_reason"] == "PLANNED_EXIT")
    return c


MUTANTS = {
    "M24 the harvest gate is ignored": (("        gate_open = not policy.get(\"harvest_gate\") or bool(c.get(\"harvest_ok\"))", "        gate_open = True"), ["H13"]),
    "M25 the gate applies without the policy flag": (("        gate_open = not policy.get(\"harvest_gate\") or bool(c.get(\"harvest_ok\"))", "        gate_open = bool(c.get(\"harvest_ok\"))"), ["H13", "H4"]),
    "M1 the short may sit on the wall": (("    shorts = [k for k in ks if (k < lim if strict else k <= lim)]", "    shorts = [k for k in ks if k <= lim]"), ["H1"]),
    "M2 a tie on the long goes to the higher strike": (("    long_ = min(longs, key=lambda k: (abs(k - target), k))", "    long_ = min(longs, key=lambda k: (abs(k - target), -k))"), ["H1"]),
    "M3 opened at the mid": (("    return sum((b - s) * leg[\"lots\"] if leg[\"side\"] == \"SHORT\" else -(a + s) * leg[\"lots\"] for leg, b, a in q)",
                              "    return sum(((a + b) / 2 - s) * leg[\"lots\"] if leg[\"side\"] == \"SHORT\" else -((a + b) / 2 + s) * leg[\"lots\"] for leg, b, a in q)"), ["H2"]),
    "M4 closed at the wrong sides": (("    return sum((a + s) * leg[\"lots\"] if leg[\"side\"] == \"SHORT\" else -(b - s) * leg[\"lots\"] for leg, b, a in q)",
                                      "    return sum((b + s) * leg[\"lots\"] if leg[\"side\"] == \"SHORT\" else -(a - s) * leg[\"lots\"] for leg, b, a in q)"), ["H2"]),
    "M5 a leg of another expiry is priced": (("if leg[\"expiry\"] == run[\"expiry\"] else None", "if True else None"), ["H2"]),
    "M6 an unusable leg is priced": (("        if row is None or not usable_quote(row.get(\"bid\"), row.get(\"ask\"))[0]:", "        if row is None:"), ["H2"]),
    "M7 harvest needs strictly less than half": (("cost <= D(policy[\"harvest_at\"]) * credit:", "cost < D(policy[\"harvest_at\"]) * credit:"), ["H4"]),
    "M8 risk exit needs strictly more than twice": (("        if cost >= D(policy[\"risk_at\"]) * credit:", "        if cost > D(policy[\"risk_at\"]) * credit:"), ["H5"]),
    "M9 no risk exit": (("        if cost >= D(policy[\"risk_at\"]) * credit:", "        if False:"), ["H5"]),
    "M10 a position past its last exit is closed anyway": (("        if t > policy[\"last_exit\"]:", "        if False:"), ["H6"]),
    "M11 entry before the window": (("            if t < policy[\"entry_from\"] or t > policy[\"entry_until\"] or q is None:", "            if t > policy[\"entry_until\"] or q is None:"), ["H7"]),
    "M12 entry after the window": (("            if t < policy[\"entry_from\"] or t > policy[\"entry_until\"] or q is None:", "            if t < policy[\"entry_from\"] or q is None:"), ["H7"]),
    "M13 a debit is opened": (("            if out[\"credit_quoted\"] <= 0:", "            if False:"), ["H7"]),
    "M14 the decision uses slipped prices": (("        cost = close_cost(q)\n", "        cost = close_cost(q, slip)\n"), ["H9"]),
    "M15 the result is booked without slippage": (("        booked = close_cost(q, slip)", "        booked = close_cost(q)"), ["H9"]),
    "M16 STT charged on buys too": (("        if o[\"side\"] == \"SELL\":\n            out[\"stt\"]", "        if True:\n            out[\"stt\"]"), ["H10"]),
    "M17 GST leaves out the exchange charge": (("    out[\"gst\"] = (out[\"brokerage\"] + out[\"exchange\"] + out[\"sebi\"] + out[\"ipft\"]) * rate(\"GST\")",
                                                "    out[\"gst\"] = (out[\"brokerage\"] + out[\"sebi\"] + out[\"ipft\"]) * rate(\"GST\")"), ["H10"]),
    "M20 the signal is acted on in its own cycle": (("        armed = policy.get(\"signal_exit\") and out[\"signal_ts\"] is not None      # raised on an EARLIER cycle\n"
                                                    "        if policy.get(\"signal_exit\") and out[\"signal_ts\"] is None and c.get(\"exit_signal\"):\n            out[\"signal_ts\"] = t\n",
                                                    "        if policy.get(\"signal_exit\") and out[\"signal_ts\"] is None and c.get(\"exit_signal\"):\n            out[\"signal_ts\"] = t\n"
                                                    "        armed = policy.get(\"signal_exit\") and out[\"signal_ts\"] is not None\n"), ["H12"]),
    "M21 the signal is used without the policy flag": (("        armed = policy.get(\"signal_exit\") and out[\"signal_ts\"] is not None      # raised on an EARLIER cycle\n"
                                                        "        if policy.get(\"signal_exit\") and out[\"signal_ts\"] is None and c.get(\"exit_signal\"):",
                                                        "        armed = out[\"signal_ts\"] is not None      # raised on an EARLIER cycle\n"
                                                        "        if out[\"signal_ts\"] is None and c.get(\"exit_signal\"):"), ["H12"]),
    "M22 the signal exit beats the risk exit": (("        if cost >= D(policy[\"risk_at\"]) * credit:\n            reason = \"RISK_EXIT\"",
                                                 "        if armed:\n            reason = \"SIGNAL_EXIT\"\n        elif cost >= D(policy[\"risk_at\"]) * credit:\n            reason = \"RISK_EXIT\""), ["H12"]),
    "M18 worst case ignores the credit": (("    return pick[\"width\"] * lots - credit", "    return pick[\"width\"] * lots"), ["H11"]),
}


def hindsight_mutant():
    """Harvest only at the best price of the whole path: the classic backtest fault. H8 must catch it."""
    src = SRC.replace(
        "    for c in sorted(cycles, key=lambda c: c[\"cycle_ts\"]):\n        t: datetime = c[\"cycle_ts\"]\n        q = leg_quotes(legs, c.get(\"run\"))\n",
        "    _all = [close_cost(x) for x in (leg_quotes(legs, c.get(\"run\")) for c in cycles) if x is not None]\n"
        "    for c in sorted(cycles, key=lambda c: c[\"cycle_ts\"]):\n        t: datetime = c[\"cycle_ts\"]\n        q = leg_quotes(legs, c.get(\"run\"))\n")
    src = src.replace("cost <= D(policy[\"harvest_at\"]) * credit:", "cost <= D(policy[\"harvest_at\"]) * credit and cost == min(_all):")
    assert src != SRC and src.count("_all") == 2
    return load(src)


def main() -> int:
    res = cells(load())
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught, total = 0, len(MUTANTS) + 1
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC.count(old) == 1, f"{name}: anchor count {SRC.count(old)}"
        try:
            r = cells(load(SRC.replace(old, new)))
            hit = [c for c in named if not r[c]]
        except Exception as e:
            hit = [type(e).__name__]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    r = cells(hindsight_mutant())
    hit = [c for c in ("H8",) if not r[c]]
    print(f"M23 harvest only at the best price of the whole path: named ['H8'] failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
    caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != total:
        print(f"SITUATIONS HARVEST FAIL (cells failing {bad}; mutants caught {caught}/{total})")
        return 1
    print(f"SITUATIONS HARVEST PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{total})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
