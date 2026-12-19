#!/usr/bin/env python3
"""ENTRY-1 evidence sheet: its pure parts. No network.

Rule 0 -- what each cell would catch:
  S1  a price fact uses the entry day's own session, or the wrong sessions
  S2  the premium facts are not the entry checkpoint's own quotes, or the call's distance has the put's sign
  S3  a reading stored after the entry time is shown (rule 0a); a defect day's reading is shown
  S4  the sheet carries an outcome column, or a row carries a key the sheet does not list
  S5  two positions of one entry make two entries; entries are not in time order
  S6  a futures case is named wrongly (longs leaving read as fresh shorts), or its raw changes are lost
"""
from __future__ import annotations

import sys
import types
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_entry_sheet as S  # noqa: E402

SRC = (REPO / "run_entry_sheet.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))


def cells(mod=None) -> list:
    M = mod or S
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def s1():
        past = [[(None, 100.0 + i), (None, 101.0 + i)] for i in range(10)]          # closes 101 .. 110, range 100 .. 110
        f = M.price_facts(112.0, past)
        ok = (abs(f["ret_5d_pct"] - (110 / 105 - 1) * 100) < 1e-9 and abs(f["ret_1d_pct"] - (110 / 109 - 1) * 100) < 1e-9
              and abs(f["gap_pct"] - (112 / 110 - 1) * 100) < 1e-9 and abs(f["range_pos_10d"] - 1.2) < 1e-9
              and M.price_facts(112.0, past[:4])["ret_5d_pct"] is None and M.price_facts(112.0, past[:9])["range_pos_10d"] is None)
        return ok, "five-session and one-session returns, the gap and the 10-session range use completed sessions only"
    cell("S1", s1)

    def s2():
        pl, cl, cyc = T1.setup()
        p, c = T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")
        f, g = M.premium_facts(p), M.premium_facts(c)
        first = p["path"][0]
        ok = (f["credit"] == Dec(str(first[2])) - Dec(str(first[5])) and f["dist_pct"] > 0 and g["dist_pct"] > 0
              and abs(f["credit_pct_width"] - float(f["credit"] / f["width"] * 100)) < 1e-9
              and M.premium_facts(dict(p, path=p["path"][1:])) == {})
        return ok, f"put {float(f['credit']):.1f} on {float(f['width']):.0f} wide, {f['dist_pct']:.2f} % away; call {g['dist_pct']:.2f} % away; no entry row, no facts"
    cell("S2", s2)

    def s3():
        e = "2026-09-01T10:00:00+05:30"
        ok = (M.reading({"states": {"H1": "POS"}}, "H1", "2026-09-01T09:55:00+05:30", e) == "POS"
              and M.reading({"states": {"H1": "POS"}}, "H1", "2026-09-01T10:00:00+05:30", e) == "POS"
              and M.reading({"states": {"H1": "POS"}}, "H1", "2026-09-01T10:00:01+05:30", e) == "LATE"
              and M.reading({"left_out": [6]}, "H1", None, e) == "LEFT OUT" and M.reading({}, "H1", None, e) == "MISSING"
              and M.reading({"states": {}}, "H1", "2026-09-01T09:55:00+05:30", e) == "MISSING")
        return ok, "stored by 10:00 is shown; one second later is LATE; a defect day is LEFT OUT"
    cell("S3", s3)

    def s4():
        pl, cl, cyc = T1.setup()
        pos = [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")]
        e = M.entries_of(pos)[0]
        key = f"{e['week']}|{e['left']}"
        obs = {key: {"states": {"H1": "NEG", "B_RET5": "DOWN"}, "decision_ts": e["entry_ts"], "run_ts": e["entry_ts"], "em": 200.0, "spot": 20000.0,
                     "gamma_r": 0.2, "ret_5d_pct": -1.0, "vix": 14.0, "breadth": {"score": 40, "regime": "BEARISH"}}}
        row = M.row_of("NIFTY", e, obs, pos)
        late = M.row_of("NIFTY", e, {key: dict(obs[key], decision_ts="2099-01-01T00:00:00+05:30")}, pos)
        bad = [c for c in M.SHEET if any(w in c for w in M.FORBIDDEN)]
        ok = (set(row) == set(M.SHEET) and not bad and row["H1"] == "NEG" and row["put_dist_in_moves"] is not None and row["wall_put"] == "none"
              and row["breadth_regime"] == "BEARISH" and late["H1"] == "LATE" and late["gamma_r"] is None and late["put_dist_in_moves"] is None
              and late["ret_5d_pct"] == -1.0 and late["put_credit"] == row["put_credit"])
        return ok, f"{len(M.SHEET)} columns, none an outcome; a late read blanks the readings and keeps the quotes and the completed-session facts"
    cell("S4", s4)

    def s6():
        q = M.futures_quadrant
        ok = (q(101, 100, 11, 10)["fut_state"] == "LONG_BUILD" and q(99, 100, 11, 10)["fut_state"] == "SHORT_BUILD"
              and q(99, 100, 9, 10)["fut_state"] == "LONG_UNWIND" and q(101, 100, 9, 10)["fut_state"] == "SHORT_COVER"
              and q(100, 100, 11, 10)["fut_state"] == "FLAT" and q(None, 100, 11, 10)["fut_state"] == "UNKNOWN"
              and abs(q(99, 100, 11, 10)["fut_px_chg_pct"] + 1.0) < 1e-9 and abs(q(99, 100, 11, 10)["fut_oi_chg_pct"] - 10.0) < 1e-9)
        return ok, "price and OI: long build, short build, long unwinding, short covering; the raw changes are kept"
    cell("S6", s6)

    def s5():
        pos = [{"week": "2026-09-08", "cohort": 4, "entry_ts": "2026-09-02T10:00:00+05:30"}, {"week": "2026-09-01", "cohort": 1, "entry_ts": "2026-08-31T10:00:00+05:30"},
               {"week": "2026-09-08", "cohort": "4", "entry_ts": "2026-09-02T10:00:00+05:30"}]
        e = M.entries_of(pos)
        return [x["week"] for x in e] == ["2026-09-01", "2026-09-08"] and e[1]["left"] == 4, "a put and a call of one entry are one entry; oldest first"
    cell("S5", s5)
    return res


MUTANTS = [
    ("longs leaving is named a short build", 'else "LONG_UNWIND" if dp < 0 else "SHORT_COVER")', 'else "SHORT_BUILD" if dp < 0 else "SHORT_COVER")', "S6"),
    ("the gap is measured from the session before last", '"gap_pct": (spot_now / closes[-1] - 1) * 100 if closes else None,', '"gap_pct": (spot_now / closes[-2] - 1) * 100 if closes else None,', "S1"),
    ("a reading stored after the entry is shown", '    if datetime.fromisoformat(decision_ts) > datetime.fromisoformat(entry_ts):\n        return "LATE"\n', "", "S3"),
    ("the call's distance has the put's sign", 'sign = 1 if p["side"] == "PUT" else -1\n    return {"credit": credit', 'sign = 1\n    return {"credit": credit', "S2"),
    ("the sheet lists a result column", '"wall_put", "wall_put_dist_pct")', '"wall_put", "wall_put_dist_pct", "rupees")', "S4"),
    ("a late read still gives the expected move", "    em_pts = o.get(\"em\") if usable else None\n", "    em_pts = o.get(\"em\")\n", "S4"),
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
        m = types.ModuleType("run_entry_sheet_under_test")
        m.__file__ = str(REPO / "run_entry_sheet.py")
        exec(compile(SRC.replace(old, new), "run_entry_sheet.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"ENTRY-SHEET {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
