#!/usr/bin/env python3
"""S2b: the walk-forward replay with one decision at each close, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  R1  with a rule that never acts, the replay differs from S2a (parity: time, reason and rupees; calm, stop, gap; both sides)
  R2  CLOSE is not filled at the 15:25 checkpoint's own quotes, or is not what stage 1 calls "close now"
  R3  ROLL does not sell the bought leg at its bid and buy the nearer strike at its ask, or the exit sells the wrong leg
  R4  ADD does not keep the bought leg; the orders do not add up to the points
  R5  PREFIX PROPERTY (rule 0a): the facts given to the rule change when only later data changes; the rule is asked
      on expiry day; a fact stored after the decision time is passed in
  R6  a blank 15:25 quote is replaced by another checkpoint
  R7  a second roll is made, or a roll is made with no quote on the nearer strike
  R8  after a roll the stop does not count what the roll cost
  E1  the runner's report does not run, or passes a NONE that differs from S2a
"""
from __future__ import annotations

import contextlib
import io
import importlib
import sys
import types
from datetime import time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import test_s2b_stage2 as T3  # noqa: E402
import run_s1 as R  # noqa: E402
import run_s2a as S2  # noqa: E402
import run_s2b as S  # noqa: E402
import run_s2b_cases as S1C  # noqa: E402
import run_s2b_stage2 as G  # noqa: E402

SRC = (REPO / "merdian_compute" / "situations" / "overnight.py").read_text(encoding="utf-8")
TC, D1, D2, D3 = T1.TC, T1.D1, T1.D2, T1.D3
RATES = dict(TC.RATES)
GAP = T3.GAP
HOLD = lambda f: "HOLD"  # noqa: E731


def load(src: str):
    importlib.import_module("merdian_compute.situations")
    m = types.ModuleType("merdian_compute.situations.overnight_under_test")
    m.__package__ = "merdian_compute.situations"
    exec(compile(src, "overnight.py", "exec"), m.__dict__)
    return m


def first_night(act):
    """A rule that acts once, on the first night it is asked."""
    seen = []

    def decide(f):
        seen.append(f)
        return act if len(seen) == 1 else "HOLD"
    decide.seen = seen
    return decide


