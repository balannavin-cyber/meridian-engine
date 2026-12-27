"""Tests for docs/research/data/data1_net.py. No network, no database. Run: python tests/test_data1_net.py
An artificial market whose true forward is NOT the vendor's. Each cell is also run against a broken copy, and must fail there."""
import importlib, math, pathlib, shutil, sys, tempfile
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
import numpy as np
from merdian_compute import gamma_v2 as V
NAMES = ("expiry_solver", "data1_solve", "data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net")
SPOT = 24010.0
mid = lambda d: (d.toordinal() - 719163) * 86400 - 19800

# ---------------------------------------------------------------- reproduction
ANCHOR, DAYS = date(2026, 10, 30), [date(2026, 11, d) for d in (2, 3, 4)]
EXP = {0: ("2026-11-03", "2026-11-09"), 1: ("2026-11-03", "2026-11-09"), 2: ("2026-11-03", "2026-11-09"), 3: ("2026-11-09", "2026-11-17")}
MARKS = (570, 595, 600, 660, 720)
def oi(k, call, n, e): return 4000 + (9000 if (k >= 24200) == call else 0) + (6000 if call == (n % 2 == 1) else 0) + int(k) % 700

def repro(m, basis=-20.0, up=1.0, flip=False, thin=(), nodelta=0, rate=0.10, same=False):
    es, bars, runs, strikes, chain = m.expiry_solver, [], [], [], []
    for n, day in enumerate([ANCHOR] + DAYS):
        nn = 0 if same else n
        for rank, e in enumerate(EXP[n]):
            leg = {}
            for mk in MARKS:
                yr = ((date.fromisoformat(e) - day).days * 1440 + 940 - mk) / 525600; K = np.arange(23000, 25001, 100, dtype=float); F = SPOT + basis
                w = (13 + 2.5 * nn + 0.2 * np.abs(K - F) / 100) / 100 * math.sqrt(yr); Fv, gr = SPOT * math.exp(rate * yr), math.exp(rate * yr); rid = "r%d_%d" % (n, mk); rows, ch = [], []
                for o, call in (("CE", True), ("PE", False)):
                    p = es.b76(F, K, w, call); wv = es.solve_w(p * gr, Fv, K, call); g = es.leg_gamma(SPOT, Fv, K, wv); d = es.ncdf(np.log(Fv / K) / wv + .5 * wv) - (0 if call else 1); d = np.where(~np.isfinite(wv) & ((K > SPOT) == call), 0.0, d)   # not solvable: 0 out of the money, missing in the money
                    for i, k in enumerate(K):
                        q = oi(k, call, nn, e); fine = math.isfinite(g[i]) and g[i] > 0
                        leg.setdefault((k, o), []).append("%d|%.6f|%d|%d" % (mk, p[i], q, mk - (40 if (n, mk, rank) in thin else 2)))
                        rows.append({"strike": repr(float(k)), "option_type": o, "oi": q, "spot": repr(SPOT), "gamma": g[i] if fine else None})
                        gone = (nodelta == 1 and call and k < SPOT) or (nodelta == 2 and k > 24000)
                        ch.append("%d|%s|%d|%s" % (k, o, q, "x" if gone or not math.isfinite(d[i]) else "%.6f" % d[i]))
                s = V.build_v2_strike_rows(rows, repr(SPOT)); f = V.summarise_v2_run(s)
                if rank == 0:
                    runs.append({"run_id": rid, "expiry_date": e, "at_s": mid(day) + mk * 60 + 7, "spot": repr(SPOT), "net_cr": repr(f["net_cr"] * (-1 if flip else 1) * up), "gross_band_cr": repr(f["gross_band_cr"]), "gross_top_share": repr(f["gross_top_share"])})
                    strikes += [{"run_id": rid, "strike": str(r["strike"]), "in_band": r["in_band"], "gross_cr": repr(r["gross_cr"])} for r in s]
                chain.append({"day": n, "at_s": mid(day) + mk * 60 + 7, "expiry_date": e, "spot": repr(SPOT), "legs": " ".join(ch)})
            bars += [{"day": n, "expiry_date": e, "strike": str(int(k)), "option_type": o, "readings": " ".join(v)} for (k, o), v in leg.items()]
    def read(sql):
        n = next(i for i, d in enumerate([ANCHOR] + DAYS) if "'%s 09:15" % d in sql)
        if "data1_overlap_bars" in sql: return [r for r in bars if r["day"] == n]
        if "gex_run_v2" in sql: return [r for r in runs if r["run_id"].startswith("r%d_" % n)]
        if "gex_strike_v2" in sql: return [r for r in strikes if r["run_id"].startswith("r%d_" % n)]
        return [r for r in chain if r["day"] == n and r["expiry_date"] in sql]
    o = []; return m.data1_net.repro(read, DAYS, o.append, ANCHOR), "\n".join(o)

