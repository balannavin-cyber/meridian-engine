#!/usr/bin/env python3
"""OPEN-1: the first 45 minutes as the choice of side.

Rule 0 -- what each cell would catch:
  O1  the candle uses a snapshot from 10:00 or later, or before 09:15; a thin window gets a colour; strong is mis-set
  O2  green sells calls; the mirror is not the other side; a NONE entry trades; measures are mis-summed
  O3  the random draws do not keep the number of puts, are not reproducible, or the place counts ties as wins
  O4  an entry is lost in the build; ENTRY-1's positions are set against the candle wrongly; a check cannot fail
"""
from __future__ import annotations

import sys
import types
from datetime import datetime, time, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_open1 as S  # noqa: E402

SRC = (REPO / "run_open1.py").read_text(encoding="utf-8")
TC = T1.TC


def pos(side, rupees, week="w1", stopped=False):
    return {"week": week, "left": 2, "side": side, "rupees": float(rupees), "stopped": stopped}


def ent(colour, put, call, week="w1", strong=False):
    return {"week": week, "left": 2, "colour": colour, "strong": strong, "PUT": None if put is None else pos("PUT", put, week), "CALL": None if call is None else pos("CALL", call, week)}


def minute(h, m):
    return time(h, m)


def cells(mod=None) -> list:
    M = mod or S
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def o1():
        up = [(minute(9, 15 + k) if k < 45 else minute(10, k - 45), 100.0 + k) for k in range(45)]
        trap = up + [(minute(10, 0), 0.0), (minute(9, 14), 500.0)]            # a crash at 10:00 and a spike at 09:14 must not be seen
        weak = [(minute(9, 15 + k), 100.0 + (20 if k == 10 else -20 if k == 20 else 0) + k * 0.1) for k in range(45)]
        ok = (M.candle_of(up) == {"colour": "GREEN", "strong": True, "n": 45} and M.candle_of(trap) == {"colour": "GREEN", "strong": True, "n": 45}
              and M.candle_of([(t, -v) for t, v in up])["colour"] == "RED" and M.candle_of(up[:29])["colour"] == "NONE" and M.candle_of(up[:30])["colour"] == "GREEN"
              and M.candle_of([(t, 5.0) for t, _ in up])["colour"] == "NONE" and M.candle_of(weak) == {"colour": "GREEN", "strong": False, "n": 45}
              and M.candle_of([])["colour"] == "NONE")
        return ok, "only 09:15 to before 10:00; 30 snapshots or no colour; strong is a body of three quarters of the range"
    cell("O1", o1)

    def o2():
        es = [ent("GREEN", 100, -300, "w1", strong=True), ent("RED", -500, 200, "w1"), ent("NONE", 900, 900, "w2"), ent("GREEN", -50, 40, "w2"), ent("RED", 10, None, "w3")]
        a = M.arms_of(es)
        m = M.measures(a["OPEN-SIDE"])
        ok = ([p["rupees"] for p in a["OPEN-SIDE"]] == [100.0, 200.0, -50.0] and [p["rupees"] for p in a["MIRROR"]] == [-300.0, -500.0, 40.0, 10.0]
              and [p["rupees"] for p in a["STRONG"]] == [100.0] and len(a["BOTH"]) == 9
              and m == {"n": 3, "rupees": 250.0, "wins": 2, "stops": 0, "losses": -50.0, "worst_week": -50.0, "per_position": 250.0 / 3, "puts": 2}
              and M.measures([pos("PUT", -5, "a", True), pos("CALL", -7, "a", True), pos("PUT", 3, "b")])["worst_week"] == -12.0
              and M.measures([pos("PUT", -5, "a", True), pos("CALL", -7, "a", True)])["stops"] == 2 and M.measures([])["per_position"] is None
              and M.weeks_better(a["OPEN-SIDE"], a["MIRROR"], ["w1", "w2", "w3", "w4"]) == 1 and M.weeks_better(a["MIRROR"], a["OPEN-SIDE"], ["w1", "w2", "w3", "w4"]) == 2)
        return ok, "green sells the put spread, red the call spread, none nothing; the mirror is the other side; weeks compared one by one"
    cell("O2", o2)

    def o3():
        es = [ent("GREEN", 10 * i, -10 * i) for i in range(1, 7)] + [ent("RED", -1, 7), ent("RED", -2, 9), ent("NONE", 999, 999), ent("GREEN", 5, None)]
        d1, d2, d3 = M.random_sides(es, 300, 5), M.random_sides(es, 300, 5), M.random_sides(es, 300, 6)
        vals = {x[0] for x in d1}
        best = sum(10 * i for i in range(1, 7)) + 16 + 5
        ok = (d1 == d2 and d1 != d3 and len(d1) == 300 and max(vals) == best and len(vals) > 5 and all((x[0] - 5 - 16) % 1 == 0 for x in d1)
              and all(x[1] <= 0 for x in d1) and M.place(best, [x[0] for x in d1]) < 100.0 and M.place(best + 1, [x[0] for x in d1]) == 100.0
              and M.place(5.0, [1.0, 5.0, 9.0, 3.0]) == 50.0 and M.place(1.0, []) is None
              and [M.reading(x) for x in (95.0, 94.9, 80.0, 79.9, None)] == ["above random", "above most random draws", "above most random draws", "not told apart from random", "none"])
        # the number of put spreads is kept: with 6 puts of 8 free entries, no draw can hold 8 puts (which alone gives 210 - 3 + 5)
        ok = ok and (210 - 3 + 5) not in vals and min(vals) >= -(60 + 50 + 40 + 30) - 3 + 5 + 30 - 100
        return ok, "the draws keep the number of put spreads and are reproducible; a tie is not a win; the reading lines are 95 and 80"
    cell("O3", o3)

    def o4():
        pl, cl, cyc = T1.setup()
        store = {"positions": [T2.pos(pl, cyc, method="WALL"), T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], "rates": [[k[0], k[1], v] for k, v in TC.RATES.items()]}
        cls = [{"week": TC.EXP, "sessions_left": "2", "decision": "CALL"}, {"week": TC.EXP, "sessions_left": "1", "decision": "PUT"}, {"week": "x", "sessions_left": "2", "decision": "FLAT"}]
        asked = []

        def read(sql, fall=False):
            asked.append(sql)
            if "market_spot_snapshots" not in sql or str(TC.D1) not in sql and "2026-08-24" not in sql:
                return []
            base = datetime(TC.D1.year, TC.D1.month, TC.D1.day, 9, 15, tzinfo=T1.IST)
            return ([{"ts": (base + timedelta(minutes=k)).isoformat(), "spot": 20000.0 + (-k if fall else k)} for k in range(45)]
                    + [{"ts": (base + timedelta(minutes=45)).isoformat(), "spot": 1.0 if not fall else 99999.0}])
        import run_x1_put_wall as X1
        oldw, X1.WINDOW_END["NIFTY"] = X1.WINDOW_END["NIFTY"], (TC.D3 + timedelta(days=1)).isoformat()
        try:
            r = M.build("NIFTY", store, cls, read=read)
            r2 = M.build("NIFTY", store, cls, read=lambda q: read(q, fall=True))
            r0 = M.build("NIFTY", store, cls, read=lambda q: [])
        finally:
            X1.WINDOW_END["NIFTY"] = oldw
        e = r["entries"][0]
        rnd = {"NIFTY": M.random_sides(r["entries"], 50, 1)}
        chk = dict(M.checks({"NIFTY": r}, rnd))
        rep = "\n".join(M.report({"NIFTY": r}, rnd))
        ok = (len(r["entries"]) == 1 and e["colour"] == "GREEN" and e["PUT"] is not None and e["CALL"] is not None and len(r["lives"]) == 2
              and [p["side"] for p in r["arms"]["OPEN-SIDE"]] == ["PUT"] and [p["side"] for p in r["arms"]["MIRROR"]] == ["CALL"]
              and r2["entries"][0]["colour"] == "RED" and [p["side"] for p in r2["arms"]["OPEN-SIDE"]] == ["CALL"] and r0["entries"][0]["colour"] == "NONE" and r0["arms"]["OPEN-SIDE"] == []
              and [p["candle"] for p in r["with_entry"]] == ["OPPOSES"] and [p["candle"] for p in r2["with_entry"]] == ["AGREES"] and [p["candle"] for p in r0["with_entry"]] == ["NONE"]
              and r["with_entry"][0]["side"] == "CALL" and all("market_spot_snapshots" in q and "10:00" in q and "09:15" in q for q in asked)
              and chk["NIFTY: OPEN-SIDE and MIRROR together are every position at an entry with a colour"] and not chk["NIFTY: 92 positions at 46 entries, and their totals by side equal stage 0's record"]
              and not dict(M.checks({"NIFTY": r0}, rnd))["NIFTY: OPEN-SIDE and MIRROR together are every position at an entry with a colour"]
              and not chk[f"NIFTY: {M.DRAWS:,} random draws"] and "20000" not in rep.replace("20,000", "") and "ENTRY-1 took" in rep and '"spot"' not in M.evidence({"NIFTY": r}))
        return ok, "one entry with both sides; the candle decides the side; ENTRY-1's side set against it; no level stored; the checks can fail"
    cell("O4", o4)
    return res