def cells(src=None) -> list:
    O = load(src or SRC)
    S.O = O
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def run(p, x, decide, obs=None):
        return S.run_rule(p, x, obs or {}, RATES, decide)

    def r1():
        big = T1.find(D2, time(11, 0), time(12, 0), 2.2, 3.5)
        n = 0
        for spot in (None, T1.fall(D2, time(11, 0), time(12, 0), big), GAP, T1.fall(D3, time(13, 45), time(14, 10), 400)):
            for side in ("PUT", "CALL"):
                p, x, _ = T3.made(G, spot, side)
                a, b = S2.arms_of(p, RATES)["S2a"], run(p, x, HOLD)
                if (a["exit_ts"], a["exit_reason"], a["rupees"]) != (b["exit_ts"], b["exit_reason"], b["rupees"]):
                    return False, f"differs: {side} {a['exit_reason']} {a['rupees']} against {b['exit_reason']} {b['rupees']}"
                n += 1
        return True, f"a rule that never acts equals S2a on {n} positions (calm, stop, gap, expiry afternoon; both sides)"
    cell("R1", r1)

    def r2():
        p, x, ns = T3.made(G, GAP)
        r = run(p, x, first_night("CLOSE"))
        ok = r["exit_ts"] == T1.at(D1, 15, 25) and r["exit_reason"] == "NIGHT_CLOSE" and r["rupees"] == ns[0]["close_now"] and len(r["orders"]) == 4
        return ok, f"closed at 15:25 for {float(r['rupees']):,.0f}, the same as stage 1's close-now"
    cell("R2", r2)

    def quotes(p, x, t):
        row = next(r for r in O.rows_of(p["path"], x["path2"]) if r["ts"] == t)
        return row

    def r3():
        p, x, _ = T3.made(G, GAP)
        r, h = run(p, x, first_night("ROLL")), run(p, x, HOLD)
        q = quotes(p, x, T1.at(D1, 15, 25))
        o = r["orders"]
        ok = (len(o) == 6 and o[2] == {"side": "BUY", "price": q["near"][1] + R.SLIP, "lots": 1} and o[3] == {"side": "SELL", "price": q["long"][0] - R.SLIP, "lots": 1}
              and r["actions"][0] == (T1.at(D1, 15, 25), "ROLL") and r["rupees"] > h["rupees"]
              and o[5]["price"] == quotes(p, x, r["exit_ts"])["near"][0] - R.SLIP
              and r["points"] == sum(v["price"] if v["side"] == "SELL" else -v["price"] for v in o))
        return ok, f"rolled at 15:25; in the gap it ends {float(r['rupees']):,.0f} against {float(h['rupees']):,.0f} held"
    cell("R3", r3)

    def r4():
        p, x, _ = T3.made(G, GAP)
        r = run(p, x, first_night("ADD"))
        o = r["orders"]
        sells_at_exit = [v for v in o[3:] if v["side"] == "SELL"]
        ok = len(o) == 6 and o[2]["side"] == "BUY" and len(sells_at_exit) == 2 and r["actions"][0][1] == "ADD" and r["rupees"] > run(p, x, HOLD)["rupees"]
        return ok, f"added at 15:25 and kept the bought leg: three legs closed at the exit, {float(r['rupees']):,.0f}"
    cell("R4", r4)

    def r5():
        obs = {D1.isoformat(): {"states": {"H1": "POS"}, "decision_ts": T1.at(D1, 15, 16).isoformat(), "r": 0.4},
               D2.isoformat(): {"states": {"H1": "NEG"}, "decision_ts": T1.at(D2, 15, 26).isoformat(), "r": 0.1}}
        a, b = first_night("HOLD"), first_night("HOLD")
        p, x, _ = T3.made(G)
        run(p, x, a, obs)
        p2, x2, _ = T3.made(G, GAP)
        run(p2, x2, b, obs)
        fa, fb = a.seen[0], b.seen[0]
        ok = (fa == fb and fa["ts"] == T1.at(D1, 15, 25) and fa["H1"] == "POS" and fa["left"] == 2 and fa["near_before"] == 0
              and [f["ts"].date() for f in a.seen] == [D1, D2] and "H1" not in a.seen[1] and a.seen[1]["left"] == 1 and len(b.seen) == 1)
        return ok, "the facts at the D1 close are the same whatever D2 does; never asked on expiry day; a reading stored at 15:26 is not passed"
    cell("R5", r5)

    def r6():
        pl, _, _ = T1.setup()
        p, x, _ = T3.made(G)
        p = dict(p, path=[row if not row[0].startswith(T1.at(D1, 15, 25).isoformat()) else [row[0], 1, None, None, row[4], row[5], row[6]] for row in p["path"]])
        d = first_night("CLOSE")
        r = run(p, x, d)
        return [f["ts"] for f in d.seen][0] == T1.at(D2, 15, 25) and r["exit_ts"] == T1.at(D2, 15, 25), "blank 15:25 on D1: no decision that night; the first is D2"
    cell("R6", r6)

    def r7():
        p, x, _ = T3.made(G)
        r = run(p, x, lambda f: "ROLL")
        bare = run(p, dict(x, path2=[]), lambda f: "ROLL")
        ok = ([a for _, a in r["actions"]] == ["ROLL", "ROLL NOT POSSIBLE"] and len(r["orders"]) == 6
              and [a for _, a in bare["actions"]] == ["ROLL NOT POSSIBLE"] * 2 and bare["rupees"] == run(p, x, HOLD)["rupees"])
        return ok, "one roll in a position's life; no quote on the nearer strike, no roll"
    cell("R7", r7)

    def r8():
        # by hand: credit 6. Rolled at 15:25 for 6 - 3 = 3, so 3 of the credit is left. Next morning the sold leg
        # costs 13 and the nearer strike fetches 4: loss 13 - 4 - 3 = 6, the stop. Unchanged: 13 - 3 - 6 = 4, no stop.
        def row(t, short, long_, near):
            return {"ts": t, "short": short, "long": long_, "near": near, "spot": Dec(20000)}
        q = lambda b, a: (Dec(b), Dec(a))  # noqa: E731
        rows = [row(T1.at(D1, 10, 0), q(10, 11), q(3, 4), q(5, 6)), row(T1.at(D1, 15, 25), q(10, 11), q(3, 4), q(5, 6)),
                row(T1.at(D2, 10, 0), q(12, 13), q(3, 4), q(4, 5)), row(T1.at(D3, 13, 30), q(1, 2), q("0.5", 1), q("0.5", 1))]
        args = ("PUT", Dec(19800), T1.at(D1, 10, 0), T1.at(D1, 10, 30), T1.at(D3, 13, 30), T1.at(D3, 15, 25), D3, [D1, D2, D3])
        h = O.replay(rows, *args, HOLD, Dec(0))
        r = O.replay(rows, *args, first_night("ROLL"), Dec(0))
        ok = (h["exit_reason"] == "PLANNED_EXIT" and r["exit_reason"] == "RISK_EXIT" and r["exit_ts"] == T1.at(D2, 10, 0)
              and r["points"] == Dec(10) - 4 - 6 + 3 - 13 + 4 and h["points"] == Dec(10) - 4 - 2 + Dec("0.5"))
        return ok, f"worked example: unchanged it is held to the planned close; rolled it stops next morning, {r['points']} points"
    cell("R8", r8)

    def e1():
        p, x, _ = T3.made(G, GAP)
        store = {"weeks": 1, "positions": [p]}
        arms = S2.arms_of(p, RATES)
        S.RULES["T_CLOSE"] = first_night("CLOSE")
        row = {"p": p, "S0": dict(arms["S0"], actions=[]), "S2a": arms["S2a"], "NONE": run(p, x, HOLD), "T_CLOSE": run(p, x, S.RULES.pop("T_CLOSE"))}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            out = S.report("TEST", store, [row], ["NONE", "T_CLOSE"])
            bad = S.report("TEST", store, [dict(row, NONE=row["T_CLOSE"])], ["NONE"])
        t = buf.getvalue()
        return "positions where NONE differs from S2a: 0 of 1" in t and "\n3. T_CLOSE less NONE" in t and out["ok"] is False and bad["ok"] is False and "differs from S2a: 1 of 1" in t, "report runs; a NONE that differs from S2a is caught"
    cell("E1", e1)
    return res


MUTANTS = [
    ("the decision is taken at 15:30", "DECIDE_AT = (15, 25)", "DECIDE_AT = (15, 30)", "R2"),
    ("the roll sells the bought leg at its ask", 'out["orders"].append({"side": "SELL", "price": r["long"][0] - s, "lots": 1})', 'out["orders"].append({"side": "SELL", "price": r["long"][1] - s, "lots": 1})', "R3"),
    ("after a roll the old leg is sold at the exit", '                        held = ["near"]\n', '                        held = ["long"]\n', "R3"),
    ("a second roll is allowed", "                    acted = True\n", "                    acted = False\n", "R7"),
    ("the stop ignores what the roll cost", "                    net -= r[\"near\"][1]\n", "", "R8"),
    ("the stop is twice as far", "if loss >= (m - 1) * credit:", "if loss >= m * credit:", "R1"),
    ("an add drops the bought leg", '                        held = ["long", "near"]\n', '                        held = ["near"]\n', "R4"),
]


def main() -> int:
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, old, new, cell in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC.count(old)}")
            continue
        got = {n: ok for n, ok, _ in cells(SRC.replace(old, new))}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"S2B {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
