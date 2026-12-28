"""Tests for data1_month.py. No network, no database. Run: python tests/test_data1_month.py
Uses the artificial market of test_data1_build.py. Each cell also runs against a broken copy and must fail there."""
import os, pathlib, sys, tempfile, warnings
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import test_data1_build as T
T.NAMES = T.NAMES + ("data1_month",)
M, B, C = "data1_month.py", "data1_net.py", "data1_build_check.py"

def june(m): m.data1_month.MONTHS = {"2025-06": ("NIFTY", T.DAYS[2], T.DAYS[-1], T.DAYS[2:])}; return T.Market(m)
def stops(f, words):
    try: f()
    except SystemExit as e: assert words in str(e), str(e); return
    raise AssertionError("not stopped")
def t_same(m):          # the month handed over gives the builder's own file, byte for byte
    mk = june(m); a = m.data1_month.build(mk.read, "2025-06", "x.csv.gz", lambda t: None); b = T.built(m)[3]; assert a == b
def t_check(m):         # check B runs on the days of the list, not on June's own week
    mk = june(m); [m.data1_month.build(mk.read, "2025-06", n, lambda t: None) for n in ("a.csv.gz", "b.csv.gz")]; o = []
    assert m.data1_month.check(mk.read, "2025-06", "a.csv.gz", "b.csv.gz", o.append) and "FYERS' BARS, 2025-06-09 to 2025-06-13" in "\n".join(o), o
def t_other(m): stops(lambda: m.data1_month.build(lambda s: [], "2025-07", "x.csv.gz"), "not a month the engine has accepted")
def t_code(m): p = pathlib.Path("data1_net.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month.take("2025-09"), "not those of June 2025")
def t_checks(m): p = pathlib.Path("data1_build_check.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month.take("2025-09"), "not those of June 2025")
def t_week(m): m.data1_month.MONTHS = {"2025-09": ("NIFTY", date(2025, 9, 1), date(2025, 9, 30), [date(2025, 8, 18), date(2025, 8, 19)])}; stops(lambda: m.data1_month.take("2025-09"), "does not lie in the month")
def t_list(m): assert m.data1_month.take("2025-09") == [date(2025, 9, d) for d in range(15, 20)] and m.data1_build.MONTHS == {"2025-09": ("NIFTY", date(2025, 9, 1), date(2025, 9, 30))} and list(m.data1_month.MONTHS) == ["2025-09"]
T.CELLS = [(t_same, M, "B.write(B.build(read, month, out), path)", "B.write(B.build(read, month, out)[:-1], path)"), (t_check, M, "functools.partial(real, days=week)", "real"),
           (t_other, M, "if month not in MONTHS:", "if False:"), (t_code, M, "B.code_sha() != CODE or ", ""), (t_checks, M, " or checks != CHECKS", ""),
           (t_week, M, "if not all(first <= d <= last for d in week) or len(week) < 2:", "if False:"), (t_list, M, "B.MONTHS = {month: (sym, first, last)}", "pass")]
if __name__ == "__main__":
    bad = T.main(); print("DATA1-MONTH", "FAIL" if bad else "PASS (%d/%d)" % (len(T.CELLS), len(T.CELLS))); sys.exit(1 if bad else 0)
