"""Tests for docs/research/data/data1_s7.py. No network, no database. Run: python tests/test_data1_s7.py      (it takes a minute or more)
The artificial market of the builder's test (tests/test_data1_build.py), read as SENSEX. Each cell is also run against a broken copy of the script, and must fail there."""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_build as T
import expiry_solver
import data1_net as PLAIN                                         # the calendar only; the script loads its own copy
SRC = (HERE / "data1_s7.py").read_text(encoding="utf-8")
ORD, EXP = "front, ordinary days", "front, expiry days"
WANT = {ORD: 66, EXP: 20}                                        # 9 to 11 June ordinary, the 12th the expiry day; 22 of the 71 marks, 20 to 15:00


class M: pass


def go(m, want=None, lose=0, **kw):
    """lose: that many stored windows of ordinary days are missing."""
    f, asked, left = M(), [], [lose]; f.expiry_solver, f.data1_net, f.data1_wallvol = expiry_solver, PLAIN, M(); plain = m.form
    def form():
        W = plain(); W.B.MARKS = T.MARKS; return W
    m.form = form
    def main(read, days, out, anchor):
        def r(sql):
            asked.append(sql); rows = read(sql)
            if "gex_cycle" in sql:
                keep = []
                for x in rows:
                    if left[0] and x["expiry_date"] == T.EXPS[0] and int(x["run_id"][1:]) in T.MARKS and "2025-06-12" not in sql: left[0] -= 1
                    else: keep.append(x)
                return keep
            return rows
        return m.main(r, days, out, anchor, {**WANT, **(want or {})})
    f.data1_wallvol.main = main
    try: v, o = T.walls(f, **kw)
    finally: m.form = plain
    return v, o, asked


def clean(m):
    v, o, _ = go(m); assert v == "PASS" and "SCOPE: SENSEX, front expiry, 2 to 13 November" in o and "NIFTY" not in o and "W1" not in o and "S7 front, expiry days     PASS" in o, o
    assert "front, ordinary days   expected   66  judged   66  without a stored window   0  PASS" in o and "front, expiry days     expected   20  judged   20" in o, o
def asks(m): _, _, q = go(m); assert q and all("NIFTY" not in s for s in q) and all("'SENSEX'" in s for s in q), [s for s in q if "'SENSEX'" not in s][:1]
def front(m):
    _, _, q = go(m); c = [s for s in q if "string_agg" in s and "from public.option_chain_snapshots" in s]; assert len(c) == 4 and all(s.count("date '") == 1 and "date '2025-06-12'" in s for s in c), c[0]
def window(m): v, o, _ = go(m, iv=60.0, far=25900.0); assert v == "FAIL" and "of which right with the stored window: 66" in o, o
def control(m): v, o, _ = go(m, same=True); assert v == "NO VERDICT", o
def few(m): v, o, _ = go(m, {ORD: 75}); assert v == "NO VERDICT" and "judged   66  without a stored window   0  INCONCLUSIVE" in o, o      # 88 %
def just(m): v, o, _ = go(m, {ORD: 72}); assert v == "PASS", o                                                                         # 92 %
def no_window(m): v, o, _ = go(m, {ORD: 60}, lose=8); assert v == "NO VERDICT" and "judged   58  without a stored window   8  INCONCLUSIVE" in o, o      # 12 % without one
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: m.form()
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def expected(m): assert m.EXPECT == {ORD: 7 * 71, EXP: 2 * 69}


CELLS = [(clean, '.replace("W1 front", "S7 front")', ""), (asks, "\"symbol = 'SENSEX'\")\n", "\"symbol = 'NIFTY'\")\n"), (front, 'r"expiry_date in (\\1)"', 'r"\\g<0>"'), (window, '"FAIL" if "FAIL" in words else ', ""), (control, 'if set(words) == {"PASS"}', 'if "PASS" in words'), (few, "n < 0.9 * want", "n < 0.1 * want"),
         (just, "n < 0.9 * want", "n < want"), (no_window, "none > 0.1 * (n + none)", "False"), (other_file, "!= sha:", '== "":'), (expected, "EXP: 138}", "EXP: 142}")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            m = types.ModuleType("s7"); m.__file__ = str(HERE / "data1_s7.py"); exec(compile(src, "data1_s7.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-4000:])
        good = res == [True, False]; bad += not good
        print("%-11s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-S7", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
