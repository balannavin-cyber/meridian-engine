#!/usr/bin/env python3
"""SC-3 Premium Evolution v1: cells and mutants for merdian_compute/situations (S110, build 1 stage 1).

Pure: no database, no network, no clock. Each cell names a rule of the frozen text; each mutant breaks one
rule in the source and must be caught by the cell named beside it. Sources are read as UTF-8 explicitly
(the Windows default encoding broke a cell on 2026-12-12).

    python3 tests/test_situations_premium.py
"""

from __future__ import annotations

import ast
import copy
import sys
import types
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PKG = REPO / "merdian_compute" / "situations"
SRC = {n: (PKG / f"{n}.py").read_text(encoding="utf-8") for n in ("premium", "readout")}
IST = timezone(timedelta(hours=5, minutes=30))
DAY = date(2026, 11, 2)                       # a Monday, unreserved; values below are constructed, not market data


def load(premium_src=None):
    """Load the two modules from source under private names, so a mutant never touches the real package."""
    tag = f"sitm_{len(sys.modules)}"
    pkg = types.ModuleType(tag)
    pkg.__path__ = []
    sys.modules[tag] = pkg
    out = {}
    for name in ("readout", "premium"):
        src = (premium_src if (name == "premium" and premium_src) else SRC[name])
        src = src.replace("from merdian_compute.situations import readout", f"from {tag} import readout")
        mod = types.ModuleType(f"{tag}.{name}")
        mod.__file__ = str(PKG / f"{name}.py")
        sys.modules[f"{tag}.{name}"] = mod
        exec(compile(src, mod.__file__, "exec"), mod.__dict__)
        if name == "premium":
            mod._SRC_FOR_PURITY = src.replace(f"from {tag} import readout", "from merdian_compute.situations import readout")
        setattr(pkg, name, mod)
        out[name] = mod
    return out["premium"]


def at(h, m):
    return datetime(DAY.year, DAY.month, DAY.day, h, m, tzinfo=IST)


EXP = "2026-11-03"
SPREAD = {"instrument_id": "I1", "name": "NIFTY 03-Nov 24250/24350 call spread", "symbol": "NIFTY",
          "selected_at": at(9, 58), "withdrawn_at": None,
          "legs": [{"expiry": EXP, "strike": 24250, "opt_type": "CE", "side": "SHORT", "lots": 1},
                   {"expiry": EXP, "strike": 24350, "opt_type": "CE", "side": "LONG", "lots": 1}]}
SINGLE = {"instrument_id": "I2", "name": "NIFTY 03-Nov 24250 CE", "symbol": "NIFTY", "selected_at": at(9, 58),
          "withdrawn_at": None, "legs": [{"expiry": EXP, "strike": 24250, "opt_type": "CE", "side": "LONG", "lots": 1}]}


def run(P, quotes, expiry=EXP, rid="r"):
    """quotes: {(strike, type): (bid, ask)}"""
    return {"run_id": rid, "run_ts": None, "written_at": None, "expiry": expiry, "spot": 24010.5,
            "rows": {(P.D(k), t): {"bid": b, "ask": a, "ltp": None, "oi": 1, "iv": 12.5} for (k, t), (b, a) in quotes.items()}}


def cyc(P, h, m, quotes=None, stop=None, **kw):
    return {"cycle_ts": at(h, m), "run": run(P, quotes, **kw) if quotes is not None else None,
            "stop_ts": stop, "session_end_ts": at(15, 40)}


def q1(bid, ask):
    return {(24250, "CE"): (bid, ask)}


def kinds(rows):
    return [r["kind"] for r in rows]


