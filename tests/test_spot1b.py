#!/usr/bin/env python3
"""SPOT-1b: far end against its mirror and against any level at the same distance, on hand-built bars.

Rule 0 -- what each cell would catch:
  B1  the far end is on the wrong side or its distance is measured from the wrong price; touching a level counts as a break
  B2  r uses the candle itself or later candles (rule 0a); an excursion reads a bar inside the candle
  B3  the baseline chance is taken from the wrong side, from another time slot, or is not "share with a larger excursion"
  B4  steps with no memory earn a label (the comparison manufactures an effect)
  B5  a series built so that far ends hold does NOT earn HOLDS BETTER (the comparison cannot see an effect)
  B6  a label is given on one index, or to a cell too small to tell; the section 7 decision ignores the other measure
  B7  closed-through disagrees with SPOT-1's own function, or counts do not reconcile
"""
from __future__ import annotations

import random
import sys
import types
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_spot1 as T  # noqa: E402
import run_spot1 as S  # noqa: E402
import run_spot1b as B  # noqa: E402

SRC = (REPO / "run_spot1b.py").read_text(encoding="utf-8")
MON = T.MON
FAR_END = date(2099, 1, 1)


def weekdays(n):
    out, d = [], MON
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def walk(seed, n_days, hold=False):
    """Five-minute steps with no memory. hold=True: after a full-bodied 75-minute candle its far end is never traded beyond that session."""
    rnd, rows, px = random.Random(seed), [], 1000.0
    for d in weekdays(n_days):
        p, floor, cap, seg = {}, None, None, []
        for k in range(75):
            o = px
            c = o + rnd.gauss(0, 1.0)
            h, l = max(o, c) + abs(rnd.gauss(0, 0.4)), min(o, c) - abs(rnd.gauss(0, 0.4))
            if floor is not None:
                l, c = max(l, floor + 0.01), max(c, floor + 0.02)
                h = max(h, c, o)
            if cap is not None:
                h, c = min(h, cap - 0.01), min(c, cap - 0.02)
                l = min(l, c, o)
            p[k], px = (o, h, l, c), c
            seg.append(p[k])
            if hold and k % 15 == 14:
                so, sc, sh, sl = seg[0][0], seg[-1][3], max(x[1] for x in seg), min(x[2] for x in seg)
                if sh > sl and abs(sc - so) / (sh - sl) >= 0.75:
                    if sc > so:
                        floor = sl if floor is None else max(floor, sl)
                    else:
                        cap = sh if cap is None else min(cap, sh)
                seg = []
        rows += T.day_rows(d, p)
    return rows


def run(M, rows):
    good, dropped, _ = S.sessions_of(rows)
    stream, span, days = S.stream_of(good)
    by_kind, _ = S.candles_of(stream, span, days, dropped, FAR_END)
    return M.study(by_kind, stream, span, days)


