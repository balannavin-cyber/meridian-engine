#!/usr/bin/env python3
"""RAND-1: the pure parts on hand-built entries. No file, no network.

Rule 0 -- what each cell would catch:
  Q1  A does not hold MERIDIAN's number of positions, or holds one twice
  Q2  B loses MERIDIAN's side mix or sessions-left mix, holds both sides of one entry, or leaves the sessions-left
  Q3  C leaves MERIDIAN's entries, changes the number of puts, or misses a deal
  Q4  "place" counts ties as beaten, or treats a lower-is-better measure as higher-is-better
  Q5  the same seed gives different draws
"""
from __future__ import annotations

import random
import sys
import types
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_entry_rand as Q  # noqa: E402

SRC = (REPO / "run_entry_rand.py").read_text(encoding="utf-8")
CLS = [{"week": f"w{i}", "sessions_left": str(k), "decision": d} for i, (k, d) in enumerate(
    [(3, "CALL"), (3, "CALL"), (3, "PUT"), (3, "FLAT"), (3, "FLAT"), (3, "FLAT"), (1, "PUT"), (1, "FLAT"), (1, "FLAT"), (1, "FLAT")])]
RES = {(c["week"], c["sessions_left"], s): {"week": c["week"], "rupees": D(i), "exit_ts": i, "stopped": False, "margin_days": D(100000)}
       for i, (c, s) in enumerate((c, s) for c in CLS for s in ("PUT", "CALL"))}


def cells(mod=None) -> list:
    M = mod or Q
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))
    mine = M.meridian_keys(CLS)

    def q1():
        rng = random.Random(1)
        ds = [M.draw_a(rng, len(mine), RES) for _ in range(200)]
        ok = len(mine) == 4 and all(len(d) == 4 and len(set(d)) == 4 and set(d) <= set(RES) for d in ds) and len({tuple(d) for d in ds}) > 50
        return ok, "four distinct baseline positions each time"
    cell("Q1", q1)

    def q2():
        rng = random.Random(2)
        ds = [M.draw_b(rng, CLS, mine) for _ in range(300)]
        want = Counter((m[1], m[2]) for m in mine)
        left = {c["week"]: c["sessions_left"] for c in CLS}
        ok = all(Counter((d[1], d[2]) for d in x) == want and len({d[0] for d in x}) == len(x) and all(left[d[0]] == d[1] for d in x) for x in ds)
        ok = ok and len({tuple(sorted(x)) for x in ds}) > 20 and any(any(d[2] == "PUT" and d[0] not in ("w2", "w6") for d in x) for x in ds)
        return ok, "same calls and puts at each sessions-left, distinct entries of that sessions-left"
    cell("Q2", q2)

    def q3():
        ds = M.deals_c(mine)
        ok = (len(ds) == 6 and all({(d[0], d[1]) for d in x} == {(m[0], m[1]) for m in mine} and sum(d[2] == "PUT" for d in x) == 2 for x in ds)
              and len({tuple(x) for x in ds}) == 6 and mine in ds)
        return ok, "4 entries, 2 puts: six deals, MERIDIAN's own among them"
    cell("Q3", q3)

    def q4():
        ok = (M.place(5, [1, 2, 5, 9], +1) == 50.0 and M.place(5, [1, 2, 5, 9], -1) == 25.0 and M.place(5, [5, 5], +1) == 0.0
              and M.place(D(3), [D(1), None, D(2)], +1) == 100.0 and M.reading(95.0) == "above random" and M.reading(94.9) == "above most random draws"
              and M.reading(79.9) == "not told apart from random")
        return ok, "strictly beaten; lower-is-better reversed; the reading lines at 95 and 80"
    cell("Q4", q4)

    def q5():
        a, b = M.run("X", CLS, RES, draws=50), M.run("X", CLS, RES, draws=50)
        ok = [s["rupees"] for s in a["A"]] == [s["rupees"] for s in b["A"]] and [s["rupees"] for s in a["B"]] == [s["rupees"] for s in b["B"]]
        ok = ok and a["me"]["n"] == 4 and len(a["C"]) == 6
        return ok, "a fixed seed repeats"
    cell("Q5", q5)
    return res


MUTANTS = [
    ("A draws with repeats", "    return rng.sample(sorted(results), n)", "    return [rng.choice(sorted(results)) for _ in range(n)]", "Q1"),
    ("B draws from every entry", 'pool = sorted(c["week"] for c in cls if str(c["sessions_left"]) == k)', 'pool = sorted(c["week"] for c in cls)', "Q2"),
    ("B keeps MERIDIAN's own entries", "        weeks = rng.sample(pool, len(sides))", "        weeks = [m[0] for m in mine if m[1] == k]", "Q2"),
    ("C deals one put too many", "    for puts in itertools.combinations(range(len(mine)), n_put):", "    for puts in itertools.combinations(range(len(mine)), n_put + 1):", "Q3"),
    ("a tie counts as beaten", "if (mine - v) * sign > 0)", "if (mine - v) * sign >= 0)", "Q4"),
    ("the reading line is lowered", 'return "above random" if p >= 95', 'return "above random" if p >= 90', "Q4"),
    ("the seed is not used", '    rng = random.Random(f"{SEED}-{symbol}")', "    rng = random.Random()", "Q5"),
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
        m = types.ModuleType("run_entry_rand_under_test")
        exec(compile(SRC.replace(old, new), "run_entry_rand.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"ENTRY-RAND {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