def cells(P) -> dict:
    c = {}
    U = P.usable_quote
    # C1 usable-quote rule, each side of each limit (frozen: bid > 0; ask >= bid; spread <= 0.20 or <= 5 % of mid)
    c["C1"] = (U(1.00, 1.20) == (True, "OK") and U(1.00, 1.25)[1] == "SPREAD_TOO_WIDE"          # 0.20 abs limit; 0.25 > 5 %
               and U(100.00, 105.10)[0] is True and U(100.00, 105.30)[1] == "SPREAD_TOO_WIDE"   # 5.10 <= 5.1275; 5.30 > 5.1325
               and U(1.15, 1.35)[0] is True                                                     # binary 1.35 - 1.15 exceeds 0.20; decimal does not
               and U(0, 5)[1] == "NO_BID" and U(None, 5)[1] == "NO_BID" and U(-1, 5)[1] == "NO_BID"
               and U(5, None)[1] == "NO_ASK" and U(5, 4.95)[1] == "CROSSED" and U(5, 5)[0] is True)

    # C2 every leg from the same run: a leg whose row is missing, or whose run is of another expiry, gives no price
    both = {(24250, "CE"): (50.0, 50.1), (24350, "CE"): (20.0, 20.1)}
    m_ok = P.assemble_mark(SPREAD, run(P, both))
    m_missing = P.assemble_mark(SPREAD, run(P, {(24250, "CE"): (50.0, 50.1)}))
    m_other = P.assemble_mark(SPREAD, run(P, both, expiry="2026-11-10"))
    m_bad = P.assemble_mark(SPREAD, run(P, {(24250, "CE"): (50.0, 50.1), (24350, "CE"): (0, 20.1)}))
    c["C2"] = (m_ok["priced"] and m_ok["net_mid"] == Decimal("-30.00") and m_ok["spread"] == Decimal("0.2")
               and not m_missing["priced"] and "net_mid" not in m_missing
               and [x["why"] for x in m_missing["legs"]] == ["OK", "LEG_ROW_MISSING"]
               and not m_other["priced"] and all(x["why"] == "LEG_ROW_MISSING" for x in m_other["legs"])
               and not m_bad["priced"] and m_bad["reason"] == "QUOTE_UNUSABLE"
               and P.assemble_mark(SPREAD, None) == {"priced": False, "reason": "RUN_MISSING", "legs": []})

    # C3 price anchor: first usable quote at or after selection; nothing before selection; both times stored
    rows = P.run_session(SINGLE, DAY, [cyc(P, 9, 55, q1(50.0, 50.1)), cyc(P, 10, 0, q1(0, 50.1)), cyc(P, 10, 5, None),
                                       cyc(P, 10, 10, q1(50.0, 50.1))])
    d = rows[-1]
    c["C3"] = (kinds(rows) == ["SUSPENDED_NO_QUOTE", "SUSPENDED_NO_QUOTE", "DETECTED"]
               and rows[0]["cycle_ts"] == at(10, 0) and rows[0]["facts"]["anchor_pending"] is True
               and d["facts"]["anchor_later_than_selection"] is True and d["facts"]["selected_at"] == at(9, 58)
               and d["facts"]["cycles_without_price_before_anchor"] == 2 and "later than selection" in d["readout"]
               and d["gap"] == [])
    on_time = P.run_session(SINGLE, DAY, [cyc(P, 10, 0, q1(50.0, 50.1))])[0]
    c["C3"] = c["C3"] and on_time["kind"] == "DETECTED" and on_time["facts"]["anchor_later_than_selection"] is False \
        and "later than selection" not in on_time["readout"]

    # C4 movement test: counts only when |move| > the WIDER of (reference spread, spread now); at the threshold it does not
    def seq(*qs):
        return P.run_session(SINGLE, DAY, [cyc(P, 10, 5 * i, q1(*q)) for i, q in enumerate(qs)])
    eq = seq((50.0, 50.2), (50.2, 50.4))           # move 0.20, spreads 0.20 and 0.20 -> equal, not larger
    gt = seq((50.0, 50.2), (50.25, 50.45))         # move 0.25 > 0.20
    wide_now = seq((50.0, 50.1), (50.3, 51.0))     # move 0.60, spread now 0.70 -> the wider spread governs
    wide_ref = seq((50.0, 50.7), (50.6, 50.7))     # move 0.30, reference spread 0.70 governs
    c["C4"] = (kinds(eq) == ["DETECTED", "MARK"] and kinds(gt) == ["DETECTED", "DEVELOPING"]
               and gt[1]["facts"]["threshold"] == Decimal("0.2") and gt[1]["facts"]["direction"] == "UP"
               and kinds(wide_now) == ["DETECTED", "MARK"] and kinds(wide_ref) == ["DETECTED", "MARK"])

    # C5 the reference is the last EVENT row with a price: a MARK never moves it, so slow drift is caught (reading I-1)
    drift = seq((50.0, 50.1), (50.05, 50.15), (50.10, 50.20), (50.15, 50.25))     # +0.05 a cycle, spread 0.10
    c["C5"] = (kinds(drift) == ["DETECTED", "MARK", "MARK", "DEVELOPING"]
               and drift[3]["reference_seq"] == 1 and drift[3]["facts"]["reference_net_mid"] == Decimal("50.05")
               and drift[2]["reference_seq"] == 1)

    # C6 Developing / Changed by direction, each measured from the last event row
    dirs = seq((50.0, 50.1), (50.5, 50.6), (51.0, 51.1), (50.5, 50.6), (50.0, 50.1))
    c["C6"] = (kinds(dirs) == ["DETECTED", "DEVELOPING", "DEVELOPING", "CHANGED", "DEVELOPING"]
               and [r["facts"].get("direction") for r in dirs[1:]] == ["UP", "UP", "DOWN", "DOWN"]
               and [r["reference_seq"] for r in dirs] == [None, 1, 2, 3, 4])

    # C7 a change across cycles with no price is AFTER_GAP, never Developing; the gap is stored with its two reasons
    g = P.run_session(SINGLE, DAY, [cyc(P, 10, 0, q1(50.0, 50.1)), cyc(P, 10, 5, q1(50.5, 50.6)), cyc(P, 10, 10, None),
                                    cyc(P, 10, 15, q1(0, 51.0)), cyc(P, 10, 20, q1(51.0, 51.1)),
                                    cyc(P, 10, 25, q1(51.5, 51.6))])
    ag = g[4]
    c["C7"] = (kinds(g) == ["DETECTED", "DEVELOPING", "SUSPENDED_NO_QUOTE", "SUSPENDED_NO_QUOTE", "AFTER_GAP", "DEVELOPING"]
               and ag["after_gap"] is True and [x["reason"] for x in ag["gap"]] == ["RUN_MISSING", "QUOTE_UNUSABLE"]
               and [x["cycle_ts"] for x in ag["gap"]] == [at(10, 10), at(10, 15)]
               and "not a continuously observed move" in ag["readout"] and ag["reference_seq"] == 2
               and g[5]["gap"] == [] and g[5]["after_gap"] is False
               and g[2]["facts"]["reason"] == "RUN_MISSING" and g[3]["facts"]["reason"] == "QUOTE_UNUSABLE"
               and g[2]["facts"]["anchor_pending"] is False)
    # a gap, then a valid cycle with no resolvable change, then a change: still across the gap
    g2 = P.run_session(SINGLE, DAY, [cyc(P, 10, 0, q1(50.0, 50.1)), cyc(P, 10, 5, None), cyc(P, 10, 10, q1(50.0, 50.1)),
                                     cyc(P, 10, 15, q1(50.5, 50.6))])
    c["C7"] = c["C7"] and kinds(g2) == ["DETECTED", "SUSPENDED_NO_QUOTE", "MARK", "AFTER_GAP"] \
        and g2[2]["after_gap"] is True and len(g2[3]["gap"]) == 1

    # C8 resolved only at the stop, the session end or withdrawal; a day ending in suspensions does not resolve early
    tail = P.run_session(SINGLE, DAY, [cyc(P, 15, 25, q1(50.0, 50.1)), cyc(P, 15, 30, None), cyc(P, 15, 35, None),
                                       cyc(P, 15, 40, q1(50.0, 50.1)), cyc(P, 15, 45, q1(50.0, 50.1))])
    stop = at(15, 30)
    exp_day = P.run_session(SINGLE, DAY, [cyc(P, 15, 25, q1(5.0, 5.1), stop=stop), cyc(P, 15, 30, q1(5.0, 5.1), stop=stop),
                                          cyc(P, 15, 35, q1(5.0, 5.1), stop=stop)])
    wd = dict(SINGLE, withdrawn_at=at(10, 7))
    wdr = P.run_session(wd, DAY, [cyc(P, 10, 0, q1(50.0, 50.1)), cyc(P, 10, 5, q1(50.0, 50.1)), cyc(P, 10, 10, q1(50.0, 50.1)),
                                  cyc(P, 10, 15, q1(50.0, 50.1))])
    c["C8"] = (kinds(tail) == ["DETECTED", "SUSPENDED_NO_QUOTE", "SUSPENDED_NO_QUOTE", "RESOLVED"]
               and tail[3]["facts"] == {"reason": "SESSION_ENDED"}
               and kinds(exp_day) == ["DETECTED", "RESOLVED"] and exp_day[1]["facts"] == {"reason": "CONTRACT_STOPPED"}
               and exp_day[0]["facts"]["minutes_to_stop"] == 5 and tail[0]["facts"]["minutes_to_stop"] == 15
               and kinds(wdr) == ["DETECTED", "MARK", "RESOLVED"] and wdr[2]["facts"] == {"reason": "WITHDRAWN"})

    # C9 nothing filled, carried or interpolated: every price in a row is in that cycle's own source rows
    def prices_ok(rows, cycles):
        by_t = {x["cycle_ts"]: x for x in cycles}
        for r in rows:
            src = by_t[r["cycle_ts"]]["run"]
            if src is None:
                if r["facts"].get("legs") and "bid" in r["facts"]["legs"][0]:
                    return False                    # a price on a cycle that had no run
                continue
            for leg in r["facts"].get("legs", []):
                if "bid" not in leg:
                    continue
                row = src["rows"][(P.D(leg["strike"]), leg["opt_type"])]
                if (leg["bid"], leg["ask"]) != (P.D(row["bid"]), P.D(row["ask"])):
                    return False
            if r["kind"] == "SUSPENDED_NO_QUOTE" and any(k in r["facts"] for k in ("net_mid", "spread", "spot")):
                return False
        return True
    cs = [cyc(P, 10, 0, q1(50.0, 50.1)), cyc(P, 10, 5, q1(0, 50.1)), cyc(P, 10, 10, None), cyc(P, 10, 15, q1(52.0, 52.1))]
    c["C9"] = prices_ok(P.run_session(SINGLE, DAY, cs), cs)

    # C10 temporal causality (rule 0a): rows for cycles 1..n are identical whether or not later cycles exist
    full = [cyc(P, 10, 5 * i, q) if q != "x" else cyc(P, 10, 5 * i, None) for i, q in enumerate(
        [q1(50.0, 50.1), q1(50.5, 50.6), "x", q1(0, 9), q1(51.0, 51.1), q1(50.2, 50.3), q1(50.25, 50.35), q1(49.0, 49.1)])]
    whole = P.run_session(SINGLE, DAY, copy.deepcopy(full))
    c["C10"] = all(P.run_session(SINGLE, DAY, copy.deepcopy(full[:n])) == whole[:n] for n in range(1, len(full) + 1)) \
        and len(whole) == len(full)

    # C11 idempotence and order: a cycle is folded once; an older cycle arriving late writes nothing
    st = P.new_state(SINGLE, DAY)
    a = P.step(st, SINGLE, cyc(P, 10, 0, q1(50.0, 50.1)))
    b = P.step(st, SINGLE, cyc(P, 10, 0, q1(50.0, 50.1)))
    b2 = P.step(st, SINGLE, cyc(P, 9, 59, q1(60.0, 60.1)))
    d2 = P.step(st, SINGLE, cyc(P, 10, 5, q1(50.0, 50.1)))
    shuffled = P.run_session(SINGLE, DAY, list(reversed(copy.deepcopy(full))))
    c["C11"] = a["kind"] == "DETECTED" and b is None and b2 is None and d2["seq"] == 2 and shuffled == whole

    # C12 instrument identity: fixed legs; more than one expiry, a repeated leg, bad side or lots are refused
    two_exp = dict(SPREAD, legs=[SPREAD["legs"][0], dict(SPREAD["legs"][1], expiry="2026-11-10")])
    c["C12"] = (P.validate_instrument(SPREAD) == [] and P.validate_instrument(SINGLE) == []
                and any("more than one expiry" in x for x in P.validate_instrument(two_exp))
                and P.validate_instrument(dict(SINGLE, legs=[])) != []
                and P.validate_instrument(dict(SINGLE, legs=[dict(SINGLE["legs"][0], side="BUY")])) != []
                and P.validate_instrument(dict(SINGLE, legs=[dict(SINGLE["legs"][0], lots=0)])) != []
                and P.validate_instrument(dict(SINGLE, legs=SINGLE["legs"] * 2)) != [])

    # C13 a spread: net mid signed by side and lots; the legs' spreads summed; one unusable leg suspends the whole
    sp = P.run_session(SPREAD, DAY, [cyc(P, 10, 0, {(24250, "CE"): (50.0, 50.1), (24350, "CE"): (20.0, 20.1)}),
                                     cyc(P, 10, 5, {(24250, "CE"): (50.0, 50.1), (24350, "CE"): (20.2, 20.3)}),
                                     cyc(P, 10, 10, {(24250, "CE"): (50.0, 50.1), (24350, "CE"): (20.3, 20.4)}),
                                     cyc(P, 10, 15, {(24250, "CE"): (50.0, 50.1), (24350, "CE"): (20.3, 21.9)})])
    c["C13"] = (kinds(sp) == ["DETECTED", "MARK", "DEVELOPING", "SUSPENDED_NO_QUOTE"]         # 0.20 = sum of spreads; 0.30 > 0.20
                and sp[0]["facts"]["net_mid"] == Decimal("-30.00") and sp[0]["facts"]["spread"] == Decimal("0.2")
                and sp[2]["facts"]["direction"] == "UP" and sp[2]["facts"]["move"] == Decimal("0.30")
                and sp[3]["facts"]["legs"] == [{"strike": 24350, "opt_type": "CE", "why": "SPREAD_TOO_WIDE"}])

    # C14 every row carries its lineage and the two evidence properties; Readout is made from stored facts only
    r0 = sp[0]
    c["C14"] = (r0["contract"] == "SC-3 v1" and r0["situation_id"] == "I1:2026-11-02" and r0["seq"] == 1
                and r0["prev_seq"] is None and sp[1]["prev_seq"] == 1
                and r0["rule_versions"] == {"usable_quote": "UQ-1", "movement": "MV-1", "readout": "SC3-READOUT-2"}
                and r0["facts"]["price_evidence"] == "INDICATIVE_QUOTE" and r0["facts"]["execution_status"] == "HYPOTHETICAL"
                and r0["facts"]["costs"] == "not provided" and r0["facts"]["run_id"] == "r"
                and "not an executable price" in r0["readout"] and str(r0["facts"]["net_mid"]) in r0["readout"]
                and all(isinstance(r["readout"], str) and r["readout"] for r in sp))

    # C15 coverage disclosure: measured cells give cell, period, denominator and share; unmeasured says so, no figure
    cellrow = {"symbol": "SENSEX", "expiry_rank": 2, "cell": "second expiry, 8+ days, fixed structures",
               "period": "2026-08-24 to 2026-11-30", "denominator": 7854, "numerator": 7122, "share": "90.7", "unit": "formed marks"}
    cd = P.coverage_disclosure
    m = cd("SENSEX", 2, Decimal("0.01"), [cellrow])
    c["C15"] = (cd("NIFTY", 1, Decimal("0.02"), [cellrow]) is None and cd("NIFTY", 2, Decimal("0.04"), [cellrow]) is None
                and m["measured"] is True and m["cells"] == [cellrow] and "15:40" in m["stop_note"]
                and cd("NIFTY", 3, Decimal("0.01"), [cellrow]) == dict(shown=True, measured=False, text="coverage unmeasured",
                                                                       reasons=["expiry later than the second"],
                                                                       stop_note="Figures were measured under the 15:40 stop.")
                and cd("SENSEX", 1, Decimal("0.031"), [cellrow])["text"] == "coverage unmeasured"      # no neighbouring cell offered
                and cd("SENSEX", 1, Decimal("0.03"), [cellrow]) is None
                and cd("NIFTY", 1, Decimal("0.051"), [])["reasons"] == ["leg far from spot"])
    # C17 Readout v2 (ruling S110-C2): the anchor comparison leads; the mechanical state comes after it, never first
    ev, mk = dirs[3], drift[1]                       # a CHANGED row (51.05 -> 50.55, anchor 50.05) and a MARK row
    def before(text, first, second):                 # both present and in this order; a missing phrase is a failed cell, not a crash
        return 0 <= text.find(first) < text.find(second)
    c["C17"] = (before(ev["readout"], "since the anchor at 10:00 (50.05)", "Mechanical state: opposite direction (DOWN)")
                and "net mid 50.55, +0.50 since the anchor" in ev["readout"] and "spot +0.0" in ev["readout"]
                and ev["facts"].get("anchor") == {"cycle_ts": at(10, 0), "net_mid": Decimal("50.05")}
                and "+0.05 since the anchor" in mk["readout"] and "Mechanical state: no resolvable change" in mk["readout"]
                and not any(r["readout"].startswith(("Developing", "Changed", "Mechanical")) for r in dirs)
                and "not a continuously observed move" in ag["readout"]
                and before(ag["readout"], "since the anchor", "observed after a gap"))

    # C18 resuming from stored rows is invisible: step(state_from_rows(rows[:n]), cycle n+1) == row n+1, for every n,
    #     after a JSON round trip (rows come back from the database as text)
    import json
    def resume_ok(inst, cycles):
        cycles = sorted(cycles, key=lambda q: q["cycle_ts"])
        unbroken = [P.to_stored(r) for r in P.run_session(inst, DAY, copy.deepcopy(cycles))]
        folded, stored = 0, []
        for cy in copy.deepcopy(cycles):
            st = P.state_from_rows(inst, DAY, json.loads(json.dumps(stored)))
            r = P.step(st, inst, cy)
            if r is None:
                continue
            if folded >= len(unbroken) or P.to_stored(r) != unbroken[folded]:
                return False
            stored.append(P.to_stored(r))
            folded += 1
        return folded == len(unbroken) and folded > 0
    mixed = [cyc(P, 9, 55, q1(50.0, 50.1)), cyc(P, 10, 0, q1(0, 50.1)), cyc(P, 10, 5, None)] + \
        [cyc(P, 10 + (10 + 5 * i) // 60, (10 + 5 * i) % 60, None if q == "x" else q) for i, q in enumerate(
            [q1(50.0, 50.1), q1(50.5, 50.6), q1(50.52, 50.62), "x", q1(0, 9), q1(50.5, 50.6), q1(51.0, 51.1), q1(50.2, 50.3),
             "x", q1(49.0, 49.1), q1(49.02, 49.12), q1(48.0, 48.1)])] + [cyc(P, 15, 40, q1(48.0, 48.1)), cyc(P, 15, 45, q1(48.0, 48.1))]
    spread_cycles = [cyc(P, 10, 5 * i, {(24250, "CE"): (50.0, 50.1), (24350, "CE"): b}) for i, b in enumerate(
        [(20.0, 20.1), (20.2, 20.3), (20.3, 20.4), (20.3, 21.9), (20.0, 20.1), (19.5, 19.6)])]
    kinds_mixed = set(kinds(P.run_session(SINGLE, DAY, copy.deepcopy(mixed))))
    c["C18"] = (resume_ok(SINGLE, mixed) and resume_ok(SPREAD, spread_cycles) and resume_ok(SINGLE, full)
                and kinds_mixed == {"SUSPENDED_NO_QUOTE", "DETECTED", "DEVELOPING", "MARK", "AFTER_GAP", "CHANGED", "RESOLVED"})
    try:
        P.state_from_rows(SINGLE, DAY, [P.to_stored(r) for r in dirs][1:])
        c["C18"] = False                              # rows with a hole at the start must be refused
    except ValueError:
        pass

    # C16 purity: the package imports only these standard-library names and itself; no clock, no environment call
    allowed = {"__future__", "datetime", "decimal", "typing", "merdian_compute.situations"}
    seen, calls = set(), set()
    for name in ("premium", "readout", "__init__"):
        text = P.__dict__.get("_SRC_FOR_PURITY", SRC["premium"]) if name == "premium" else (PKG / f"{name}.py").read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                seen |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                seen.add(node.module)
            elif isinstance(node, ast.Attribute) and node.attr in ("now", "utcnow", "today", "environ", "getenv"):
                calls.add(node.attr)
    c["C16"] = seen <= allowed and not calls
    return c


