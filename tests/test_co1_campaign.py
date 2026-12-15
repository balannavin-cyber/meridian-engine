#!/usr/bin/env python3
"""CO-1 (rule OVERLAY-1): the campaign ledger and the call side. No network, no database.

Frozen text: claude/meridian_trade_CO1_call_overlay_experiment_v1.1_FOR_FREEZE_2026-12-15.md.

Fixture. Put spread 24000 / 23750 (width 250), credit 40 at entry, so the trigger is a cost of 60 and the put
stop a cost of 80. Call spread 24400 / 24650 (width 250), credit 30 when offered at a "call price" of 30, so its
harvest is a cost of 15 and its stop a cost of 60. A cycle is (time, put cost, call cost, spot); None = no usable
quote on that side; RUN_NONE = no run at all.

Rule 0 -- what each cell would catch:
  K1  P0 is not the existing ledger's HOLD (parity is asserted by comparing the two, not by a comment)
  K2  P1 is not the existing ledger's signal exit
  K3  the trigger fires on one cycle, or acts on the cycle that formed it, or survives a cycle with no run
  K4  the put's own stop does not come first at the action cycle
  K5  P2 does not open the call at the action cycle, or books the call credit as profit
  K6  the 10 % floor is not applied, or is applied when it is switched off
  K7  a call spread is opened on expiry day
  K8  a second call is sold without a fresh trigger after the harvest, or a third is sold, or P3 gets a second
  K9  a second call is sold after the put spread has gone, or after the first call was stopped
  K10 a call with no usable quote, or no pick, is opened
  K11 P1 invents a fill when the puts cannot be closed at the action cycle
  K12 contractual risk is a condor formula (wrong when strikes cross)
  K13 a later cycle changes an earlier event (rule 0a, prefix property)
  K14 the path bands are not half an expected move, or are not inclusive
  K15 the call pick is not the 0.30-delta call above the forward, or the long leg is not one width above
  K16 the SPOT trigger is not "spot at or below the short put strike"
  K17 P3 keeps the puts, or holds both sides
  K18 the lowest campaign value ignores an open spread's mark
  K19 the call price, its implied volatility or its delta is not the Black (1976) forward form; a delta tie goes low
Mutants each undo one part; a mutant whose named cells all pass means those cells assert nothing.
"""
from __future__ import annotations

import importlib
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
EXPIRY = "2026-11-19"
PUT_PICK = {"short": Dec(24000), "long": Dec(23750), "width": Dec(250)}
CALL_PICK = {"short": Dec(24400), "long": Dec(24650), "width": Dec(250), "delta": 0.30}
RUN_NONE = object()
SRC = (REPO / "merdian_compute" / "situations" / "campaign.py").read_text(encoding="utf-8")


def load(src: str):
    mod = types.ModuleType("campaign_under_test")
    mod.__dict__["__name__"] = "campaign_under_test"
    exec(compile(src, "campaign.py", "exec"), mod.__dict__)
    return mod


def T(day: int, hh: int, mm: int) -> datetime:
    return datetime(2026, 11, day, hh, mm, tzinfo=IST)


def run_of(t, put_cost, call_cost, spot):
    rows = {}
    if put_cost is not None:        # long put 10.0 / 10.2; short put bid sp, ask sp + 0.2; cost = sp + 0.2 - 10.0
        sp = Dec(str(put_cost)) + Dec("9.8")
        rows[(Dec(24000), "PE")] = {"bid": str(sp), "ask": str(sp + Dec("0.2"))}
        rows[(Dec(23750), "PE")] = {"bid": "10.0", "ask": "10.2"}
    if call_cost is not None:       # long call 5.0 / 5.2; short call bid sc, ask sc + 0.2; cost = sc + 0.2 - 5.0
        sc = Dec(str(call_cost)) + Dec("4.8")
        rows[(Dec(24400), "CE")] = {"bid": str(sc), "ask": str(sc + Dec("0.2"))}
        rows[(Dec(24650), "CE")] = {"bid": "5.0", "ask": "5.2"}
    return {"run_id": t.isoformat(), "run_ts": t, "expiry": EXPIRY, "spot": str(spot), "rows": rows}


def cyc(spec: list) -> list:
    out = []
    for t, pc, cc, spot in spec:
        out.append({"cycle_ts": t, "run": None if pc is RUN_NONE else run_of(t, pc, cc, spot)})
    return out


