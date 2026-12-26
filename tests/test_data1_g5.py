"""Tests for docs/research/data/data1_g5.py. No network, no database. Run: python tests/test_data1_g5.py
An artificial market with a known answer. Each cell is also run against a broken copy, and must fail there."""
import importlib, math, pathlib, shutil, sys, tempfile
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
import numpy as np
NAMES = ("expiry_solver", "data1_solve", "data1_g3_formula", "data1_g3_own", "data1_g5")
DAYS = [date(2026, 10, 12), date(2026, 10, 13), date(2026, 10, 14)]
MARKS = (560, 590, 600, 660, 720, 900, 905)
EXP = {0: ("2026-10-13", "2026-10-19"), 1: ("2026-10-13", "2026-10-19"), 2: ("2026-10-19", "2026-10-27")}

def iv(n, e, K, F, tilt=0.0):                              # true volatility, per cent: differs by day and expiry, with a slope
    return 30 + 3 * n + (1.0 if e == "2026-10-19" else 0) + (0.05 + tilt) * (F - K) / 100

def world(es, up=1.0, tilt=0.0, wide=1.0, thin=(), same=False, nextup=1.0, noq=(), lone=False, fwd=0.0, nexttilt=0.0):
    """Quotes on the true volatility; trades on volatility x up, with an extra slope `tilt`."""
    bars, quotes = [], []
    for n, day in enumerate(DAYS):
        mid0 = (day.toordinal() - 719163) * 86400 - 19800
        for rank, e in enumerate(EXP[n]):
            leg = {}
            for m in MARKS:
                F = 25100.0; K = np.arange(23800, 26401, 50, dtype=float); root = math.sqrt(((date.fromisoformat(e) - day).days * 1440 + 940 - m) / 525600)
                nn = 0 if same else n; q = []
                for o, call in (("CE", True), ("PE", False)):
                    true = es.b76(F, K, iv(nn, e, K, F) / 100 * root, call)
                    mine = es.b76(F + fwd, K, iv(nn, e, K, F, tilt + (nexttilt if rank and n == 1 else 0)) * up * (nextup if rank else 1) / 100 * root, call)
                    for k, t, p in zip(K, true, mine):
                        if t > 0.2 and (n, m) not in noq: q.append("%d|%s|%.6f|%.6f" % (k, o, t - 0.05 * wide, t + 0.05 * wide))
                        if p > 0.05: leg.setdefault((k, o), []).append("%d|%.6f|0|%d" % (m, p, m - (40 if (n, m) in thin or (lone and k == 25100 and o == "PE") else 2)))
                quotes.append({"day": day.isoformat(), "at_s": mid0 + m * 60 + 9, "expiry_date": e, "spot": "25080.0", "quotes": " ".join(q)})
            bars += [{"day": day.isoformat(), "expiry_date": e, "strike": str(int(k)), "option_type": o, "readings": " ".join(v)} for (k, o), v in leg.items()]
    return bars, quotes

def run(m, **kw):
    bars, quotes = world(m.expiry_solver, **kw); o = []
    def read(sql):
        d = next(x.isoformat() for x in DAYS if "'%s 09:15" % x in sql)
        return [dict(r) for r in (bars if "data1_overlap_bars" in sql else quotes) if r["day"] == d]
    return m.data1_g5.main(read, DAYS, o.append), "\n".join(o)

G = [(a, b) for a in ("front, ordinary days", "front, expiry days", "next") for b in ("before 10:00", "from 10:00")]
def known(m):
    q = " ".join(world(m.expiry_solver)[1][2]["quotes"].split()); r = m.data1_g5.readings("25080.0", {k: (p, 0, 599) for k, p in m.data1_g5.mids(world(m.expiry_solver)[1][2]["quotes"]).items()}, 600, "2026-10-13", DAYS[0])
    assert abs(r["ATM IV"] - 30) < .02 and abs(r["skew put"] - .251) < .02 and abs(r["skew call"] + .251) < .02, r
    root = math.sqrt((1440 + 340) / 525600); assert abs(r["exp. move"] / (25100 * .30 * root) - 1) < .002, r
N = ("ATM IV", "skew put", "skew call", "front-next", "exp. move")
def of(r, name, *groups): return {r[g + (name,)] for g in (groups or G) if g + (name,) in r}
def ok(m):
    r, o = run(m); assert of(r, "ATM IV") == of(r, "exp. move") == of(r, "front-next") == {"PASS"} and of(r, "skew put", *G[4:]) == {"PASS"} and of(r, "skew put", *G[2:4]) == {"NOT JUDGED"}, o
    assert "front, expiry days, from 10:00   runs 4 " in o and "next, from 10:00   runs 15 " in o and ("next", "from 10:00", "front-next") not in r, o
