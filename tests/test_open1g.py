#!/usr/bin/env python3
"""OPEN-1G: the gamma sign added to the registered OPEN-1 and OPEN-1X entries.

Rule 0 -- what each cell would catch:
  G1  the gap an entry is not (candle's side less other side) over entries; green is read as the call side; a side
      that was not opened is not counted as nothing; D is POS less NEG; "too few" is not under 15 in either state
  G2  the year's gamma bar may be labelled 09:55 or later, or before 09:15; a zero or UNKNOWN is given a state; an
      entry with no state is used or not counted; the sheet is joined on the wrong key; a column is aliased t
  G3  the verdict departs from the definition's table
  G4  the shuffles are not 2,000, not repeatable, or move labels across indices; the 95th percentile is misread
"""
from __future__ import annotations

import re
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_open1g as S  # noqa: E402

SRC = (REPO / "run_open1g.py").read_text(encoding="utf-8")


def pos(r):
    return {"rupees": r}


def ent(day, colour, put, call, week="2025-06-12", left=2):
    return {"day": day, "week": week, "left": left, "colour": colour, "put": None if put is None else pos(put), "call": None if call is None else pos(call)}


def cells(M=S):
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as ex:  # a mutant may raise
            ok, note = False, f"raised {type(ex).__name__}: {ex}"
        res.append((name, bool(ok), note))

    def g1():
        ok = (M.contribution(ent("2025-06-10", "GREEN", 100.0, -40.0)) == 140.0          # green: the put side is the candle's
              and M.contribution(ent("2025-06-10", "RED", 100.0, -40.0)) == -140.0
              and M.contribution(ent("2025-06-10", "GREEN", None, -40.0)) == 40.0        # a side not opened counts as nothing
              and M.contribution(ent("2025-06-10", "RED", 70.0, None)) == -70.0
              and M.contribution(ent("2025-06-10", "NONE", 100.0, 50.0)) is None
              and M.contribution(ent("2025-06-10", "GREEN", None, None)) is None)
        rows = [("NEG", 300.0)] * 15 + [("POS", 100.0)] * 20
        d = M.d_of(rows)
        ok = ok and d["D"] == 200.0 and d["gap"] == {"NEG": 300.0, "POS": 100.0} and d["n"] == {"NEG": 15, "POS": 20} and d["few"] is False
        ok = ok and M.d_of([("NEG", 300.0)] * 14 + [("POS", 100.0)] * 20)["few"] is True
        ok = ok and M.d_of([("NEG", 300.0)] * 20 + [("POS", 100.0)] * 14)["few"] is True
        ok = ok and M.d_of([("NEG", 1.0), ("NEG", 4.0), ("POS", 10.0)])["gap"]["NEG"] == 2.5
        ok = ok and M.d_of([("POS", 1.0)])["D"] is None
        return ok, "contribution by colour; a side not opened; D is NEG less POS; too few under 15"
    cell("G1", g1)

    def g2():
        sql = M.year_sql("NIFTY")
        ok = (not re.search(r"\bas\s+t\b", sql, re.I) and "hist_gamma_metrics" in sql and "symbol = 'NIFTY'" in sql
              and "sign(net_gex)" in sql and "< time '09:55:00'" in sql and ">= time '09:15:00'" in sql
              and "bar_ts desc" in sql and "date '2025-04-01'" in sql and "< date '2026-03-31'" in sql
              and "distinct on (trade_date)" in sql)
        ok = ok and sql.count("net_gex") == 2                                            # only its sign is selected out
        seen = []

        def read(q):
            seen.append(q)
            return [{"day": "2025-06-10", "label": "09:54:59", "sgn": -1}, {"day": "2025-06-11", "label": "09:40:59", "sgn": 1},
                    {"day": "2025-06-12", "label": "09:15:59", "sgn": 0}]
        st = M.year_states("NIFTY", read)
        ok = ok and len(seen) == 1 and st == {"2025-06-10": ("NEG", "09:54:59"), "2025-06-11": ("POS", "09:40:59"), "2025-06-12": ("NONE", "09:15:59")}
        for bad in ("09:55:59", "09:55:00", "10:00:59", "09:14:59"):
            try:
                M.year_states("NIFTY", lambda q, b=bad: [{"day": "2025-06-10", "label": b, "sgn": 1}])
                ok = False
            except RuntimeError:
                pass
        sheet = [{"week": "2026-09-03", "sessions_left": "2", "H1": "NEG"}, {"week": "2026-09-03", "sessions_left": "1", "H1": "POS"},
                 {"week": "2026-09-10", "sessions_left": "2", "H1": "UNKNOWN"}, {"week": "2026-09-10", "sessions_left": "1", "H1": "LATE"}]
        ss = M.sheet_states(sheet)
        ok = ok and ss == {("2026-09-03", 2): "NEG", ("2026-09-03", 1): "POS", ("2026-09-10", 2): "NONE", ("2026-09-10", 1): "NONE"}
        es = [ent("2025-06-10", "GREEN", 10.0, 5.0), ent("2025-06-11", "RED", 10.0, 5.0), ent("2025-06-12", "GREEN", 10.0, 5.0),
              ent("2025-06-13", "GREEN", 10.0, 5.0), ent("2025-06-16", "NONE", 10.0, 5.0)]
        rows, out = M.label_entries(es, lambda e: st.get(e["day"], ("NONE", None))[0])
        ok = ok and [(e["day"], s, c) for e, s, c in rows] == [("2025-06-10", "NEG", 5.0), ("2025-06-11", "POS", -5.0)]
        ok = ok and dict(out) == {"no gamma state": 2, "no colour or no position": 1}
        # the thirteen weeks join on (week, sessions left), not on the day
        w = [ent("2026-09-01", "GREEN", 10.0, 5.0, week="2026-09-03", left=2), ent("2026-09-02", "GREEN", 10.0, 5.0, week="2026-09-03", left=1)]
        full = M.build({"NIFTY": es, "SENSEX": es}, {"NIFTY": w, "SENSEX": w}, {"NIFTY": st, "SENSEX": st}, {"NIFTY": ss, "SENSEX": ss})
        ok = ok and [s for _, s, _ in full["rows"][("13W", "NIFTY")]] == ["NEG", "POS"]
        chk = dict(M.checks(full, {"NIFTY": es, "SENSEX": es}, {"NIFTY": w, "SENSEX": w}, {"NIFTY": st, "SENSEX": st}))
        ok = ok and chk["YEAR NIFTY: every entry is either used or counted as left out"] and chk["YEAR NIFTY: every gamma bar used is labelled from 09:15:00 and before 09:55:00"]
        late = {"2025-06-10": ("NEG", "09:57:59")}
        chk2 = dict(M.checks(full, {"NIFTY": es, "SENSEX": es}, {"NIFTY": w, "SENSEX": w}, {"NIFTY": late, "SENSEX": st}))
        ok = ok and not chk2["YEAR NIFTY: every gamma bar used is labelled from 09:15:00 and before 09:55:00"]
        return ok, "bars closed by 09:55 only; a zero or UNKNOWN has no state; left-out entries counted; the sheet joined on week and sessions left"
    cell("G2", g2)

    def g3():
        def c(d, few=False):
            return {"D": d, "few": few, "n": {}, "gap": {}}
        k = S.CELLS
        mk = lambda ds: {k[i]: (c(*ds[i]) if isinstance(ds[i], tuple) else c(ds[i])) for i in range(4)}
        ok = (M.verdict(mk([1, 1, 1, 1]), 10.0, 5.0) == "SEPARATES"
              and M.verdict(mk([1, 1, 1, 1]), 5.0, 5.0) == "MIXED"                       # at the line is not above it
              and M.verdict(mk([1, 1, 1, 1]), None, 5.0) == "MIXED"
              and M.verdict(mk([1, 1, 1, 0]), 10.0, 5.0) == "MIXED"                      # one cell at zero: not all four, not two against
              and M.verdict(mk([1, 1, 0, -1]), 10.0, 5.0) == "DOES NOT SEPARATE"
              and M.verdict(mk([-1, -1, -1, -1]), 10.0, 5.0) == "DOES NOT SEPARATE"
              and M.verdict(mk([1, 1, 1, (1, True)]), 10.0, 5.0) == "MIXED"              # too few: not above zero for SEPARATES
              and M.verdict(mk([1, 1, (-1, True), (-1, True)]), 10.0, 5.0) == "MIXED"    # too few: not counted against
              and M.verdict(mk([1, -1, (-1, True), -1]), 10.0, 5.0) == "DOES NOT SEPARATE")
        return ok, "the definition's table, with the too-few rule both ways"
    cell("G3", g3)

    def g4():
        a = {"NIFTY": [("NEG", 1000.0)] * 20 + [("POS", 0.0)] * 20, "SENSEX": [("NEG", 7.0)] * 30 + [("POS", 7.0)] * 3}
        s1, s2 = M.shuffled(a), M.shuffled(a)
        ok = len(s1) == M.SHUFFLES == 2000 and s1 == s2 and M.SEED == 20261221 and len(set(s1)) > 5
        # SENSEX keeps 30 NEG and 3 POS in every shuffle: with one index only, the counts by state never change
        one = {"SENSEX": [("NEG", float(i)) for i in range(30)] + [("POS", 100.0 + i) for i in range(3)]}
        tot = sum(c for _, c in one["SENSEX"])
        for d in M.shuffled(one, shuffles=50):
            # D = meanNEG - meanPOS with 30 and 3: recover sumPOS and check it is a sum of three of the values
            sum_pos = (tot / 30.0 - d) / (1 / 3.0 + 1 / 30.0)
            ok = ok and abs(sum_pos - round(sum_pos)) < 1e-6
        # labels stay inside their index: an index whose entries are all NEG contributes only NEG after any shuffle
        b = {"NIFTY": [("NEG", 500.0)] * 20, "SENSEX": [("NEG", 0.0)] * 20 + [("POS", 0.0)] * 20}
        ok = ok and all(abs(d - 250.0) < 1e-9 for d in M.shuffled(b, shuffles=40))
        ok = ok and M.line_of(list(range(1, 101))) == 95 and M.line_of(list(range(1, 2001))) == 1900 and M.line_of([3.0, None, 1.0]) == 3.0 and M.line_of([]) is None
        real = M.d_of(a["NIFTY"] + a["SENSEX"])["D"]
        ok = ok and real > M.line_of(s1)
        return ok, "2,000 repeatable shuffles within each index; the 95th percentile by nearest rank"
    cell("G4", g4)
    return res