def r_pass(m):
    r, o = repro(m); assert set(r["N1"].values()) == set(r["G4"].values()) == {"PASS"} and len(r["N1"]) == len(r["G4"]) == 4, o
    assert "next: first loaded day" in o and "next, from 10:00                   PASS         runs    6" in o and "front, from 10:00                  PASS         runs    6" in o, o
def r_forward(m): r, o = repro(m, rate=0.0); assert "FAIL" in r["G4"].values(), o                     # a vendor on another forward is not reproduced
def r_size(m): r, o = repro(m, up=1.3); assert r["N1"]["ordinary days, from 10:00"] == "FAIL" and "median, share" in o, o
def r_sign(m): r, o = repro(m, flip=True); assert set(r["N1"].values()) == {"FAIL"} and o.count(", sign\n") == 4, o
def r_blank(m): r, o = repro(m, thin=[(1, 600, 0), (3, 660, 0)]); assert r["N1"]["ordinary days, from 10:00"] == "INCONCLUSIVE" and "blanks" in o, o
def r_put(m): r, o = repro(m, nodelta=1); assert set(r["G4"].values()) == {"PASS"}, o                  # call deltas missing: one plus the put's
def r_none(m): r, o = repro(m, nodelta=2); assert set(r["G4"].values()) == {"INCONCLUSIVE"} or set(r["G4"].values()) == {"NO VERDICT"}, o
def r_control(m): r, o = repro(m, same=True, basis=0.0); assert "NO VERDICT" in list(r["N1"].values()) + list(r["G4"].values()), o
def r_same(m):                                              # the new solve on a forward is, figure for figure, the one the diagnosis used
    es, n = m.expiry_solver, m.data1_net; f = importlib.import_module("data1_g3_forward"); K = np.arange(23000, 25001, 100, dtype=float); yr = 3000 / 525600; w = .14 * math.sqrt(yr) * np.ones(len(K))
    legs = {(float(k), o): (float(p), oi(k, o == "CE", 1, ""), 698 if k != 24300 or o == "CE" else 600) for o, c in (("CE", True), ("PE", False)) for k, p in zip(K, es.b76(24030.0, K, w, c))}
    o = m.data1_solve.solve_mark(repr(SPOT), legs, 700); up = math.exp(.1 * yr); a, b = n.net_gamma(repr(SPOT), legs, 700, SPOT * up, up), f.on_rate(repr(SPOT), legs, 700, o, 3000, .1)["net_cr"]; assert abs(a / b - 1) < 1e-9, (a, b)
def delta(m):
    d, q, by = m.data1_net.vendor_delta("24000", "24500|PE|3|-0.9 23900|CE|5|0 23900|PE|6|-0.2 24100|CE|7|0 24100|PE|8|0 24200|CE|9|x 24200|PE|1|x"); assert d == {23900.0: 0.8, 24100.0: 0.0} and by == {23900.0} and q[(24200.0, "CE")] == 9, d
    a, b = m.data1_net.book("1e7", np.array([1.]), np.array([.6]), np.array([10.]), np.array([5.])); assert abs(a - 4) < 1e-9 and abs(b - 8) < 1e-9, (a, b)

def r_far(m):                                              # a far call worth a tick must not take the in-the-money put's volatility
    es, n = m.expiry_solver, m.data1_net; K = np.arange(23000, 25001, 100, dtype=float); w = .0101 * np.ones(len(K)); Fv = SPOT + 8
    legs = {(float(k), o): (float(p), 1000, 598) for o, c in (("CE", True), ("PE", False)) for k, p in zip(K, es.b76(SPOT - 20, K, w, c))}; x = n.on_forward(repr(SPOT), legs, 600, Fv, 1.0)
    d = es.ncdf(np.log(Fv / K) / x[1] + .5 * x[1]); assert d[-1] < 0.001 and d[0] > 0.999, (d[0], d[-1])