def far(m): r, o = run(m, up=1.03); assert of(r, "ATM IV") == of(r, "exp. move") == {"FAIL"} and "within 5 % on 100.00 %" in o, o
def five(m): r, o = run(m, up=1.06); assert of(r, "ATM IV") == {"FAIL"} and "median, within 5 %" in o, o
def skew(m): r, o = run(m, tilt=.12); assert of(r, "skew put", *G[4:]) == of(r, "skew call", *G[4:]) == {"FAIL"} and of(r, "ATM IV") == {"PASS"}, o
def fln(m): r, o = run(m, nextup=1.045); assert of(r, "front-next") == {"FAIL"} and of(r, "ATM IV", *G[:4]) == {"PASS"}, o
def blank(m): r, o = run(m, thin=[(1, 600), (0, 600)]); assert of(r, "ATM IV", G[3]) == {"INCONCLUSIVE"} and of(r, "ATM IV", G[2]) == {"PASS"} and "open: blanks" in o, o
def noref(m): r, o = run(m, noq=[(1, 600)]); assert of(r, "ATM IV", G[3]) == {"INCONCLUSIVE"} and "open: no reference" in o, o
def wide(m): r, o = run(m, wide=60.0); assert "PASS" not in of(r, "ATM IV", *G[2:4]) and "no reference 2" in o, o
def control(m): r, o = run(m, same=True); assert of(r, "ATM IV", G[2]) == {"NO VERDICT"} and "DOES NOT MISS" in o, o
def weak(m): r, o = run(m); assert any(l.startswith("   skew put    PASS") and l.endswith("WEAK CONTROL") for l in o.split("\n")) and not any("ATM IV" in l and "WEAK" in l for l in o.split("\n")), o
def forward(m):                                            # (b) our prices on a forward 3 points higher: shown for each group, in points, with its sign
    r, o = run(m, fwd=3.0); x = [l for l in o.split("\n") if "     +3.00       3.00       3.00" in l]; assert len(x) == 6 and "Shown, not judged" in o, o
def nextskew(m):                                           # (a) a wrong skew of the NEXT contract on the expiry day alone is compared, not set aside
    r, o = run(m, nexttilt=.4); i = o.index("next, from 10:00"); assert "skew put    PASS         median gap  0.000 pt (line 0.5)   compared 15" in o[i:] and of(r, "skew put", *G[2:4]) == {"NOT JUDGED"}, o[i:]
    bars, quotes = world(m.expiry_solver, nexttilt=.4); e = m.data1_g5.score([(dict(ATM=0, **{n: 1.0 for n in N}), {n: 9.0 for n in N})], "next"); assert e["skew put"][0] == "FAIL", e
def straddle(m): r, o = run(m, lone=True); assert of(r, "exp. move") == {"INCONCLUSIVE"} and of(r, "ATM IV") == {"PASS"}, o
def quote(m): assert m.data1_g5.mids("1|CE|10|10.5 2|CE|1|1.2 3|CE|1|1.25 4|CE|100|106 5|PE|0|0.05") == {(1., "CE"): 10.25, (2., "CE"): 1.1}, m.data1_g5.mids("1|CE|10|10.5 2|CE|1|1.2 3|CE|1|1.25 4|CE|100|106 5|PE|0|0.05")
def sql(m):
    import re
    q = m.data1_g5.QUOTES.format(sym="NIFTY", day="2026-10-05"); assert not re.search(r"\bas t\b|[{}]|\biv\b|gamma|delta", q), q
CELLS = [(known, "(1 - SIDE)", "(1 + SIDE)"), (ok, "m > 900", "m > 905"), (far, "med > line", "med > 9"), (five, "five < 95.0", "five < -1"), (skew, "if rel else 0.5, []", "if rel else 5.0, []"),
         (fln, 'a["ATM IV"] - b["ATM IV"]', '0.0 * a["ATM IV"]'), (blank, "blank > MAX_BLANK * len(have)", "False"), (noref, "none > MAX_BLANK * len(pairs)", "False"),
         (wide, "a - b <= 0.05 * (a + b) / 2 + 1e-12", "True"), (control, "if not misses:", "if False:"), (weak, '"" if other[name][0] == "FAIL"', '"" if True'), (forward, 'b["forward"] - a["forward"]', 'a["forward"] - b["forward"]'), (nextskew, 'if g[0] == "front, expiry days" and', 'if g[0] != "front, ordinary days" and'), (straddle, "if fresh else None", ""),
         (quote, "4 * TICK", "6 * TICK"), (sql, "extract(epoch from ts)::bigint as at_s", "extract(epoch from ts)::bigint as t, iv")]

class M: pass
def load(d):
    m = M(); sys.path.insert(0, str(d))
    try:
        for n in NAMES: sys.modules.pop(n, None)
        for n in NAMES: setattr(m, n, importlib.import_module(n))
    finally: sys.path.remove(str(d))
    return m

def main():
    bad, text = 0, (HERE / "data1_g5.py").read_text(encoding="utf-8")
    for cell, old, new in CELLS:
        assert old in text, (cell.__name__, "mutation target missing"); res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="g5") as t:
                d = pathlib.Path(t) / "docs/research/data"; d.mkdir(parents=True)
                for n in NAMES: shutil.copyfile(HERE / (n + ".py"), d / (n + ".py"))
                if broken: (d / "data1_g5.py").write_bytes(text.replace(old, new, 1).encode("utf-8"))
                keep = list(sys.path)
                try: cell(load(d)); res.append(True)
                except (AssertionError, TypeError, KeyError, ValueError, ZeroDivisionError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[:4500])
                finally: sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-10s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-G5", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