def cells(mod=None) -> list:
    M = mod or B
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def b1():
        g = {"o": 100.0, "c": 108.0, "h": 110.0, "l": 96.0, "r": 4.0}
        r = dict(g, o=108.0, c=100.0)
        ok = (M.far_of(g) == ("dn", 3.0) and M.far_of(r) == ("up", 2.5) and not M.broken(3.0, 3.0) and M.broken(3.01, 3.0)
              and not M.broken(B.NEG, 0.0))
        return ok, "green: the low, measured from the close; red: the high; touching is not breaking"
    cell("B1", b1)

    def b2():
        cands = [{"slot": 0, "h": 10.0 if k < 10 else 20.0, "l": 0.0} for k in range(20)] + [{"slot": 0, "h": 500.0, "l": 0.0}, {"slot": 1, "h": 3.0, "l": 0.0},
                                                                                           {"slot": 0, "h": 10.0, "l": 0.0}]
        M.add_refs(cands)
        stream = [(None, 100, 100, 100, 100)] * 3 + [(None, 100, 103, 99, 101), (None, 101, 101, 90, 95), (None, 95, 108, 95, 100)]
        c = {"c": 100.0, "r": 2.0, "b": 4}
        e = M.excursions(c, stream, 4, 6, [{"c": 95.0}, {"c": 100.0}])
        none = M.excursions(c, stream, 4, 6, [])
        try:
            M.excursions(c, stream, 3, 6, [])
            guard = False
        except AssertionError:
            guard = True
        ok = ([x["r"] for x in cands[19:]] == [None, 15.0, None, 20.0] and e["traded"] == {"dn": 5.0, "up": 4.0}
              and e["closed"] == {"dn": 2.5, "up": 0.0} and none["closed"] == {"dn": B.NEG, "up": B.NEG} and guard)
        return ok, "r from the 20 earlier candles of the slot; excursions from bars after the candle"
    cell("B2", b2)

    def b3():
        rows = []
        for n, d in enumerate(weekdays(42)):                      # 20 sessions to build r, then 22 that count
            p = {0: (100, 104, 100, 104), 14: (104, 104, 104, 104)}    # every first candle: green, all body, far end 4 below its close, r = 4
            if n in (23, 24, 25, 30):
                p[20] = (104, 104, 99.0, 104)                     # four sessions trade below the far end later that day
            if n in (26, 27):
                p[20] = (104, 109.0, 104, 104)                    # two go the same distance UP: the mirror, and the wrong side for the baseline
            rows += T.day_rows(d, p)
        cells_, _ = run(M, rows)
        x = cells_[("75m", "same session", "traded", ">=95")]
        ok = x["n"] == 22 and x["far"] == 4 and x["mirror"] == 2 and abs(x["E"] - 22 * 4 / 22) < 1e-9 and x["far_only"] == 4
        return ok, "the chance is the share of all same-slot candles whose excursion on that side is larger: 4 of 22 each"
    cell("B3", b3)

    def b4():
        two = [run(M, walk(seed, 260))[0] for seed in (20261220, 20261221)]
        labs = [M.label([c.get((k, lk, m, "STRONG")) for c in two], comp) for k, lk in M.PRIMARY for m in M.MEASURES for comp in ("A", "B")]
        verdict, _ = M.decision({"a": {"cells": two[0]}, "b": {"cells": two[1]}})
        return "HOLDS BETTER" not in labs and "HOLDS WORSE" not in labs and verdict == "STOPS", f"steps with no memory: {sorted(set(labs))}"
    cell("B4", b4)

    def b5():
        two = [run(M, walk(seed, 260, hold=True))[0] for seed in (20261220, 20261221)]
        key = ("75m", "same session", "traded", "STRONG")
        lab = M.label([c.get(key) for c in two], "B")
        verdict, hits = M.decision({"a": {"cells": two[0]}, "b": {"cells": two[1]}})
        return lab == "HOLDS BETTER" and all(c[key]["far"] == 0 for c in two) and verdict == "CONTINUES", "far ends that hold are seen"
    cell("B5", b5)

    def b6():
        mk = lambda far, E, V, fo=0, mo=0: {"n": 100, "far": far, "mirror": far - fo + mo, "far_only": fo, "mirror_only": mo, "E": E, "V": V}   # noqa: E731
        good, flat, tiny = mk(10, 30.0, 16.0), mk(29, 30.0, 16.0), mk(0, 3.0, 2.7)
        worse = mk(45, 30.0, 16.0)
        key = lambda m: ("75m", "same session", m, "STRONG")                                # noqa: E731
        res = lambda t, c: {"a": {"cells": {key("traded"): t, key("closed"): c}}, "b": {"cells": {key("traded"): t, key("closed"): c}}}   # noqa: E731
        ok = (M.label([good, good], "B") == "HOLDS BETTER" and M.label([good, flat], "B") == "NOT SHOWN" and M.label([good], "B") == "NEEDS BOTH INDICES"
              and M.label([tiny, tiny], "B") == "CANNOT TELL" and M.label([worse, worse], "B") == "HOLDS WORSE"
              and M.label([mk(5, 5.0, 4.0, 1, 16)] * 2, "A") == "HOLDS BETTER" and M.label([mk(5, 5.0, 4.0, 1, 2)] * 2, "A") == "CANNOT TELL"
              and M.decision(res(good, flat))[0] == "CONTINUES" and M.decision(res(good, worse))[0] == "STOPS" and M.decision(res(flat, flat))[0] == "STOPS")
        return ok, "labels need both indices and a cell large enough; the decision needs the other measure on the same side"
    cell("B6", b6)

    def b7():
        cells_, parity = run(M, walk(7, 120))
        res = {"cells": cells_, "parity": parity, "days": [MON], "end_excl": FAR_END}
        ok = all(g for _, g in M.checks(res, 1)) and parity["closed checked"] > 500 and not all(g for _, g in M.checks(res, 2)) and len(M.report(dict(res, symbol="X"))) > 60
        return ok, "closed-through matches SPOT-1 on every candle; counts reconcile; a different session count is caught"
    cell("B7", b7)
    return res


