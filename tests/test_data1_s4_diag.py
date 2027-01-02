"""Tests for docs/research/data/data1_s4_diag.py. No network, no database. Run: python tests/test_data1_s4_diag.py      (it takes a minute or more)
The artificial market of data1_s4's test. Each cause is put in on purpose, one at a time, and must show up under its own name; each cell is also run against a broken copy."""
import pathlib, sys, types

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT)]
import test_data1_s4                                               # sets the SENSEX days and expiries on W
import test_data1_net as W
import expiry_solver
SRC = (HERE / "data1_s4_diag.py").read_text(encoding="utf-8")
V, N_DAYS = W.V, 7
ZERO = {(p, "ordinary", h): 0 for p in ("N1", "DEX") for h in (0, 1)}


class M: pass


class Keep:                                                        # remembers the strike rows that W makes, in its order: day, rank, mark
    def __init__(self): self.rows = []
    def build_v2_strike_rows(self, *a): s = V.build_v2_strike_rows(*a); self.rows.append(s); return s
    summarise_v2_run = staticmethod(V.summarise_v2_run)


def go(m, change=None, oi=None, as_s4=None, px=None, **kw):
    """change(day number, minute, strike row) alters a stored row of N1; oi(day number, strike, type, n) the bars' open interest; px the bars' price."""
    f, keep, got = M(), Keep(), {}; f.expiry_solver, f.data1_net, W.V = expiry_solver, M(), keep
    def repro(read, days, out, anchor):
        store = {}
        for i, s in enumerate(keep.rows):
            n, rank, k = i // (2 * len(W.MARKS)), i // len(W.MARKS) % 2, W.MARKS[i % len(W.MARKS)]
            if rank == 0: store[(n, k)] = [dict(r) for r in s]
        if change:
            for (n, k), s in store.items():
                for r in s: change(n, k, r)
        def r(sql):
            n = next(i for i, d in enumerate([W.ANCHOR] + W.DAYS) if "'%s 09:15" % d in sql)
            if "gex_strike_v2" in sql: return [{"run_id": "r%d_%d" % (n, k), "strike": str(x["strike"]), "in_band": x["in_band"], "gamma_strike": None if x["gamma_strike"] is None else repr(x["gamma_strike"]), "oi_call": str(x["oi_call"]), "oi_put": str(x["oi_put"])} for (d, k), s in store.items() if d == n for x in s]
            rows = read(sql)
            if "gex_run_v2" in sql and change:
                rows = [dict(x, net_cr=repr(sum((y["gamma_strike"] or 0) * (y["oi_call"] - y["oi_put"]) for y in store[(n, int(x["run_id"].split("_")[1]))]) * W.SPOT ** 2 / 1e7)) for x in rows]
            if "data1_overlap_bars" in sql and oi:
                def leg(x):
                    z = [y.split("|") for y in x["readings"].split(" ")]; return dict(x, readings=" ".join("%s|%s|%d|%s" % (a, b, oi(n, float(x["strike"]), x["option_type"], int(c)), t) for a, b, c, t in z))
                rows = [leg(x) for x in rows]
            return rows
        got["r"] = m.main(r, days, out, anchor, {**ZERO, **(as_s4 or {})}, ("2026-11-06",)); return got["r"]
    f.data1_net.repro = repro
    try: (same, ans, counts), o = W.repro(f, **kw)
    finally: W.V = V
    return same, ans, counts, o


def yes(a): return {k for k, v in a.items() if v}


def clean(m): s, a, c, o = go(m); assert s and not a and "THE SAME RUNS" in o and "SENSEX" in o and "NIFTY" not in o and "on the 0 outside runs" in o and "EXPIRY DAY" in o and "NEW FRONT" in o, o
def one_day(m):                                                    # the vendor's gamma is 90 % larger above 24,100 on 3 November, and on that day alone
    def ch(n, k, r):
        if n == 2 and r["strike"] > 24100 and r["gamma_strike"]: r["gamma_strike"] *= 1.9
    s, a, c, o = go(m, ch, as_s4={("N1", "ordinary", 0): 2, ("N1", "ordinary", 1): 3}); assert s and {"ONE DAY", "GAMMA"} <= yes(a) and not a["OPEN INTEREST"] and not a["NEW FRONT"] and not a["OUR FILL"] and "2026-11-03 holds 5 of 5" in o, o
def new_front(m):
    def ch(n, k, r):
        if n == 5 and r["strike"] > 24100 and r["gamma_strike"]: r["gamma_strike"] *= 1.12
    s, a, c, o = go(m, ch, as_s4={("N1", "ordinary", 0): 2, ("N1", "ordinary", 1): 3}); assert s and {"ONE DAY", "NEW FRONT"} <= yes(a), o
