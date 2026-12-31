"""Tests for docs/research/data/data1_s2.py. No network, no database. Run: python tests/test_data1_s2.py
The artificial world of NIFTY's test (tests/test_data1_g3_formula.py), read as SENSEX. Each cell is also run against a broken copy of the script, and must fail there."""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_g3_formula as W
SRC = (HERE / "data1_s2.py").read_text(encoding="utf-8")
# three sessions, the 13th an expiry day; 17 marks a day, of which 15:05 is not judged on the expiry day
WANT = {("ordinary", "before 10:00"): 16, ("ordinary", "from 10:00"): 18, ("expiry day", "before 10:00"): 8, ("expiry day", "from 10:00"): 8}


def go(m, w, want=WANT):
    o, asked, read = [], [], W.reader(w)
    def r(sql): asked.append(sql); return read(sql)
    v = m.main(r, W.DAYS, o.append, want); return v, "\n".join(o), asked


def clean(m):
    v, o, q = go(m, W.world()); assert v == "PASS" and o.count(" PASS") == 5 and "G3 FORMULA" not in o, o
    assert q and all("symbol = 'SENSEX'" in s for s in q), q[0]
def one_off(m): w = W.world(); w["runs"][3]["net_cr"] = repr(float(w["runs"][3]["net_cr"]) * 1.00001); v, o, _ = go(m, w); assert v == "FAIL" and "judged   16  equal   15" in o and "net_cr" in o, o
def not_computable(m): w = W.world(); next(x for x in w["chain"] if x["run_id"] == "r2_605")["spot"] = "25000"; v, o, _ = go(m, w); assert v == "FAIL" and "not computable 1  FAIL" in o, o
def few(m): v, o, _ = go(m, W.world(), {**WANT, ("ordinary", "from 10:00"): 21}); assert v == "NO VERDICT" and "judged   18  equal   18  not computable 0  INCONCLUSIVE" in o, o
def just(m): v, o, _ = go(m, W.world(), {**WANT, ("ordinary", "from 10:00"): 20}); assert v == "PASS", o              # 18 of 20 is 90 %
def group_gone(m): w = W.world(); w["runs"] = [r for r in w["runs"] if not r["run_id"].startswith("r1_")]; v, o, _ = go(m, w); assert v == "NO VERDICT" and o.count("INCONCLUSIVE") == 2 and "expected    8  judged    0" in o, o
def control(m):
    w = W.world()
    for x in ("chain", "runs", "strikes"):
        w[x] = [r for r in w[x] if not r["run_id"].startswith("r1_")]; w[x] += [dict(r, run_id="r1_" + r["run_id"][3:], **({"at_s": r["at_s"] + 86400} if "at_s" in r else {})) for r in w[x] if r["run_id"].startswith("r0_")]
    v, o, _ = go(m, w); assert v == "NO VERDICT" and "NO CONTROL" in o, o
def other_form(m):
    m.FORM_SHA = "0" * 64 if m.FORM_SHA else ""
    try: go(m, W.world())
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def expected(m): assert m.EXPECT == {("ordinary", "before 10:00"): 14 * 8, ("ordinary", "from 10:00"): 14 * 63, ("expiry day", "before 10:00"): 4 * 8, ("expiry day", "from 10:00"): 4 * 61} and sum(m.EXPECT.values()) == 1270


CELLS = [(clean, "    G.SYMBOL = SYMBOL\n", ""), (one_off, '"FAIL" if equal < judged or error', '"FAIL" if error'), (not_computable, "if equal < judged or error", "if equal < judged"), (few, "judged < 0.9 * want", "judged < 0.1 * want"), (just, "judged < 0.9 * want", "judged < want"),
         (group_gone, "for key, want in expect.items():", "for key, want in [(k, expect[k]) for k in groups]:"), (control, 'if missed and set(words)', "if set(words)"), (other_form, "!= FORM_SHA:", '== "":'), (expected, "32,", "33,")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            sys.modules.pop("data1_g3_formula", None); m = types.ModuleType("s2"); m.__file__ = str(HERE / "data1_s2.py"); exec(compile(src, "data1_s2.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-1500:])
        good = res == [True, False]; bad += not good
        print("%-15s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-S2", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