# ---------------------------------------------------------------- the forward
FD = [("V", date(2025, 4, 21) + timedelta(n)) for n in range(4)] + [("V", date(2025, 5, 26) + timedelta(n)) for n in range(4)] + [("Q", date(2026, 9, 23) + timedelta(n)) for n in (0, 1, 2, 5, 6)]
FE = lambda d: "2025-04-24" if d < date(2025, 5, 1) else "2025-05-29" if d.year == 2025 else "2026-09-29"
def fwd(m, off=0.0, basis=lambda n: 60.0 if n % 2 else 0.0, weekly=False, old=False, nopx=(), one=None, days=FD):
    es, store = m.expiry_solver, {}
    for n, (src, d) in enumerate(days):
        e, level, K = FE(d), 24000 + 150 * n, np.arange(23000, 27001, 50, dtype=float); drift = lambda t: level + 0.2 * (t - 555)
        F = lambda t: drift(t) + basis(n); shown = 0 if one is None or n == one else -off
        st = 940 if d.year == 2026 else 930; yr = lambda t: ((date.fromisoformat(e) - d).days * 1440 + st - t) / 525600
        px = lambda t, c: es.b76(F(t) + off + shown, K, .13 * math.sqrt(yr(t)) * np.ones(len(K)), c); T = range(555, 911)
        fut = [{"expiry_date": e, "px": " ".join("%d|%.4f" % (t, F(t)) for t in T if not old or t < 600)}]
        if src == "V":
            C = {(o, t): px(t, o == "CE") for o in ("CE", "PE") for t in T}
            rows = [{"expiry_date": x, "strike": str(int(k)), "option_type": o, "px": " ".join("%d|%.6f" % (t, C[(o, t)][i]) for t in T if (n, t // 30) not in nopx)} for i, k in enumerate(K) if abs(k - level) < 800 for o in ("CE", "PE")
                    for x in ([e] + ([d.isoformat()] if weekly and e != d.isoformat() else []))]
            store[d] = {"f": fut, "s": [{"px": " ".join("%d|%.2f" % (t, drift(t)) for t in T)}], "o": [r for r in rows if r["px"]]}
        else:
            store[d] = {"f": fut, "o": [{"at_s": mid(d) + t * 60 + 5, "expiry_date": e, "spot": repr(drift(t)), "quotes": " ".join("%d|%s|%.4f|%.4f" % (k, o, p - .05, p + .05) for o in ("CE", "PE") for k, p in zip(K, px(t - 1, o == "CE")) if p > .1)} for t in range(560, 911, 5)]}
    def read(sql):
        d = next(x for x in store if "'%s 09:15" % x in sql)
        return store[d]["f" if "futures" in sql else "s" if "hist_spot" in sql else "o"]
    o = []; return m.data1_net.forward(read, days, o.append), "\n".join(o)

def f_pass(m):
    r, o = fwd(m); last = r.pop("Q expiry days, from 10:00"); assert set(r.values()) == {"PASS"} and last == "INCONCLUSIVE" and len(r) == 7 and "days not used: none" in o, o
    assert "V ordinary days, from 10:00      PASS         days within 0.035: 6 of 6" in o and "V expiry days, from 10:00        PASS         days within 0.020: 2 of 2" in o, o
def f_spot(m):                                              # (B) the bar that begins at the mark is not used
    assert m.data1_net.at([(594, 1.0), (599, 2.0), (600, 3.0)], 600) == 2.0 and m.data1_net.at([(594, 1.0), (600, 3.0)], 600) is None
    r, o = fwd(m, days=FD[:4]); assert 'separate verdicts' in o and 'the last bar finished by the mark' in o, o
def f_off(m): r, o = fwd(m, off=6.0); assert r["V expiry days, from 10:00"] == "FAIL" and r["V ordinary days, from 10:00"] == "PASS", o      # 6 points: inside 0.035 %, outside 0.020 %
def f_runs(m): r, o = fwd(m, off=30.0); assert set(r.values()) == {"FAIL"} and "day medians, runs" in o, o
def f_one(m): r, o = fwd(m, off=12.0, one=1); assert r["V ordinary days, from 10:00"] == "FAIL" and "5 of 6" in o, o                          # one bad day of six is under 90 %
def f_contest(m): r, o = fwd(m, basis=lambda n: 60.0); assert "contest 6 of 6 " in o and "NOT TESTED" in o, o
def f_weekly(m): r, o = fwd(m, weekly=True); assert "the front option expires on another day': 6" in o, o
def f_old(m): r, o = fwd(m, old=True); assert r["V ordinary days, from 10:00"] in ("PASS", "NO VERDICT") and "of 6 " in o and "0.085: 100.00 % of 6 " in o, o  # a future's price older than 5 minutes is not used
def f_blank(m): r, o = fwd(m, nopx=[(0, x) for x in range(20, 31)]); assert r["V ordinary days, from 10:00"] == "INCONCLUSIVE", o
def f_stop(m): assert [m.data1_net.stop(date.fromisoformat(x)) for x in ("2026-07-31", "2026-08-03", "2026-12-04", "2026-12-07")] == [930, 940, 940, 930]
def sql(m):
    import re
    n = m.data1_net
    for q in (n.CHAIN.format(w="x", e="y"), n.FUTS.format(day="d"), n.SPOT.format(day="d"), n.OPTS.format(day="d", e="e", lo=1, hi=2)): assert not re.search(r"\bas t\b|[{}]|%%", q), q
CELLS = [(r_pass, 'if e == d else 2.5) if p == "N1"', 'if e != d else 99.0) if p == "N1"'), (r_forward, "RATE, CAP = 0.10,", "RATE, CAP = 0.0,"), (r_size, '(1.0, 2.5))\n', '(99.0, 99.0))\n'), (r_sign, "/ len(tested) < 95.0", "/ len(tested) < -1"),
         (r_blank, "blanks > CAP * (n + blanks)", "False"), (r_put, 'out[k] = 1 + raw', 'out[k] = raw'), (r_none, "lost <= CAP", "True"), (r_control, 'res[g] = v if cv == "FAIL"', 'res[g] = v if True'),
         (r_same, "px[i] = p * grow", "px[i] = p"), (r_far, "np.where(K >= F, line(wc, K >= F), line(wp, K < F))", "fill"), (delta, "v == 0 and", "False and"),
         (f_pass, 'and m > 900', 'and m > 500'), (f_spot, "<= m <= mark - 1", "<= m <= mark"), (f_off, "True, 0.020", "True, 0.090"), (f_runs, "<= 0.085 for g in every", "<= 9 for g in every"), (f_one, "near < 0.9 * len(gap)", "near < 0.5 * len(gap)"),
         (f_contest, ">= 0.07}", ">= 0.90}"), (f_weekly, 'if not rows or min(r["expiry_date"] for r in rows) != e:\n            return "the front option expires on another day" if rows', 'if not rows:\n            return "x" if rows'),
         (f_old, "mark - old <= m <=", "0 <= m <="), (f_blank, "blank > CAP * len(runs)", "False"), (f_stop, "date(2026, 8, 3) <=", "date(2026, 7, 1) <="), (sql, ")::bigint as at_s, expiry_date::text as expiry_date, max(spot)", ")::bigint as t, expiry_date::text as expiry_date, max(spot)")]

class M: pass
def load(d):
    m = M(); sys.path.insert(0, str(d))
    for n in NAMES + ("data1_g3_forward",): sys.modules.pop(n, None)
    for n in NAMES: setattr(m, n, importlib.import_module(n))
    return m

def main(only=None):
    bad, text = 0, (HERE / "data1_net.py").read_text(encoding="utf-8")
    for cell, old, new in CELLS:
        if only and cell.__name__ not in only: continue
        assert text.count(old) >= 1, (cell.__name__, "mutation target missing"); res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="net") as t:
                d = pathlib.Path(t) / "docs/research/data"; d.mkdir(parents=True)
                for n in NAMES + ("data1_g3_forward",): shutil.copyfile(HERE / (n + ".py"), d / (n + ".py"))
                if broken: (d / "data1_net.py").write_bytes(text.replace(old, new, 1).encode("utf-8"))
                keep = list(sys.path)
                try: cell(load(d)); res.append(True)
                except (AssertionError, TypeError, KeyError, ValueError, ZeroDivisionError, IndexError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[:5200])
                finally: sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-10s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-NET", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad and not only else "FAIL" if bad else "ok")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
