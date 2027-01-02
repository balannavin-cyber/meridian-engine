"""Tests for docs/research/data/data1_s4.py. No network, no database. Run: python tests/test_data1_s4.py
The artificial market of NIFTY's test (tests/test_data1_net.py) on SENSEX's expiry days. Each cell is also run against a broken copy of the script, and must fail there."""
import pathlib, sys, types
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_net as W
import expiry_solver
SRC = (HERE / "data1_s4.py").read_text(encoding="utf-8")
W.DAYS = [date(2026, 11, d) for d in (2, 3, 4, 5, 6, 9)]          # the 5th an expiry day, the 6th the first session of a new front
W.EXP = {n: ("2026-11-05", "2026-11-12") if n < 5 else ("2026-11-12", "2026-11-19") for n in range(7)}
ORD, EXP, FR, EARLY, LATE = "ordinary days", "expiry days", "front", "before 10:00", "from 10:00"
WANT = {("N1", ORD, EARLY): 10, ("N1", EXP, EARLY): 2, ("N1", ORD, LATE): 15, ("N1", EXP, LATE): 3, ("G4", FR, EARLY): 10, ("G4", FR, LATE): 15}


class M: pass


def go(m, want=None, twice=False, **kw):
    f, asked = M(), []; f.expiry_solver, f.data1_net = expiry_solver, M()
    def repro(read, days, out, anchor):
        def r(sql):
            asked.append(sql); rows = read(sql)
            return rows + [dict(rows[0], expiry_date="2026-11-26")] if twice and rows and "gex_run_v2" in sql else rows
        return m.main(r, days, out, anchor, {**WANT, **(want or {})})
    f.data1_net.repro = repro
    v, o = W.repro(f, **kw); return v, o, asked


def row(o, *k): return next(x for x in o.split("\nGATE S4\n")[1].split("\n") if x.startswith("%s  " % k[0]) and "  %-13s  %-12s" % k[1:] in x).split("read")[1].split(None, 1)


def clean(m):
    v, o, q = go(m); assert v == "PASS" and "N1, NET GAMMA: PASS\nG4, DEX: PASS\nGATE S4 PASS" in o and "SCOPE: SENSEX, front expiry, 2 to 13 November" in o and "NIFTY" not in o and "\nnext, " not in o, o
    assert all(row(o, *k) == [str(n), "PASS"] for k, n in WANT.items()), o
def asks(m): _, _, q = go(m); assert all("'SENSEX'" in s and "NIFTY" not in s for s in q) and len(q) == 1 + 4 * 6, (len(q), q[0])
def front(m):                                                    # the stored chain is never asked for the next expiry
    _, _, q = go(m); c = [s for s in q if "option_chain_snapshots" in s]; assert len(c) == 6 and all(s.count("date '") == 1 for s in c) and "2026-11-19" not in " ".join(c), c[0]
def gamma_off(m): v, o, _ = go(m, up=1.3); assert v == "FAIL" and "N1, NET GAMMA: FAIL\nG4, DEX: PASS" in o, o                     # one series fails, the other keeps its word
def rate(m): v, o, _ = go(m, rate=0.0); assert v == "FAIL" and "G4, DEX: FAIL" in o, o
def few(m): v, o, _ = go(m, {("N1", ORD, LATE): 17}); assert v == "NO VERDICT" and row(o, "N1", ORD, LATE) == ["15", "INCONCLUSIVE"] and "G4, DEX: PASS" in o, o      # 15 of 17 is 88 %
def just(m): v, o, _ = go(m, {("N1", ORD, LATE): 16}); assert v == "PASS", o                                                     # 15 of 16 is 94 %
def blanks(m): v, o, _ = go(m, thin=[(1, 600, 0), (2, 660, 0)]); assert v == "NO VERDICT" and row(o, "N1", ORD, LATE) == ["15", "INCONCLUSIVE"], o                 # a blank is read
def control(m): v, o, _ = go(m, same=True, basis=0.0); assert v != "PASS" and "NO VERDICT" in o.split("\nGATE S4\n")[1], o
def two_expiries(m):
    try: go(m, twice=True)
    except SystemExit as e: assert "two expiries" in str(e); return
    raise AssertionError("two expiries at one mark were taken")
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: go(m)
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def expected(m): assert m.EXPECT == {("N1", ORD, EARLY): 7 * 8, ("N1", EXP, EARLY): 2 * 8, ("N1", ORD, LATE): 7 * 63, ("N1", EXP, LATE): 2 * 61, ("G4", FR, EARLY): 7 * 8, ("G4", FR, LATE): 7 * 63} and sum(m.EXPECT.values()) == 1132


CELLS = [(clean, '.replace("SCOPE: NIFTY,", "SCOPE: SENSEX, front expiry,")', ""), (asks, "    G.SYMBOL = SYMBOL ", "    G.NOTHING = SYMBOL "), (front, 'r"expiry_date in (\\1)"', 'r"\\g<0>"'), (gamma_off, "words[p].append(word)", 'words["N1"].append(word); words["G4"].append(word)'),
         (rate, '"FAIL" if "FAIL" in w else ', ""), (few, "n < 0.9 * want", "n < 0.1 * want"), (just, "n < 0.9 * want", "n < want"), (blanks, "int(g.group(3)) + int(g.group(4))", "int(g.group(3))"), (control, 'res[p].get("%s, %s" % (a, b), "NO VERDICT")', '"PASS"'),
         (two_expiries, "if m is not None and seen", "if False and seen"), (other_file, "!= sha:", '== "":'), (expected, "LATE): 122", "LATE): 126")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            for n in ("data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net"): sys.modules.pop(n, None)
            m = types.ModuleType("s4"); m.__file__ = str(HERE / "data1_s4.py"); exec(compile(src, "data1_s4.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-4500:])
        good = res == [True, False]; bad += not good
        print("%-13s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-S4", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
