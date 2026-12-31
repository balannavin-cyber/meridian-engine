"""Tests for docs/research/data/data1_s3.py. No network, no database. Run: python tests/test_data1_s3.py
The artificial market of NIFTY's test (tests/test_data1_own_solve.py), read as SENSEX. Each cell is also run against a broken copy of the script, and must fail there."""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_own_solve as W
import expiry_solver
SRC = (HERE / "data1_s3.py").read_text(encoding="utf-8")
A, B, C, D = ("ordinary days", "before 10:00"), ("ordinary days", "from 10:00"), ("expiry days", "before 10:00"), ("expiry days", "from 10:00")
WANT = {A: 6, B: 12, C: 3, D: 5}                                 # four sessions, the first not judged, the third an expiry day on which 15:05 is not judged


class M: pass


def go(m, want=None, change=None, **kw):
    f = M(); f.expiry_solver = expiry_solver; w, o, asked = W.g3_world(f, **kw), [], []
    if change: change(w)
    def read(sql):
        asked.append(sql); n = next(i for i, d in enumerate(W.DAYS) if "'%s " % d in sql)
        if "data1_overlap_bars" in sql: return [r for r in w["bars"] if r["day"] == W.DAYS[n].isoformat()]
        return [r for r in w["runs" if "gex_run_v2" in sql else "strikes"] if r["run_id"].startswith("r%d_" % n)]
    return m.main(read, W.DAYS, o.append, {**WANT, **(want or {})}), "\n".join(o), asked


def tail(o, k): return next(x for x in o.split("GATE S3\n")[1].split("\n") if x.startswith("%-13s  %-12s" % k)).split()[-1]


def clean(m):
    v, o, q = go(m); assert v == "PASS" and [tail(o, k) for k in WANT] == ["PASS"] * 4 and "G3 OWN" not in o and "SCOPE: SENSEX, front" in o and "NIFTY" not in o, o
    assert "net sign shown, no line" in o and "expected   12  read   12" in o, o
def asks(m): _, _, q = go(m); assert len(q) == 12 and all("'SENSEX'" in s and "NIFTY" not in s for s in q), q[0]
def net_shown(m): v, o, _ = go(m, flip=True); assert v == "PASS" and " 0.00 (" in o, o                    # every net sign wrong: shown, and no verdict hangs on it
def gross(m): v, o, _ = go(m, gross=1.06); assert v == "FAIL" and "gross median" in o, o
def pinned(m): v, o, _ = go(m, pinned=[(2, 600)]); assert v == "FAIL" and tail(o, D) == "FAIL" and tail(o, B) == "PASS", o
def blanks(m): v, o, _ = go(m, thin=[(2, 600), (2, 660)]); assert v == "NO VERDICT" and tail(o, D) == "INCONCLUSIVE" and "read    5" in o, o   # a blank is read, and over 10 % of them decide
def few(m): v, o, _ = go(m, {B: 14}); assert v == "NO VERDICT" and tail(o, B) == "INCONCLUSIVE", o             # 12 of 14 is 86 %
def just(m): v, o, _ = go(m, {A: 6, C: 3, B: 13}); assert v == "PASS", o                                    # 12 of 13 is 92 %
def control(m): v, o, _ = go(m, same_days=True); assert v == "NO VERDICT" and "DOES NOT MISS" in o, o
def two_expiries(m):
    try: go(m, change=lambda w: w["runs"].append(dict(w["runs"][0], expiry_date="2026-10-29")))
    except SystemExit as e: assert "two expiries" in str(e); return
    raise AssertionError("two expiries at one mark were taken")
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: go(m)
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def expected(m): assert m.EXPECT == {A: 13 * 8, B: 13 * 63, C: 4 * 8, D: 4 * 61} and sum(m.EXPECT.values()) == 1199


CELLS = [(clean, "    O.SCOPE, judged = SCOPE, O.score\n", "    judged = O.score\n"), (asks, "    G.SYMBOL = SYMBOL ", "    G.NOTHING = SYMBOL "), (net_shown, 'not in ("net sign", ', 'not in ("", '), (gross, '{"gross median", ', "{"), (pinned, '"top share", "pin"}', '"top share"}'),
         (blanks, '"INCONCLUSIVE" if why else', '"INCONCLUSIVE" if not v else'), (few, "n < 0.9 * want", "n < 0.1 * want"), (just, "n < 0.9 * want", "n < want"), (control, 'if set(words) == {"PASS"}', 'if "PASS" in words or words'),
         (two_expiries, 'if m is not None and seen', "if False and seen"), (other_file, "!= sha:", '== "":'), (expected, ": 819", ": 818")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            for n in ("data1_g3_formula", "data1_g3_own"): sys.modules.pop(n, None)
            m = types.ModuleType("s3"); m.__file__ = str(HERE / "data1_s3.py"); exec(compile(src, "data1_s3.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-2500:])
        good = res == [True, False]; bad += not good
        print("%-13s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-S3", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