def cfg(trigger="COST", floor=Dec("0.10")):
    return {"entry_from": T(16, 10, 0), "entry_until": T(16, 10, 30), "exit_at": T(19, 14, 30), "last_exit": T(19, 15, 25),
            "expiry_day": date(2026, 11, 19), "put_risk_at": Dec(2), "trigger_at": Dec("1.5"), "trigger": trigger,
            "call_harvest_at": Dec("0.5"), "call_risk_at": Dec(2), "floor": floor}


def offer_for(m):
    def offer(run):
        return {"pick": CALL_PICK, "legs": m.call_legs(EXPIRY, CALL_PICK), "adequacy": m.call_adequacy(CALL_PICK, run["rows"])}
    return offer


LEGS = H.spread_legs(EXPIRY, PUT_PICK)
# Entry cost 40.4: the entry credit is short bid - long ask = (40.4 + 9.8) - 10.2 = 40.
E0 = (T(16, 10, 0), 40.4, 30.4, 24300)


def sim(m, spec, policy, **kw):
    return m.simulate_campaign(LEGS, PUT_PICK, cyc(spec), cfg(**{k: v for k, v in kw.items() if k in ("trigger", "floor")}),
                               policy, kw.get("offer", offer_for(m)), kw.get("slip", Dec(0)))


def ev(c, name):
    return [e for e in c["events"] if e["event"] == name]


# The standard losing week: trigger forms at 10:10 and 10:15 on the 17th, action at 10:20.
# A call "price" of 30.4 makes the call credit (30.4 + 4.8) - 5.2 = 30.
WEEK = [E0, (T(16, 10, 5), 45, 30.4, 24280), (T(17, 10, 5), 55, 30.4, 24150), (T(17, 10, 10), 62, 30.4, 24100),
        (T(17, 10, 15), 65, 30.4, 24090), (T(17, 10, 20), 66, 30.4, 24080), (T(17, 10, 25), 70, 20, 24060),
        (T(17, 10, 30), 72, 14, 24050), (T(18, 10, 0), 50, 10, 24200), (T(19, 14, 30), 5, 1, 24350)]