MUTANTS = [
    ("green is read as the call side", 'SIDE_OF = {"GREEN": "put", "RED": "call"}', 'SIDE_OF = {"GREEN": "call", "RED": "put"}', "G1"),
    ("the other side is added, not taken away", "    return float(mine) - float(other)", "    return float(mine) + float(other)", "G1"),
    ("an entry with one side missing is dropped", "    if side is None or (e[side] is None and e[OTHER[side]] is None):", "    if side is None or e[side] is None or e[OTHER[side]] is None:", "G1"),
    ("D is POS less NEG", 'g["NEG"] - g["POS"]}', 'g["POS"] - g["NEG"]}', "G1"),
    ("too few is under 10", "MIN_STATE = 15 ", "MIN_STATE = 10 ", "G1"),
    ("too few needs both states thin", "    few = any(len(by[s]) < MIN_STATE for s in STATES)", "    few = all(len(by[s]) < MIN_STATE for s in STATES)", "G1"),
    ("the gap is a total, not an entry's", "    return sum(xs) / len(xs) if xs else None", "    return sum(xs) if xs else None", "G1"),
    ("the 09:55 bar is used", 'LABEL_FROM, LABEL_BEFORE = "09:15:00", "09:55:00"', 'LABEL_FROM, LABEL_BEFORE = "09:15:00", "09:56:00"', "G2"),
    ("the 10:00 bar is used", 'LABEL_FROM, LABEL_BEFORE = "09:15:00", "09:55:00"', 'LABEL_FROM, LABEL_BEFORE = "09:15:00", "10:01:00"', "G2"),
    ("the day's first bar is used", '"order by trade_date, bar_ts desc) g order by day")', '"order by trade_date, bar_ts) g order by day")', "G2"),
    ("a late label is not refused", "        if not (LABEL_FROM <= r[\"label\"] < LABEL_BEFORE):", "        if False:", "G2"),
    ("a zero is positive gamma", '    return "NEG" if sgn == -1 else "POS" if sgn == 1 else "NONE"', '    return "NEG" if sgn == -1 else "POS"', "G2"),
    ("the sign is turned over", '    return "NEG" if sgn == -1 else "POS" if sgn == 1 else "NONE"', '    return "POS" if sgn == -1 else "NEG" if sgn == 1 else "NONE"', "G2"),
    ("UNKNOWN on the sheet is a state", '(r["H1"] if r["H1"] in STATES else "NONE")', 'r["H1"]', "G2"),
    ("an entry with no state is used", "        if st not in STATES:\n            out[\"no gamma state\"] += 1\n            continue\n", "", "G2"),
    ("a left-out entry is not counted", '            out["no gamma state"] += 1\n', "", "G2"),
    ("a column is named t, which the reader's own wrapper uses", "'HH24:MI:SS') as label,", "'HH24:MI:SS') as t,", "G2"),
    ("the gamma value itself leaves the database", "sign(net_gex)::int as sgn from (", "net_gex as sgn from (", "G2"),
    ("separates at the line", "pooled_d > line:", "pooled_d >= line:", "G3"),
    ("separates on three cells", "    if up == len(cells) == 4 and", "    if up >= 3 and", "G3"),
    ("separates without the shuffles", "    if up == len(cells) == 4 and pooled_d is not None and line is not None and pooled_d > line:", "    if up == len(cells) == 4:", "G3"),
    ("one cell against is a failure", "    if down >= 2:", "    if down >= 1:", "G3"),
    ("a thin cell counts against", "    down = sum(1 for c in cells.values() if not c[\"few\"] and c[\"D\"] is not None and c[\"D\"] <= 0)", "    down = sum(1 for c in cells.values() if c[\"D\"] is not None and c[\"D\"] <= 0)", "G3"),
    ("a thin cell counts for", "    up = sum(1 for c in cells.values() if not c[\"few\"] and c[\"D\"] is not None and c[\"D\"] > 0)", "    up = sum(1 for c in cells.values() if c[\"D\"] is not None and c[\"D\"] > 0)", "G3"),
    ("zero counts as above zero", 'c["D"] is not None and c["D"] > 0)\n    down', 'c["D"] is not None and c["D"] >= 0)\n    down', "G3"),
    ("1,000 shuffles", "SHUFFLES, SEED, LINE = 2000, 20261221, 95", "SHUFFLES, SEED, LINE = 1000, 20261221, 95", "G4"),
    ("the line is the 90th percentile", "SHUFFLES, SEED, LINE = 2000, 20261221, 95", "SHUFFLES, SEED, LINE = 2000, 20261221, 90", "G4"),
    ("labels are shuffled across the indices", "            rng.shuffle(states)\n            pooled += list(zip(states, (c for _, c in rows_by_index[sym])))\n        out.append(d_of(pooled)[\"D\"])",
     "            pooled += list(rows_by_index[sym])\n        states = [st for st, _ in pooled]\n        rng.shuffle(states)\n        pooled = list(zip(states, (c for _, c in pooled)))\n        out.append(d_of(pooled)[\"D\"])", "G4"),
    ("the shuffles are not seeded", "    rng, out = random.Random(seed), []", "    rng, out = random.Random(), []", "G4"),
    ("nothing is shuffled", "            rng.shuffle(states)\n", "", "G4"),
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
        mod.__file__ = str(REPO / "run_open1g.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"OPEN1G {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
