#!/usr/bin/env python3
"""ENTRY-1 classification (principles v0.3): hand-built entries, no file, no network.

Rule 0 -- what each cell would catch:
  A1  a family votes wrongly: price with the range against it; a closing futures case without basis; a build against basis
  A2  one family alone makes a lean; opposite families are not CONTESTED
  A3  a lean overturned by 09:50 is still traded; a lean is overturned by the close alone
  A4  a missing reading has the wrong outcome (section 2 table), or implied below realised is traded
  A5  the premium test uses later entries, another sessions-left, or the wrong side; UNTESTED is read as THIN or RICH
  A6  a put spread is sold into a DOWN lean, or a call spread into an UP lean
  A7  the module names or opens a result
"""
from __future__ import annotations

import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_entry_apply as A  # noqa: E402

SRC = (REPO / "run_entry_apply.py").read_text(encoding="utf-8")


def E(n, **k):
    """A DOWN lean by price and breadth, standing, implied above realised, positive gamma, quotes on both sides."""
    r = {"symbol": "X", "week": f"w{n}", "entry_day": f"2026-09-{n:02d}", "entry_ts": f"2026-09-{n:02d}T10:00:00+05:30", "sessions_left": "3",
         "read_ts": "t", "H1": "POS", "H6": "UNKNOWN", "H10": "ABOVE", "ret_5d_pct": "-1.0", "range_pos_10d": "0.2", "gap_pct": "-0.2",
         "since_open_pct": "-0.1", "fut_state": "UNKNOWN", "breadth_regime": "BEARISH", "put_credit_pct_width": "10", "call_credit_pct_width": "10"}
    r.update({a: (None if b is None else str(b)) for a, b in k.items()})
    return r


def cells(mod=None) -> list:
    M = mod or A
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def one(**k):
        return M.classify([E(1, **k)])[0]

    def a1():
        p, f = M.price_family, M.positioning_family
        ok = (p(E(1)) == "DOWN" and p(E(1, range_pos_10d=0.9)) == "NONE" and p(E(1, ret_5d_pct=1, range_pos_10d=0.9)) == "UP"
              and p(E(1, ret_5d_pct=1, range_pos_10d=0.1)) == "NONE" and p(E(1, range_pos_10d="")) == "NONE" and p(E(1, ret_5d_pct="")) == "NONE"
              and f(E(1, fut_state="SHORT_BUILD")) == "DOWN" and f(E(1, fut_state="SHORT_BUILD", H6="RISING")) == "NONE"
              and f(E(1, fut_state="LONG_BUILD", H6="RISING")) == "UP" and f(E(1, fut_state="LONG_BUILD", H6="FALLING")) == "NONE"
              and f(E(1, fut_state="LONG_UNWIND")) == "NONE" and f(E(1, fut_state="LONG_UNWIND", H6="FALLING")) == "DOWN"
              and f(E(1, fut_state="SHORT_COVER", H6="RISING")) == "UP" and f(E(1, fut_state="SHORT_COVER", H6="FALLING")) == "NONE"
              and M.participation_family(E(1, breadth_regime="NEUTRAL")) == "NONE")
        return ok, "price needs the range not against it; builds count alone, closing cases only with basis"
    cell("A1", a1)

    def a2():
        ok = (M.lean_of(["DOWN", "NONE", "NONE"]) == "NO_LEAN" and M.lean_of(["DOWN", "DOWN", "NONE"]) == "DOWN"
              and M.lean_of(["DOWN", "DOWN", "UP"]) == "CONTESTED" and M.lean_of(["UP", "NONE", "UP"]) == "UP"
              and one(breadth_regime="NEUTRAL")["reason"] == "no lean" and one(breadth_regime="BULLISH")["reason"] == "contested")
        return ok, "two families the same way, the third not opposite"
    cell("A2", a2)

    def a3():
        ok = (one()["decision"] == "CALL" and one(gap_pct=0.3, since_open_pct=0.2)["reason"] == "contested"
              and one(gap_pct=0.3, since_open_pct=-0.2)["decision"] == "CALL" and one(gap_pct=-0.3, since_open_pct=0.4)["decision"] == "CALL"
              and M.standing("UP", -0.1, -0.1) == "OVERTURNED" and M.standing("UP", -0.1, 0.1) == "STANDING")
        return ok, "overturned only when above the previous close AND above the day's first price"
    cell("A3", a3)

    def a4():
        ok = (one(H1="LEFT OUT")["reason"] == "cannot read" and one(read_ts="")["reason"] == "cannot read"
              and one(gap_pct="")["reason"] == "cannot read" and one(since_open_pct="")["reason"] == "cannot read"
              and one(H10="UNKNOWN")["reason"] == "cannot read" and one(H10="BELOW")["reason"] == "not paid"
              and one(H1="UNKNOWN")["decision"] == "CALL" and one(H1="UNKNOWN")["gamma_flag"] == "gamma unknown"
              and one(H1="NEG")["gamma_flag"] == "negative gamma" and one(call_credit_pct_width="")["reason"] == "cannot read"
              and one(put_credit_pct_width="")["decision"] == "CALL")
        return ok, "each missing reading has its one outcome; gamma missing is allowed and marked"
    cell("A4", a4)

    def a5():
        hist = [E(1, call_credit_pct_width=8), E(2, call_credit_pct_width=12), E(3, call_credit_pct_width=10)]
        def last(rows):
            return M.classify(rows)[-1]
        ok = (last(hist[:2] + [E(4)])["premium_test"] == "UNTESTED" and last(hist[:2] + [E(4)])["decision"] == "CALL"
              and last(hist + [E(4, call_credit_pct_width=10)])["premium_test"] == "RICH"
              and last(hist + [E(4, call_credit_pct_width=9.9)])["reason"] == "premium thin"
              and last(hist + [E(4, call_credit_pct_width=9.9), E(5, call_credit_pct_width=1)])["premium_test"] == "THIN"   # row 5 judged on rows 1-4
              and M.classify(hist + [E(4, call_credit_pct_width=9.9), E(5, call_credit_pct_width=1)])[3]["premium_test"] == "THIN"   # row 4 never sees row 5
              and last([E(1, sessions_left=1), E(2, sessions_left=1), E(3, sessions_left=1), E(4, call_credit_pct_width=1)])["premium_test"] == "UNTESTED"
              and last([E(n, put_credit_pct_width=50, call_credit_pct_width=8) for n in (1, 2, 3)] + [E(4, call_credit_pct_width=9)])["premium_test"] == "RICH"
              and last([E(n, breadth_regime="NEUTRAL", call_credit_pct_width=20) for n in (1, 2, 3)] + [E(4)])["premium_test"] == "THIN")  # untaken entries count
        return ok, "earlier entries only, same sessions left, the lean-aligned side, all baseline entries"
    cell("A5", a5)

    def a6():
        up = one(ret_5d_pct=1, range_pos_10d=0.8, breadth_regime="BULLISH", gap_pct=0.1, since_open_pct=0.1)
        ok = up["decision"] == "PUT" and up["premium_side"] == "PUT" and one()["decision"] == "CALL" and one()["premium_side"] == "CALL"
        return ok, "calls on a DOWN lean, puts on an UP lean"
    cell("A6", a6)

    def a7():
        src = Path(M.__file__).read_text(encoding="utf-8")
        ok = not any(w in src for w in ("S1-paths", "S2B2", "import run_s", "rupees", "pnl")) and set(M.CLASS) >= {"decision", "reason"}
        return ok, "the classifier opens the evidence sheet only"
    cell("A7", a7)
    return res