MUTANTS = [
    ("the far end is measured from the open", '        return "dn", (c["c"] - c["l"]) / c["r"]', '        return "dn", (c["o"] - c["l"]) / c["r"]', "B1"),
    ("a red candle's far end is its low", '    return "up", (c["h"] - c["c"]) / c["r"]', '    return "dn", (c["c"] - c["l"]) / c["r"]', "B1"),
    ("touching a level breaks it", "    return exc > d ", "    return exc >= d ", "B1"),
    ("r counts the candle itself", "        m = median(past[-S.SIZE_BACK:]) if len(past) >= S.SIZE_BACK else None", "        m = median((past + [c['h'] - c['l']])[-S.SIZE_BACK:]) if len(past) >= S.SIZE_BACK else None", "B2"),
    ("r ignores the time slot", '        past = seen.setdefault(c["slot"], [])', "        past = seen.setdefault(None, [])", "B2"),
    ("an excursion may start inside the candle", '    assert a >= c["b"], "a look-ahead may not start inside the candle"', "    pass", "B2"),
    ("the baseline is taken from the other side", "            pool = base[(kind, slot, look, m, side)]", "            pool = base[(kind, slot, look, m, OTHER[side])]", "B3"),
    ("the baseline counts smaller excursions", "            p = (len(pool) - bisect_right(pool, d)) / len(pool)", "            p = bisect_right(pool, d) / len(pool)", "B3"),
    ("the expected count is halved", '                x["E"] += p', '                x["E"] += p / 2', "B3"),
    ("the mirror is the far end again", "            far, mir = broken(exc[m][side], d), broken(exc[m][OTHER[side]], d)", "            far, mir = broken(exc[m][side], d), broken(exc[m][side], d)", "B3"),
    ("one index is enough for a label", "    if all(z is not None and z <= -Z for z in zs):", "    if any(z is not None and z <= -Z for z in zs):", "B6"),
    ("a cell too small is called not shown", "    if not all(can_tell(x, comp) for x in xs):", "    if False:", "B6"),
    ("the decision ignores the other measure", ' and all(y is not None and y["far"] < y["E"] for y in ys):', ":", "B6"),
    ("the session count is not compared", '        out.append((f"the same sessions as SPOT-1 ({spot1_sessions})", len(res["days"]) == spot1_sessions))', "        pass", "B7"),
    ("the closed measure reads every later candle", "            out.append((name, a, b, [x for x in closers if c[\"b\"] < x[\"b\"] <= b]))", "            out.append((name, a, b, [x for x in by_kind[\"75m\" if c[\"kind\"] != \"D\" else \"D\"] if x[\"b\"] > c[\"b\"]]))", "B7"),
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
        m = types.ModuleType("run_spot1b_under_test")
        m.__file__ = str(REPO / "run_spot1b.py")
        exec(compile(SRC.replace(old, new), "run_spot1b.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"SPOT1B {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