MUTANTS = [
    ("the 10:00 snapshot is in the candle", "    xs = [v for t, v in sorted(points) if T0 <= t < T1]", "    xs = [v for t, v in sorted(points) if T0 <= t <= T1]", "O1"),
    ("snapshots before 09:15 are in the candle", "    xs = [v for t, v in sorted(points) if T0 <= t < T1]", "    xs = [v for t, v in sorted(points) if t < T1]", "O1"),
    ("29 snapshots make a candle", "MIN_POINTS = 30", "MIN_POINTS = 29", "O1"),
    ("every candle is strong", "STRONG_SHARE = 0.75", "STRONG_SHARE = 0.0", "O1"),
    ("green sells the call spread", 'SIDE_OF = {"GREEN": "PUT", "RED": "CALL"}', 'SIDE_OF = {"GREEN": "CALL", "RED": "PUT"}', "O2"),
    ("the mirror is the same side", "        if e[OTHER[side]] is not None:\n            out[\"MIRROR\"].append(e[OTHER[side]])", "        if e[side] is not None:\n            out[\"MIRROR\"].append(e[side])", "O2"),
    ("the sum of losses counts wins", '"losses": sum(p["rupees"] for p in ps if p["rupees"] < 0),', '"losses": sum(p["rupees"] for p in ps),', "O2"),
    ("the worst week is the worst position", '"worst_week": min(by_week.values()) if by_week else 0.0,', '"worst_week": min((p["rupees"] for p in ps), default=0.0),', "O2"),
    ("a tied week counts as better", "    return sum(wa[w] > wb[w] for w in weeks)", "    return sum(wa[w] >= wb[w] for w in weeks)", "O2"),
    ("the draws do not keep the number of puts", "        puts = set(rng.sample(idx, k))", "        puts = {i for i in idx if rng.random() < 0.5}", "O3"),
    ("the seed is ignored", "    rng, out, idx = random.Random(seed), [], list(range(len(free)))", "    rng, out, idx = random.Random(), [], list(range(len(free)))", "O3"),
    ("a tie counts as beaten", "    return 100.0 * sum(mine > x for x in others) / len(others) if others else None", "    return 100.0 * sum(mine >= x for x in others) / len(others) if others else None", "O3"),
    ("the top line is 90", 'return "none" if p is None else "above random" if p >= 95 else', 'return "none" if p is None else "above random" if p >= 90 else', "O3"),
    ("ENTRY-1's side is not set against the candle", 'candle="NONE" if fav is None else "AGREES" if fav == d else "OPPOSES"))', 'candle="NONE" if fav is None else "AGREES"))', "O4"),
    ("wall positions are entries too", '        if p["method"] != "DELTA-0.30":\n            continue\n        L = PM.life(p, rates)', "        L = PM.life(p, rates)", "O4"),
    ("the whole day is read", "\"and (ts at time zone 'Asia/Kolkata')::time >= time '09:15' and (ts at time zone 'Asia/Kolkata')::time < time '10:00'\"", '""', "O4"),
]


def main() -> int:
    base = cells()
    for name, ok, note in base:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for label, old, new, cell_name in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  BAD MUTANT (anchor count {SRC.count(old)}): {label}")
            continue
        mod = types.ModuleType("mutant")
        mod.__file__ = str(REPO / "run_open1.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"OPEN1 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
