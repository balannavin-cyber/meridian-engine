"""Tests for docs/research/data/data1_s6.py. No network, no database. Run: python tests/test_data1_s6.py
The artificial market of NIFTY's test (tests/test_data1_g5.py), read as SENSEX. Each cell is also run against a broken copy of the script, and must fail there."""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_g5 as W
import expiry_solver
SRC = (HERE / "data1_s6.py").read_text(encoding="utf-8")
FO, FX, NX, EARLY, LATE = "front, ordinary days", "front, expiry days", "next", "before 10:00", "from 10:00"
WANT = {(FO, EARLY): 4, (FX, EARLY): 2, (NX, EARLY): 6, (FO, LATE): 10, (FX, LATE): 4, (NX, LATE): 15}     # three sessions of seven marks, the second an expiry day


def go(m, want=None, drop=None, **kw):
    bars, quotes = W.world(expiry_solver, **kw); o, asked = [], []
    if drop: quotes = [q for q in quotes if not drop(q)]
    def read(sql):
        asked.append(sql); d = next(x.isoformat() for x in W.DAYS if "'%s 09:15" % x in sql)
        return [dict(r) for r in (bars if "data1_overlap_bars" in sql else quotes) if r["day"] == d]
    return m.main(read, W.DAYS, o.append, {**WANT, **(want or {})}), "\n".join(o), asked


def row(o, *k): return next(x for x in o.split("GATE S6\n")[1].split("\n") if x.startswith("%-21s  %-12s" % k))


def clean(m):
    v, o, _ = go(m); assert v == "PASS" and "SCOPE: SENSEX, front and next" in o and "NIFTY" not in o and "\nG5 " not in o, o
    assert "judged quantities: PASS 24, FAIL 0" in o and row(o, FX, LATE).count("NOT JUDGED") == 2 and row(o, NX, LATE).split()[4:] == "15 PASS PASS PASS - PASS".split(), o
def asks(m): _, _, q = go(m); assert len(q) == 6 and all("'SENSEX'" in s and "NIFTY" not in s for s in q), q[0]
def far(m): v, o, _ = go(m, up=1.03); assert v == "FAIL" and row(o, FO, LATE).count("FAIL") == 2, o             # one quantity fails; the others keep their own word
def few(m): v, o, _ = go(m, {(FO, LATE): 12}); assert v == "NO VERDICT" and row(o, FO, LATE).count("INCONCLUSIVE") == 5 and "INCONCLUSIVE 5" in o, o      # 10 of 12 is 83 %
def just(m): v, o, _ = go(m, {(FO, LATE): 11}); assert v == "PASS", o                                           # 10 of 11 is 91 %
def day_gone(m): v, o, _ = go(m, drop=lambda q: q["day"] == "2026-10-13"); assert v == "NO VERDICT" and " 0   NO VERDICT" in row(o, FX, LATE), o
def blanks(m): v, o, _ = go(m, thin=[(0, 660), (2, 660)]); assert v == "NO VERDICT" and "INCONCLUSIVE" in row(o, NX, LATE), o
def control(m): v, o, _ = go(m, same=True); assert v != "PASS" and "DOES NOT MISS THE ATM LINE" in o, o
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: go(m)
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def expected(m): assert m.EXPECT == {(FO, EARLY): 14 * 8, (FX, EARLY): 4 * 8, (NX, EARLY): 18 * 8, (FO, LATE): 14 * 63, (FX, LATE): 4 * 61, (NX, LATE): 18 * 63} and sum(m.EXPECT.values()) == 2548


CELLS = [(clean, "    V.SCOPE = SCOPE\n", ""), (asks, "    G.SYMBOL = SYMBOL ", "    G.NOTHING = SYMBOL "), (far, '"FAIL" if "FAIL" in words else ', ''), (few, "n < 0.9 * want", "n < 0.1 * want"), (just, "n < 0.9 * want", "n < want"),
         (day_gone, 'res.get(key + (name,), "NO VERDICT")', '"PASS"'), (blanks, 'if set(words) == {"PASS"}', 'if "PASS" in words'), (control, 'res.get(key + (name,), "NO VERDICT")', '"PASS"'), (other_file, "!= sha:", '== "":'), (expected, ": 1134", ": 1133")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            for n in ("data1_g3_formula", "data1_g3_own", "data1_g5"): sys.modules.pop(n, None)
            m = types.ModuleType("s6"); m.__file__ = str(HERE / "data1_s6.py"); exec(compile(src, "data1_s6.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-3500:])
        good = res == [True, False]; bad += not good
        print("%-11s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-S6", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
