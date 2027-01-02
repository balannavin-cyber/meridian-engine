"""Tests for docs/research/data/data1_s4_diag2.py. No network, no database. Run: python tests/test_data1_s4_diag2.py      (it takes a minute)
The artificial market of data1_s4's test, with a vendor whose volatility is stored beside its gamma. Each cell is also run against a broken copy."""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_s4                                               # sets the SENSEX days and expiries on W
import test_data1_net as W
import expiry_solver
import numpy as np
SRC = (HERE / "data1_s4_diag2.py").read_text(encoding="utf-8")
ASKED, PAIRS = ("2026-11-03", "2026-11-06"), (("2026-11-03", "2026-11-04"),)


class M: pass


class Solver:                                                      # remembers the vendor's volatilities in the order W makes them: day, rank, mark, calls then puts
    def __init__(self): self.w = []
    def __getattr__(self, n): return getattr(expiry_solver, n)
    def solve_w(self, *a): w = expiry_solver.solve_w(*a); self.w.append(w); return w


def go(m, gamma=None, iv=None, late=0):
    """gamma(day, strike, type, g), iv(day, strike, type, v): what the vendor stores. late: minutes by which the vendor's clock runs past 15:40."""
    f, sol, V = M(), Solver(), W.V; f.expiry_solver, f.data1_net = sol, M(); K = np.arange(23000, 25001, 100, dtype=float)
    def repro(read, days, out, anchor):
        legs, nets, all_days = {}, {}, [W.ANCHOR] + W.DAYS
        for i in range(0, len(sol.w), 2):
            j = i // 2; n, rank, mk = j // (2 * len(W.MARKS)), j // len(W.MARKS) % 2, W.MARKS[j % len(W.MARKS)]
            if rank: continue
            left = (W.date.fromisoformat(W.EXP[n][0]) - all_days[n]).days * 1440 + 940 - mk; root = ((left + late) / 525600) ** .5; Fv = W.SPOT * W.math.exp(.10 * left / 525600); rows, text = [], []
            for o, w in (("CE", sol.w[i]), ("PE", sol.w[i + 1])):
                g = expiry_solver.leg_gamma(W.SPOT, Fv, K, w)
                for k, x, y in zip(K, g, w):
                    ok = np.isfinite(y); q = W.oi(k, o == "CE", n, W.EXP[n][0]); a = round(float(x), 5) if ok else None; b = 100 * float(y) / root if ok else None
                    if ok and gamma: a = gamma(n, k, o, a)
                    if ok and iv: b = iv(n, k, o, b)
                    rows.append({"strike": repr(float(k)), "option_type": o, "oi": q, "spot": repr(W.SPOT), "gamma": a}); text.append("%d|%s|%d|%s|%s" % (k, o, q, "x" if a is None else repr(a), "x" if b is None else repr(b)))
            legs[(n, mk)] = " ".join(text); nets[(n, mk)] = V.summarise_v2_run(V.build_v2_strike_rows(rows, repr(W.SPOT)))
        def r(sql):
            if "gamma::text, 'x'" in sql:
                n = next(i for i, d in enumerate(all_days) if "'%s 09:15" % d in sql); assert sql.count("date '") == 1, sql
                return [{"at_s": W.mid(all_days[n]) + mk * 60 + 7, "run_id": "r%d_%d" % (n, mk), "expiry_date": W.EXP[n][0], "legs": t} for (d, mk), t in legs.items() if d == n]
            rows = read(sql)
            return [dict(x, net_cr=repr(nets[tuple(map(int, x["run_id"][1:].split("_")))]["net_cr"])) for x in rows] if "gex_run_v2" in sql else rows
        return m.main(r, days, out, anchor, ASKED, PAIRS)
    f.data1_net.repro = repro; (ans, table, worst), o = W.repro(f); return ans, table, worst, o


A3, A6 = ASKED
up = lambda day, x: (lambda n, k, o, v: v * x if n == day and k > 24100 else v)