def cells(m) -> dict:
    c = {}
    # K1 parity with the existing ledger, three shapes: planned exit, risk exit, not closable
    shapes = {"planned": [E0, (T(17, 10, 0), 30, None, 24300), (T(19, 14, 30), 5, None, 24350)],
              "risk": [E0, (T(17, 10, 0), 85, None, 24000), (T(19, 14, 30), 5, None, 24350)],
              "unclosable": [E0, (T(17, 10, 0), 30, None, 24300), (T(19, 14, 30), None, None, 24350), (T(19, 15, 30), 5, None, 24350)]}
    ok = True
    for spec in shapes.values():
        pol = {"entry_from": T(16, 10, 0), "entry_until": T(16, 10, 30), "harvest_at": None, "risk_at": Dec(2),
               "exit_at": T(19, 14, 30), "last_exit": T(19, 15, 25)}
        old = H.simulate(LEGS, cyc(spec), pol, Dec("0.05"))
        new = sim(m, spec, "P0", slip=Dec("0.05"))
        put = new["spreads"][0]
        ok = ok and (old["status"], old["exit_ts"], old["exit_reason"] if old["status"] == "CLOSED" else None, old["pnl"]) == \
            (new["status"], put["exit_ts"], put["exit_reason"], new["pnl"])
    c["K1"] = ok
    # K2 parity of P1 with the signal exit: the signal is raised on the cycle that completes the trigger (10:15)
    flagged = cyc(WEEK)
    flagged[4]["exit_signal"] = True
    pol = {"entry_from": T(16, 10, 0), "entry_until": T(16, 10, 30), "harvest_at": None, "risk_at": Dec(2),
           "exit_at": T(19, 14, 30), "last_exit": T(19, 15, 25), "signal_exit": True}
    old, new = H.simulate(LEGS, flagged, pol, Dec("0.05")), sim(m, WEEK, "P1", slip=Dec("0.05"))
    c["K2"] = (old["exit_ts"], old["pnl"]) == (new["spreads"][0]["exit_ts"], new["pnl"]) == (T(17, 10, 20), old["pnl"]) \
        and new["spreads"][0]["exit_reason"] == "POLICY_EXIT"
    # K3 trigger and action times; one high cycle is not a trigger; a cycle with no run resets the count
    p0 = sim(m, WEEK, "P0")
    one = sim(m, [E0, (T(17, 10, 10), 62, 30.4, 24100), (T(17, 10, 15), 50, 30.4, 24090), (T(19, 14, 30), 5, 1, 24350)], "P0")
    gap = sim(m, [E0, (T(17, 10, 10), 62, 30.4, 24100), (T(17, 10, 15), RUN_NONE, None, None), (T(17, 10, 20), 62, 30.4, 24100),
                  (T(17, 10, 25), 50, 30.4, 24100), (T(19, 14, 30), 5, 1, 24350)], "P0")
    c["K3"] = (p0["trigger_ts"], p0["action_ts"], p0["qualified"]) == (T(17, 10, 15), T(17, 10, 20), True) \
        and one["trigger_ts"] is None and gap["trigger_ts"] is None and not gap["qualified"]
    # K4 the stop comes first: at the action cycle the cost is 85
    hot = [E0, (T(17, 10, 10), 62, 30.4, 24100), (T(17, 10, 15), 65, 30.4, 24090), (T(17, 10, 20), 85, 30.4, 23990), (T(19, 14, 30), 5, 1, 24350)]
    h2 = sim(m, hot, "P2")
    c["K4"] = h2["stopped_first"] and not h2["qualified"] and h2["first_call"] is None and len(h2["spreads"]) == 1 \
        and h2["spreads"][0]["exit_reason"] == "RISK_EXIT" and h2["spreads"][0]["exit_ts"] == T(17, 10, 20)
    # K5 P2: call opened at 10:20 with credit 30, harvested at 10:30 (cost 14 <= 15); the put runs to the planned exit
    p2 = sim(m, WEEK, "P2")
    call = [s for s in p2["spreads"] if s["kind"] == "CALL"]
    c["K5"] = (len(call) == 1 and call[0]["entry_ts"] == T(17, 10, 20) and call[0]["credit_quoted"] == Dec(30)
               and call[0]["exit_ts"] == T(17, 10, 30) and call[0]["exit_reason"] == "CALL_HARVEST" and call[0]["pnl"] == Dec(16)
               and p2["spreads"][0]["exit_reason"] == "PLANNED_EXIT" and p2["pnl"] == Dec(35) + Dec(16)
               and p2["first_call"]["status"] == "TAKEN" and p2["status"] == "CLOSED")
    # K6 the floor: a call credit of 20 is 20 / 230 = 8.7 % of maximum loss
    thin = [(t, pc, (20.4 if cc == 30.4 else cc), s) for t, pc, cc, s in WEEK]
    f_on, f_off, p3_on = sim(m, thin, "P2"), sim(m, thin, "P2", floor=None), sim(m, thin, "P3")
    c["K6"] = (f_on["first_call"] == {"status": "REFUSED", "reason": "BELOW_FLOOR", "ratio": Dec(20) / Dec(230)}
               and len(f_on["spreads"]) == 1 and f_off["first_call"]["status"] == "TAKEN" and len(f_off["spreads"]) == 2
               and p3_on["first_call"]["reason"] == "BELOW_FLOOR" and len(p3_on["spreads"]) == 1
               and p3_on["spreads"][0]["exit_reason"] == "POLICY_EXIT")
    # K7 expiry day: the action falls on the 19th
    late = [E0, (T(19, 10, 10), 62, 30.4, 24100), (T(19, 10, 15), 65, 30.4, 24090), (T(19, 10, 20), 66, 30.4, 24080), (T(19, 14, 30), 5, 1, 24350)]
    l2, l1 = sim(m, late, "P2"), sim(m, late, "P1")
    c["K7"] = l2["first_call"] == {"status": "REFUSED", "reason": "EXPIRY_DAY"} and len(l2["spreads"]) == 1 and l2["qualified"] \
        and l1["spreads"][0]["exit_ts"] == T(19, 10, 20)
    # K8 a second call: harvest at 10:30, trigger again at 10:35 and 10:40, second call at 10:45; then a third trigger is ignored
    again = WEEK[:8] + [(T(17, 10, 35), 62, 30.4, 24060), (T(17, 10, 40), 63, 30.4, 24060), (T(17, 10, 45), 64, 30.4, 24050),
                        (T(17, 10, 50), 64, 14, 24050), (T(17, 10, 55), 64, 30.4, 24050), (T(17, 11, 0), 64, 30.4, 24050),
                        (T(17, 11, 5), 64, 30.4, 24050), (T(19, 14, 30), 5, 1, 24350)]
    a2, a3 = sim(m, again, "P2"), sim(m, again, "P3")
    calls = [s for s in a2["spreads"] if s["kind"] == "CALL"]
    open_together = any(x["entry_ts"] < y["exit_ts"] and y["entry_ts"] < x["exit_ts"] for x in calls for y in calls if x is not y)
    no_fresh = sim(m, WEEK[:8] + [(T(17, 10, 35), 62, 30.4, 24060), (T(17, 10, 40), 40, 30.4, 24200), (T(17, 10, 45), 40, 30.4, 24200),
                                  (T(19, 14, 30), 5, 1, 24350)], "P2")
    c["K8"] = ([s["entry_ts"] for s in calls] == [T(17, 10, 20), T(17, 10, 45)] and a2["second_call"]["status"] == "TAKEN"
               and not open_together and len([s for s in a3["spreads"] if s["kind"] == "CALL"]) == 1 and a3["second_call"] is None
               and no_fresh["second_call"] is None and len(no_fresh["spreads"]) == 2)
    # K9 no second call once the puts are gone, and none after the first call was stopped
    gone = WEEK[:8] + [(T(17, 10, 35), 62, 30.4, 24060), (T(17, 10, 40), 63, 30.4, 24060), (T(17, 10, 45), 85, 30.4, 23990),
                       (T(19, 14, 30), None, 1, 24350)]
    stopped = WEEK[:6] + [(T(17, 10, 25), 62, 61, 24300), (T(17, 10, 30), 62, 30.4, 24300), (T(17, 10, 35), 63, 30.4, 24300),
                          (T(17, 10, 40), 63, 30.4, 24300), (T(19, 14, 30), 5, 1, 24350)]
    g2, s2 = sim(m, gone, "P2"), sim(m, stopped, "P2")
    c["K9"] = (g2["second_call"] is None and len(g2["spreads"]) == 2 and g2["spreads"][0]["exit_reason"] == "RISK_EXIT"
               and s2["second_call"] is None and [s["exit_reason"] for s in s2["spreads"] if s["kind"] == "CALL"] == ["CALL_RISK_EXIT"])
    # K10 no usable call quote at the action cycle; and no pick at all
    blind = [(t, pc, (None if t == T(17, 10, 20) else cc), s) for t, pc, cc, s in WEEK]
    b2 = sim(m, blind, "P2")
    n2 = sim(m, WEEK, "P2", offer=lambda run: {"pick": None, "legs": None, "adequacy": m.call_adequacy(None, run["rows"])})
    c["K10"] = (b2["first_call"] or {}).get("reason") == "NO_USABLE_QUOTE" and len(b2["spreads"]) == 1 \
        and (n2["first_call"] or {}).get("reason") == "NO_PICK"
    # K11 P1 with no put quote at the action cycle closes at the next cycle that has one
    stuck = [(t, (None if t == T(17, 10, 20) else pc), cc, s) for t, pc, cc, s in WEEK]
    k1 = sim(m, stuck, "P1")
    c["K11"] = k1["spreads"][0]["exit_ts"] == T(17, 10, 25) and k1["spreads"][0]["exit_reason"] == "POLICY_EXIT" \
        and k1["spreads"][0]["cost_quoted"] == Dec(70)
    # K12 contractual risk from the payoff: alone 210; with the call 180; crossed strikes 300 - credits, not 250 - credits
    put = {"kind": "PUT", "pick": PUT_PICK, "credit_quoted": Dec(40)}
    call_ok = {"kind": "CALL", "pick": CALL_PICK, "credit_quoted": Dec(30)}
    crossed = {"kind": "CALL", "pick": {"short": Dec(23700), "long": Dec(23950), "width": Dec(250)}, "credit_quoted": Dec(30)}
    c["K12"] = (m.contractual_risk([put]) == Dec(210) and m.contractual_risk([put, call_ok]) == Dec(180)
                and m.contractual_risk([put, crossed]) == Dec(230) and m.contractual_risk([]) == Dec(0))
    # K13 prefix property: the events up to cycle n are the same whether or not later cycles exist
    full = sim(m, again, "P2")
    okp = True
    for n in range(2, len(again)):
        part = sim(m, again[:n], "P2")
        t_n = again[n - 1][0]
        strip = lambda es: [(e["ts"], e["event"], e.get("reason"), e.get("which")) for e in es if e["ts"] <= t_n]
        okp = okp and strip(part["events"]) == strip(full["events"])
    c["K13"] = okp
    # K14 path bands: half an expected move, inclusive
    c["K14"] = (m.path_of(24000, 200, 23900) == "A" and m.path_of(24000, 200, 23901) == "C" and m.path_of(24000, 200, 24100) == "B"
                and m.path_of(24000, 200, 24099) == "C" and m.path_of(24000, None, 24100) is None)
    # K15 the call pick from a priced chain: F 24000, 3 days, sigma 0.14
    F, Tm, sg = 24000.0, 3 / 365, 0.14
    rows = {}
    for k in range(23800, 24700, 50):
        px = L.black_call(F, float(k), Tm, sg)
        rows[(Dec(k), "CE")] = {"bid": f"{px - 0.05:.2f}", "ask": f"{px + 0.05:.2f}"}
    deltas = {k: L.abs_call_delta(F, float(k), Tm, sg) for k in range(24050, 24700, 50)}
    want_short = min(deltas, key=lambda k: (abs(deltas[k] - 0.30), -k))
    pick = m.pick_call_spread(rows, 24000, Dec(24000), Tm, 0.30, Dec("0.01"))
    high = m.pick_call_spread(rows, 24000, Dec(24000), Tm, 0.60, Dec("0.01"))     # only calls ABOVE the forward are candidates
    c["K15"] = (pick is not None and pick["short"] == Dec(want_short) and pick["short"] > Dec(24000) and pick["long"] == Dec(want_short + 250)
                and abs(pick["delta"] - deltas[want_short]) < 0.01 and high["short"] == Dec(24050)
                and m.pick_call_spread(rows, 24000, None, Tm, 0.30, Dec("0.01")) is None)
    # K16 SPOT trigger: spot at or below 24000 on two cycles, with the cost never reaching 60
    sp = [E0, (T(17, 10, 10), 50, 30.4, 24000), (T(17, 10, 15), 52, 30.4, 23990), (T(17, 10, 20), 53, 30.4, 24010), (T(19, 14, 30), 5, 1, 24350)]
    s_spot, s_cost = sim(m, sp, "P0", trigger="SPOT"), sim(m, sp, "P0")
    above = sim(m, [E0, (T(17, 10, 10), 50, 30.4, 24001), (T(17, 10, 15), 52, 30.4, 24001), (T(17, 10, 20), 53, 30.4, 24010),
                    (T(19, 14, 30), 5, 1, 24350)], "P0", trigger="SPOT")
    c["K16"] = s_spot["trigger_ts"] == T(17, 10, 15) and s_spot["action_ts"] == T(17, 10, 20) and s_cost["trigger_ts"] is None \
        and above["trigger_ts"] is None
    # K17 P3: puts closed and call opened on the same cycle; the two never overlap
    p3 = sim(m, WEEK, "P3")
    pput, pcall = p3["spreads"][0], p3["spreads"][1]
    c["K17"] = pput["exit_ts"] == T(17, 10, 20) == pcall["entry_ts"] and pput["exit_reason"] == "POLICY_EXIT" \
        and p3["pnl"] == (Dec(40) - Dec(66)) + Dec(16)
    # K18 lowest value. P0: worst at 10:30, 40 - 72 = -32. P2: at 10:20 the puts are at 40 - 66 = -26 and the call just
    # opened is marked at its cost to close, 30 - 30.4 = -0.4, so -26.4; at 10:25 it is (40 - 70) + (30 - 20) = -20 and at
    # 10:30 (40 - 72) + 16 = -16. So the P2 low is -26.4 at 10:20, better than P0's -32. Risk never exceeds the put's 210.
    c["K18"] = p2["low_value"] == Dec("-26.4") and p2["low_ts"] == T(17, 10, 20) and p0["low_value"] == Dec(-32) \
        and p0["low_ts"] == T(17, 10, 30) and p2["peak_risk"] == Dec(210) and p0["peak_risk"] == Dec(210)
    # K19 the call model: put-call parity with the put side, the implied volatility comes back, and a delta tie goes HIGH
    cp, pp = L.black_call(F, 24200.0, Tm, sg), L.black_put(F, 24200.0, Tm, sg)
    c["K19"] = (abs((cp - pp) - (F - 24200.0)) < 1e-9 and abs(L.implied_vol_call(cp, F, 24200.0, Tm) - sg) < 1e-6
                and abs(L.abs_call_delta(F, 24200.0, Tm, sg) + L.abs_put_delta(F, 24200.0, Tm, sg) - 1.0) < 1e-12
                and L.select_call_by_delta({Dec(24100): {"delta": 0.25}, Dec(24200): {"delta": 0.35}}, 0.30) == Dec(24200)
                and L.implied_vol_call(0.0, F, 24200.0, Tm) is None and L.own_call_delta(None, F, 24200.0, Tm) is None)
    return c