MUTANTS = [
    ("the range is ignored by the price family", "    if r < 0 and p <= 2 / 3:", "    if r < 0:", "A1"),
    ("long unwinding counts without basis", '        return "DOWN" if b == "FALLING" else "NONE"', '        return "DOWN"', "A1"),
    ("one family makes a lean", 'return "UP" if up >= 2 else "DOWN" if down >= 2 else "NO_LEAN"', 'return "UP" if up >= 1 else "DOWN" if down >= 1 else "NO_LEAN"', "A2"),
    ("opposite families are not contested", '    if up and down:\n        return "CONTESTED"\n', "", "A2"),
    ("a lean is overturned by the close alone", '    if lean == "DOWN" and vs_close > 0 and since_open > 0:', '    if lean == "DOWN" and vs_close > 0:', "A3"),
    ("implied below realised is traded", '        if row["H10"] == "BELOW":', '        if row["H10"] == "NEVER":', "A4"),
    ("the premium test sees later entries", "        earlier = [x for x in rows[:i] if x[\"entry_ts\"] < row[\"entry_ts\"]]", "        earlier = [x for x in rows if x is not row]", "A5"),
    ("sessions left are pooled", 'if x["sessions_left"] == row["sessions_left"] and num(x.get(col)) is not None]', 'if num(x.get(col)) is not None]', "A5"),
    ("untested is read as thin", '        return "UNTESTED", len(past)', '        return "THIN", len(past)', "A5"),
    ("puts are sold into a DOWN lean", 'side = "call" if c["lean"] == "DOWN" else "put"', 'side = "put" if c["lean"] == "DOWN" else "call"', "A6"),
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
        m = types.ModuleType("run_entry_apply_under_test")
        m.__file__ = str(REPO / "run_entry_apply.py")
        exec(compile(SRC.replace(old, new), "run_entry_apply.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"ENTRY-APPLY {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