MUTANTS = {
    "M1 absolute spread limit ignored": (("    if not (spread <= SPREAD_ABS_MAX or spread <= SPREAD_REL_MAX * mid):",
                                          "    if not (spread <= SPREAD_REL_MAX * mid):"), ["C1"]),
    "M2 a zero bid accepted": (("    if b is None or b <= 0:", "    if b is None or b < 0:"), ["C1"]),
    "M3 a crossed quote accepted": (("    if a < b:", "    if False:"), ["C1"]),
    "M4 float arithmetic for the spread": (("    return x if isinstance(x, Decimal) else Decimal(str(x))",
                                            "    return x if isinstance(x, Decimal) else Decimal(x)"), ["C1"]),
    "M5 a leg priced from a run of another expiry": (("        if leg[\"expiry\"] == run[\"expiry\"]:", "        if True:"), ["C2"]),
    "M6 a missing leg skipped, position still priced": (("            ok = False\n            continue", "            continue"), ["C2"]),
    "M7 cycles before selection are read": (("    if state[\"phase\"] == \"RESOLVED\" or t < inst[\"selected_at\"]:",
                                             "    if state[\"phase\"] == \"RESOLVED\":"), ["C3"]),
    "M8 a later anchor not disclosed": (("\"anchor_later_than_selection\": state[\"pending_no_price\"] > 0,",
                                         "\"anchor_later_than_selection\": False,"), ["C3"]),
    "M9 a move equal to the spread counts": (("    counts = abs(move) > threshold", "    counts = abs(move) >= threshold"), ["C4"]),
    "M10 only the current spread is used": (("    threshold = max(ref[\"spread\"], mark[\"spread\"])", "    threshold = mark[\"spread\"]"), ["C4"]),
    "M11 the narrower spread is used": (("    threshold = max(ref[\"spread\"], mark[\"spread\"])",
                                         "    threshold = min(ref[\"spread\"], mark[\"spread\"])"), ["C4"]),
    "M12 a MARK becomes the reference (drift invisible)": ((
        "    if not counts:\n        return _row(",
        "    if not counts:\n        state[\"ref\"] = {\"seq\": state[\"seq\"] + 1, \"cycle_ts\": t, \"net_mid\": mark[\"net_mid\"], "
        "\"spread\": mark[\"spread\"]}\n        return _row("), ["C5"]),
    "M13 an opposite move still called Developing": (("    elif state[\"direction\"] is None or direction == state[\"direction\"]:",
                                                      "    elif True:"), ["C6"]),
    "M14 a change across a gap called Developing": (("    if gap:\n        kind = \"AFTER_GAP\"", "    if False:\n        kind = \"AFTER_GAP\""), ["C7"]),
    "M15 the gap is not stored": (("        state[\"gap\"].append({\"cycle_ts\": t, \"reason\": mark[\"reason\"]})", "        pass"), ["C7"]),
    "M16 resolved early on a suspension": ((
        "    mark = assemble_mark(inst, cycle.get(\"run\"))\n    if not mark[\"priced\"]:",
        "    mark = assemble_mark(inst, cycle.get(\"run\"))\n    if not mark[\"priced\"] and state[\"phase\"] == \"SUSPENDED\":\n"
        "        state[\"phase\"] = \"RESOLVED\"\n        return _row(state, inst, cycle, \"RESOLVED\", {\"reason\": \"SESSION_ENDED\"})\n"
        "    if not mark[\"priced\"]:"), ["C8"]),
    "M17 marks continue after the contract's stop": (("    elif cycle[\"stop_ts\"] is not None and t >= cycle[\"stop_ts\"]:",
                                                      "    elif False:"), ["C8"]),
    "M18 a suspension carries the last price forward": ((
        "                    {\"reason\": mark[\"reason\"], \"anchor_pending\": pending,",
        "                    {\"net_mid\": (state[\"ref\"] or {}).get(\"net_mid\"), \"reason\": mark[\"reason\"], \"anchor_pending\": pending,"),
        ["C9"]),
    "M19 a cycle folded twice": (("    if state[\"last_cycle_ts\"] is not None and t <= state[\"last_cycle_ts\"]:",
                                  "    if False:"), ["C11"]),
    "M20 two expiries accepted in one instrument": (("    if len({leg.get(\"expiry\") for leg in legs}) > 1:", "    if False:"), ["C12"]),
    "M21 legs' spreads not summed (largest used)": (("        out[\"spread\"] = sum(x[\"lots\"] * (x[\"ask\"] - x[\"bid\"]) for x in legs)",
                                                     "        out[\"spread\"] = max(x[\"lots\"] * (x[\"ask\"] - x[\"bid\"]) for x in legs)"), ["C13"]),
    "M22 the short leg not signed": (("SIDE_SIGN = {\"LONG\": Decimal(1), \"SHORT\": Decimal(-1)}",
                                      "SIDE_SIGN = {\"LONG\": Decimal(1), \"SHORT\": Decimal(1)}"), ["C13"]),
    "M23 a neighbouring cell offered for an unmeasured one": ((
        "    measured = [c for c in cells if c[\"symbol\"] == symbol and c[\"expiry_rank\"] == expiry_rank] if expiry_rank <= 2 else []",
        "    measured = [c for c in cells if c[\"symbol\"] == symbol]"), ["C15"]),
    "M26 the module reads the clock": (("    t: datetime = cycle[\"cycle_ts\"]\n", "    t: datetime = cycle[\"cycle_ts\"] or datetime.now()\n"), ["C16"]),
    "M27 the module imports os": (("from datetime import datetime\n", "from datetime import datetime\nimport os\n"), ["C16"]),
    "M28 resume forgets the direction": (("        state[\"direction\"] = e[\"facts\"].get(\"direction\")\n", ""), ["C18"]),
    "M29 resume forgets the open gap": (("for r in suspended if r[\"seq\"] > after]", "for r in suspended if False]"), ["C18"]),
    "M30 resume takes a MARK as the reference": (("    events = [r for r in rows if _is_reference_kind(r[\"kind\"])]",
                                                 "    events = [r for r in rows if r[\"kind\"] in EVENT_KINDS + (\"MARK\",)]"), ["C18"]),
    "M31 resume forgets the cycles before the anchor": (("sum(1 for r in suspended if r[\"facts\"][\"anchor_pending\"])", "0"), ["C18"]),
    "M32 resume leaves a suspended situation active": (("        state[\"phase\"] = \"SUSPENDED\" if last[\"kind\"] == \"SUSPENDED_NO_QUOTE\" else \"ACTIVE\"",
                                                       "        state[\"phase\"] = \"ACTIVE\""), ["C18"]),
    "M33 the anchor is left out of the facts": (("                  \"anchor\": {\"cycle_ts\": state[\"anchor\"][\"cycle_ts\"], \"net_mid\": state[\"anchor\"][\"net_mid\"]},\n", ""), ["C17"]),
    "M24 SENSEX far-leg limit set to the NIFTY one": ((
        "    far = max_leg_distance > (Decimal(\"0.03\") if symbol == \"SENSEX\" else Decimal(\"0.05\"))",
        "    far = max_leg_distance > Decimal(\"0.05\")"), ["C15"]),
}