MUTANTS = {
    "M1 the put stop does not come first": (('reason = ("RISK_EXIT" if cost_p >= D(cfg["put_risk_at"]) * put["credit_quoted"] else\n                          "PLANNED_EXIT" if due',
                                              'reason = ("PLANNED_EXIT" if due'), ["K1", "K4"]),
    "M2 one cycle is a trigger": (("                if count >= 2:", "                if count >= 1:"), ["K3"]),
    "M3 a cycle with no run keeps the count": (("                if run is None or qp is None:\n                    count = 0\n                else:", "                if run is None or qp is None:\n                    pass\n                else:"), ["K3"]),
    "M4 the action is taken although the puts were stopped": (('                if put["status"] == "OPEN":\n                    if stage == 1:', '                if True:\n                    if stage == 1:'), ["K4"]),
    "M5 the floor is ignored": (('            elif floor is not None and (a["ratio"] is None or a["ratio"] < D(floor)):', '            elif False:'), ["K6"]),
    "M6 a call is opened on expiry day": (('        if t.date() >= cfg["expiry_day"]:', '        if False:'), ["K7"]),
    "M7 a second call needs no fresh trigger": (("                            rearm_after, count = t, 0", "                            rearm_after, count, armed = t, 0, True"), ["K8"]),
    "M8 P3 may sell twice": (('MAX_CALLS = {"P0": 0, "P1": 0, "P2": 2, "P3": 1}', 'MAX_CALLS = {"P0": 0, "P1": 0, "P2": 2, "P3": 2}'), []),
    "M9 a stopped first call still allows a second": (('if reason == "CALL_HARVEST" and policy == "P2"', 'if policy == "P2"'), ["K9"]),
    "M10 an unusable call is opened": (('            if a["status"] != "OK":', '            if a["status"] not in ("OK", "NO_USABLE_QUOTE"):'), ["K10"]),
    "M11 contractual risk is a condor formula": (("    return max(sum(spread_loss_at(s, S) for s in open_spreads) for S in points) - credit",
                                                   '    return max(s["pick"]["width"] for s in open_spreads) - credit'), ["K12"]),
    "M12 the path band is a full expected move": (("    half = D(em) / 2", "    half = D(em)"), ["K14"]),
    "M13 the pick ignores the forward": (("    deltas = L.call_deltas(rows, F, T, F)", "    deltas = L.call_deltas(rows, F, T, 0)"), ["K15"]),
    "M14 the SPOT trigger is strict": (('else (D(run["spot"]) <= put["pick"]["short"])', 'else (D(run["spot"]) < put["pick"]["short"])'), ["K16"]),
    "M15 P3 keeps the puts": (('                        if policy in ("P1", "P3"):', '                        if policy in ("P1",):'), ["K17"]),
    "M17 an open spread is valued at its credit": (('else s["credit"] - s["mark"]) for s in spreads)', 'else s["credit"]) for s in spreads)'), ["K18"]),
}
# M8 is listed for the record and not run: P3 closes the puts at its action, and a second call needs the puts open,
# so the cap of one can never bind for P3 through this engine. K8 asserts the outcome (P3 never gets a second call).
del MUTANTS["M8 P3 may sell twice"]


def main() -> int:
    base = cells(load(SRC))
    bad = sorted(k for k, v in base.items() if not v)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        if SRC.count(old) != 1:
            print(f"  ANCHOR {name}: found {SRC.count(old)} times"); continue
        try:
            got = cells(load(SRC.replace(old, new)))
            failed = sorted(k for k, v in got.items() if not v)
        except Exception as e:  # a crash is not a named catch
            failed = [f"crash:{type(e).__name__}"]
        ok = any(k in failed for k in named)
        caught += ok
        print(f"  {'caught' if ok else 'NOT CAUGHT'}: {name} -> {failed}")
    if bad or caught != len(MUTANTS):
        print(f"CO1 CAMPAIGN FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"CO1 CAMPAIGN PASS ({len(base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
