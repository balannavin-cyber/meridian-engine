"""Tests for docs/research/data/data1_s5.py. No network, no database. Run: python tests/test_data1_s5.py      (it takes a minute)
The artificial market of NIFTY's test (tests/test_data1_net.py), read as SENSEX. Each cell is also run against a broken copy of the script, and must fail there."""
import pathlib, sys, types
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_net as W
import expiry_solver
SRC = (HERE / "data1_s5.py").read_text(encoding="utf-8")
LAST = {"2025-04-24", "2025-05-29", "2026-09-29"}                 # the market of that test: V 21 to 24 April and 26 to 29 May 2025, Q 23 to 29 September 2026
DAYS = [(s, d, d.isoformat() in LAST) for s, d in W.FD]
FEW = {"ordinary days": 6, "expiry days": 2, "months": 2}


class M: pass


def go(m, days=None, need=None, **kw):
    f, asked = M(), []; f.expiry_solver, f.data1_net = expiry_solver, M(); want = days or DAYS
    def forward(read, _, out):
        def r(sql): asked.append(sql); return read(sql)
        return m.main(r, want, out, need or FEW)
    f.data1_net.forward = forward
    v, o = W.fwd(f, days=[(s, d) for s, d, _ in want], **kw); return v, o, asked


V_ONLY = [x for x in DAYS if x[0] == "V"]


def clean(m):
    v, o, _ = go(m, V_ONLY); assert v["V"] == "PASS" and "SCOPE: SENSEX, days on which" in o and "NIFTY" not in o and o.count("judged  6  PASS") == o.count("expected  2  judged  2  PASS") == 2, o
    assert "V: the future's last trade began, minutes before the mark: median 1; 1 minute on 100.0 %" in o and "V, days judged: ordinary days 6 (needed 6), expiry days 2 (needed 2), months 2 (needed 2)" in o, o
def apart(m): v, o, _ = go(m, off=0.0); assert v["V"] == "PASS" and v["Q"] != "PASS" and "GATE S5, V, the older vendor's bars: PASS" in o, o      # Q has one expiry day: no verdict there, and V keeps its own
def asks(m):
    _, _, q = go(m, V_ONLY[:4]); fu = [s for s in q if "fyers_futures" in s]; op = [s for s in q if "hist_option" in s]; sp = [s for s in q if "hist_spot" in s]
    assert fu and op and sp and all("NIFTY" not in s and "9992f600" not in s for s in q) and all("'SENSEX'" in s for s in q), q[:3]
    assert all("volume > 0" in s for s in fu), fu[0]
def too_few(m): v, o, _ = go(m, V_ONLY, {**FEW, "ordinary days": 20}); assert v["V"] == "NOT PROVEN" and "ordinary days 6 (needed 20)" in o, o
def months(m): v, o, _ = go(m, V_ONLY, {**FEW, "months": 3}); assert v["V"] == "NOT PROVEN", o
def off_runs(m): v, o, _ = go(m, V_ONLY, off=30.0); assert v["V"] == "FAIL", o
def thin_day(m):                                                 # the future trades until 10:00 only: 9 marks a day, under 30
    v, o, _ = go(m, V_ONLY, old=True); assert v["V"] == "NOT PROVEN" and "under 30 marks with a fresh future': 8" in o and o.count("NAMED AND NOT USED") == 8, o
def missing(m):                                                  # two named days are not there: 6 of 8 ordinary days are under 90 %
    extra = [("V", date(2025, 4, 15), False), ("V", date(2025, 4, 16), False)]
    N, lines = m.form(), []; f = M(); f.expiry_solver, f.data1_net = expiry_solver, M()
    def forward(read, _, out):
        return m.main(lambda sql: [] if "2025-04-15" in sql or "2025-04-16" in sql else read(sql), extra + V_ONLY, out, FEW)
    f.data1_net.forward = forward; v, o = W.fwd(f, days=[(s, d) for s, d, _ in V_ONLY]); assert v["V"] == "NO VERDICT" and "days expected  8  judged  6  INCONCLUSIVE" in o and o.count("NAMED AND NOT USED") == 2, o
def april(m):
    N = m.form(); q = []; r = m.reader(lambda s: q.append(s) or [{"px": None}], N, {}); px = N.pairs(r(N.SPOT.format(day="2025-04-28"))[0]["px"])
    assert len(px) == 213 and px[0] == (558, 79593.63) and not q and N.at(px, 560) == 79589.43, px[:3]                                        # the minute before the mark, never the mark's own
    r(N.SPOT.format(day="2025-04-25")); assert len(q) == 1, q
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: m.form()
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def other_spot(m):
    try: m.fyers_spot(str(HERE / "data1_s5.py"))
    except SystemExit as e: assert "gate SP1" in str(e); return
    except OSError: pass
    raise AssertionError("another spot file was taken")
def the_days(m):                                                 # count 3 of 31 Dec 2026: 45 and 12 in 12 months, 12 and 4 in 4; no closed day, no weekend
    v, q = m.named(m.V_DAYS), m.named(m.Q_DAYS); k = lambda x: (sum(not e for _, e in x), sum(e for _, e in x), len({d.isoformat()[:7] for d, _ in x}), len(set(x)))
    assert k(v) == (45, 12, 12, 57) and k(q) == (12, 4, 4, 16), (k(v), k(q))
    out = {"2025-10-21", "2026-09-25", "2026-09-28", "2026-09-29", "2026-10-02", "2026-11-16", "2026-11-17", "2026-11-18", "2026-11-19"}; d = [x.isoformat() for x, _ in v + q]
    assert not out & set(d) and all(x.weekday() < 5 for x, _ in v + q) and d == sorted(d) and max(d) == "2026-11-26" and not any("2026-03-30" <= x <= "2026-08-21" for x in d) and m.MIN_V == {"ordinary days": 20, "expiry days": 5, "months": 6}, d


CELLS = [(clean, '.replace("SCOPE: NIFTY,", "SCOPE: SENSEX,")', ""), (apart, 'for (s, d), x in used.items() if s == "V"]', 'for (s, d), x in used.items() if s == "Q"]'), (asks, "'SENSEX' and volume > 0", "'SENSEX'"),
         (too_few, "if any(have[k] < need[k] for k in need):", "if False:"), (months, '"months": len({d.isoformat()[:7] for d, _ in v})', '"months": len(v)'), (off_runs, '"FAIL" if "FAIL" in words else ', ""),
         (thin_day, "len(x[1]) < MIN_MARKS", "len(x[1]) < 1"), (missing, "n < 0.9 * want", "n < 0.1 * want"), (april, 'r["day"] == NO_SPOT', 'r["day"] == "2025-04-25"'), (other_file, "!= want:", '== "":'), (other_spot, "if sha(path) != SPOT_SHA:", "if False:"),
         (the_days, "26 27X  2026-09-18", "26 27  2026-09-18")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            for n in ("data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net"): sys.modules.pop(n, None)
            m = types.ModuleType("s5"); m.__file__ = str(HERE / "data1_s5.py"); exec(compile(src, "data1_s5.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-5000:])
        good = res == [True, False]; bad += not good
        print("%-11s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-S5", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