def lookahead_mutant(P0):
    """A mutant that cannot be a text edit of one line: `step` peeks at a later cycle. C10 must catch it."""
    src = SRC["premium"].replace(
        "    for c in sorted(cycles, key=lambda c: c[\"cycle_ts\"]):\n        r = step(state, inst, c)",
        "    ordered = sorted(cycles, key=lambda c: c[\"cycle_ts\"])\n"
        "    for i, c in enumerate(ordered):\n"
        "        if c.get(\"run\") is None and i + 1 < len(ordered) and ordered[i + 1].get(\"run\") is not None:\n"
        "            c = dict(c, run=ordered[i + 1][\"run\"])\n"
        "        r = step(state, inst, c)")
    assert src != SRC["premium"]
    return load(src)


def main() -> int:
    P0 = load()
    res = cells(P0)
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught, total = 0, len(MUTANTS) + 1
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC["premium"].count(old) == 1, f"{name}: anchor count {SRC['premium'].count(old)}"
        try:
            r = cells(load(SRC["premium"].replace(old, new)))
            hit = [c for c in named if not r[c]]
        except Exception as e:                      # a mutant that crashes a cell is caught by that crash
            hit = [f"{type(e).__name__}"]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    r = cells(lookahead_mutant(P0))
    hit = [c for c in ("C10",) if not r[c]]
    print(f"M25 a later cycle's run is read for an earlier cycle: named ['C10'] failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
    caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != total:
        print(f"SITUATIONS PREMIUM FAIL (cells failing {bad}; mutants caught {caught}/{total})")
        return 1
    print(f"SITUATIONS PREMIUM PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{total})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