def clean(m):
    a, t, w, o = go(m); assert a[A3] != "FAULT IN THE VENDOR'S DATA" and a[A6] != "FAULT IN THE VENDOR'S DATA" and w < 1e-9 and ": ok." in o and "SENSEX" in o and "NIFTY" not in o, o
    assert t[("to 15:40", A3)]["share"] == 100 and max(v["own"] for (c, d), v in t.items() if c == "to 15:40") < .2, o
def fault(m):                                                      # the gamma alone is wrong on 3 November, above 24,100; its volatility is right
    a, t, w, o = go(m, gamma=up(2, 1.9)); assert a == {A3: "FAULT IN THE VENDOR'S DATA", A6: a[A6]} and a[A6] != a[A3] and t[("to 15:40", A3)]["s4"] == 5 and t[("to 15:40", A3)]["cured"] == 0, o
def volatility(m):                                                 # the volatility alone is wrong on 3 November; the gamma beside it is right
    f = lambda n, k, o, v: v * 1.25 if n == 2 else v
    a, t, w, o = go(m, iv=f); assert a[A3] != "FAULT IN THE VENDOR'S DATA" and t[("to 15:40", A3)]["share"] < 50, o          # a wrong volatility beside a right gamma cures nothing: point 3 is no
def clock(m):                                                      # a vendor that counts to midnight: one clock sees it, the other does not, and no day is singled out
    a, t, w, o = go(m, late=500); assert min(v["share"] for (c, d), v in t.items() if c == "to midnight") > 99 and t[("to 15:40", "2026-11-04")]["share"] < 90 and "FAULT IN THE VENDOR'S DATA" not in a.values(), o
def check(m):
    N = m.form()[2]; s = m.legs_of("24000|CE|10|0.00100|12 24000|PE|5|x|x"); assert s == {(24000.0, "CE"): (10.0, 0.001, 12.0), (24000.0, "PE"): (5.0, None, None)}, s
    g = m.own_gamma(N, "24000", 24010.0, 3 / 365, {(24000.0, "CE"): (1, .1, 12.0), (24000.0, "PE"): (1, .1, 0.5), (24100.0, "CE"): (1, .1, None)}); assert set(g) == {(24000.0, "CE")} and abs(g[(24000.0, "CE")] - 0.00153) < 1e-9, g
def pairs(m): a, t, w, o = go(m); assert o.split("PAIRS")[1].split("WHAT")[0].count("2026-11-03") == 2 and "2026-11-04" in o.split("PAIRS")[1].split("WHAT")[0], o
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: m.form()
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def frozen(m): assert m.ASKED_DAYS == ("2026-11-06", "2026-11-11") and m.PAIRS == (("2026-11-06", "2026-11-13"), ("2026-11-11", "2026-11-04")) and (m.TOL_ABS, m.TOL_REL, m.FACTOR) == (1e-5, .03, 1.5)


CELLS = [(clean, '/ 100.0 * math.sqrt(years))', '/ 100.0 * math.sqrt(2 * years))'), (fault, 't["cured"] <= 0.5 * t["s4"]', 't["cured"] > 0.5 * t["s4"]'), (volatility, '"FAULT IN THE VENDOR\'S DATA" if all(map(all, said))', '"FAULT IN THE VENDOR\'S DATA" if any(map(any, said))'),
         (clock, "(1440 - N.stop(day))", "(0 * N.stop(day))"), (check, "1 <= v <= 100]\n", "0 < v]\n"), (pairs, "for a, b in pairs:", "for a, b in PAIRS:"), (other_file, "!= sha:", '== "":'), (frozen, "0.03, 1.5", "0.03, 1.4")]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            for n in ("data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net", "data1_g3_sign"): sys.modules.pop(n, None)
            m = types.ModuleType("s4d2"); m.__file__ = str(HERE / "data1_s4_diag2.py"); exec(compile(src, "data1_s4_diag2.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-5500:])
        good = res == [True, False]; bad += not good
        print("%-11s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-S4-DIAG2", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