def open_interest(m): s, a, c, o = go(m, oi=lambda n, k, t, q: q * 2 if t == "CE" and k == 24200 else q); assert a["OPEN INTEREST"] and not a["GAMMA"] and not a["ONE DAY"] and not a["FAR STRIKES"] and c[("DEX", "ordinary", 1)] > 0, o
def far(m):                                                        # the vendor has no gamma away from spot, where our gamma counts
    def ch(n, k, r):
        if not r["in_band"] or abs(r["strike"] / W.SPOT - 1) > 0.02: r["gamma_strike"], r["in_band"] = None, False
    s, a, c, o = go(m, ch); assert a["FAR STRIKES"] and a["GAMMA"] and not a["OPEN INTEREST"], o
def rounding(m):                                                   # the vendor's gamma has five decimals, and so coarse a market that it matters
    def ch(n, k, r):
        if r["gamma_strike"]: r["gamma_strike"] = round(r["gamma_strike"], 5) or None
    s, a, c, o = go(m, ch); assert "stored gammas with more than five decimals: 0 of" in o, o
    q = [x for x in o.split("\n") if x.startswith("ordinary  ")][0]; assert float(q.split("/")[-1]) < float(q.split("/")[-2].split()[0]) + 1e-9, q       # rounded as the vendor does, our tail is no longer than before
def one_side(m):                                                   # a vendor on another rate: one direction, in both series
    s, a, c, o = go(m, rate=0.6); assert {"GAMMA", "ONE SIDE"} <= yes(a) and not a["OPEN INTEREST"] and not a["FAR STRIKES"] and c[("DEX", "ordinary", 1)] > 0, o
def other_runs(m): s, a, c, o = go(m, as_s4={("N1", "ordinary", 0): 1}); assert not s and "NOT THE SAME RUNS: nothing below counts" in o, o
def adds_up(m):
    s, a, c, o = go(m, oi=lambda n, k, t, q: q + 700 if t == "PE" and k < 24000 else q, as_s4={}); w = [float(x) for x in __import__("re").findall(r"(?:difference|within) (\d\.\d{9})", o)]; assert len(w) == 2 and max(w) < 1e-6, o
def other_file(m):
    m.FILES = {k: "0" * 64 for k in m.FILES}
    try: m.form()
    except SystemExit as e: assert "not the file" in str(e); return
    raise AssertionError("another file was taken")
def frozen(m): assert sum(m.AS_S4[("N1", "ordinary", h)] for h in (0, 1)) == 57 and m.AS_S4[("DEX", "ordinary", 0)] == 6 and m.AS_S4[("DEX", "ordinary", 1)] == 6 and m.NEW_FRONT == ("2026-11-06", "2026-11-13")


CELLS = [(clean, '"THE SAME RUNS" if same', '"THE SAME" if same'), (one_day, "by[0][1] >= 0.8 * n", "by[0][1] > n"), (new_front, 'if d in new_front)\n', 'if d not in new_front)\n'), (open_interest, "oo >= 0.5 * n > go", "go >= 0.5 * n > oo"), (far, 'r["parts"]["gamma out"] + r["parts"]["no vendor"]', 'r["parts"]["gamma out"]'),
         (one_side, "both >= 0.5 * len(dex)", "both > len(dex)"), (rounding, "N.np.round(plain(*a), 5)", "N.np.round(plain(*a), 3)"), (other_runs, "counts == as_s4 and", "True and"), (adds_up, 'parts["strikes"], parts["OI"] = extra, parts["OI"] - extra', 'parts["strikes"], parts["OI"] = extra, parts["OI"] * 0.9'), (other_file, "!= sha:", '== "":'), (frozen, '("N1", "ordinary", 1): 49', '("N1", "ordinary", 1): 48')]


def main():
    bad = 0
    for cell, old, new in CELLS:
        assert SRC.count(old) == 1, (cell.__name__, SRC.count(old)); res = []
        for src in (SRC, SRC.replace(old, new)):
            for n in ("data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net", "data1_g3_sign"): sys.modules.pop(n, None)
            m = types.ModuleType("s4d"); m.__file__ = str(HERE / "data1_s4_diag.py"); exec(compile(src, "data1_s4_diag.py", "exec"), m.__dict__)
            try: cell(m); res.append(True)
            except AssertionError as e:
                res.append(False)
                if src is SRC: print(cell.__name__, str(e)[-7000:])
        good = res == [True, False]; bad += not good
        print("%-13s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-S4-DIAG", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
